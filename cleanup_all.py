import subprocess
import sys
import os
from pathlib import Path
import logging
from datetime import datetime
import shutil
import psutil
import time

# Create logs directory if it doesn't exist
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
log_file = log_dir / f"cleanup_all_{timestamp}.log"

# Set up minimal logging - only performance metrics
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)


def run_command(command, description: str, shell: bool = False):
    # Run a shell command silently without printing or logging details
    try:
        if isinstance(command, str):
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                shell=True
            )
        else:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                shell=shell
            )
        return True
    except Exception:
        return False


def stop_docker_containers():
    # Stop all running Docker containers if any exist
    try:
        result = subprocess.run(["docker", "ps", "-q"], capture_output=True, text=True)
        container_ids = [cid for cid in result.stdout.strip().splitlines() if cid.strip()]
    except Exception:
        return False

    if container_ids:
        for cid in container_ids:
            run_command(["docker", "stop", cid], f"Stop container {cid}")
    return True


def remove_docker_containers():
    # Remove all Docker containers both stopped and running
    try:
        result = subprocess.run(["docker", "ps", "-a", "-q"], capture_output=True, text=True)
        container_ids = [cid for cid in result.stdout.strip().splitlines() if cid.strip()]
    except Exception:
        return False

    if container_ids:
        for cid in container_ids:
            run_command(["docker", "rm", "-f", cid], f"Remove container {cid}")
    return True


def remove_docker_volumes():
    # Prune all dangling and unused Docker volumes
    run_command(["docker", "volume", "prune", "-f"], "Prune Docker volumes")
    return True


def remove_docker_networks():
    # Prune unused Docker networks
    run_command(["docker", "network", "prune", "-f"], "Prune Docker networks")
    return True


def remove_docker_images():
    # Remove MinIO images from both Docker Hub and Quay registries
    try:
        result = subprocess.run(
            ["docker", "images", "--format", "{{.Repository}} {{.ID}}"],
            capture_output=True, text=True
        )
        lines = [ln.strip() for ln in result.stdout.splitlines() if ln.strip()]
        image_ids = []
        for ln in lines:
            repo, img_id = ln.split()
            if "minio" in repo.lower():
                image_ids.append(img_id)
    except Exception:
        return False

    if image_ids:
        for img in image_ids:
            run_command(["docker", "rmi", "-f", img], f"Remove image {img}")
    return True


def remove_minio_data_folder():
    # Remove MinIO data folder mounted by docker-compose
    config_dir = Path.cwd() / "Configuration"
    data_dir = config_dir / "data"

    if data_dir.exists():
        try:
            shutil.rmtree(data_dir)
        except Exception:
            return False
    return True


def remove_chromadb_and_embeddings():
    # Remove all ChromaDB persistent data including embeddings
    chroma_dir = Path.cwd() / "Exploitation Zone" / "chromadb_data"
    if chroma_dir.exists():
        try:
            shutil.rmtree(chroma_dir)
        except Exception:
            return False
    return True


def remove_temp_workdirs():
    # Remove common temporary and working directories created during processing
    candidates = [
        Path.cwd() / "Formatted Zone" / "_tmp_audio",
        Path.cwd() / "Formatted Zone" / "_tmp_image",
        Path.cwd() / "Formatted Zone" / "_tmp_text",
        Path.cwd() / "Trusted Zone"   / "_tmp_audio",
        Path.cwd() / "Trusted Zone"   / "_tmp_image",
        Path.cwd() / "Trusted Zone"   / "_tmp_text",
    ]
    for p in candidates:
        if p.exists():
            try:
                shutil.rmtree(p)
            except Exception:
                pass
    return True


def remove_log_folders():
    # Remove all log folder contents except the current session log file
    log_folders = [
        Path.cwd() / "logs",
        Path.cwd() / "Landing Zone" / "logs",
        Path.cwd() / "Formatted Zone" / "logs",
        Path.cwd() / "Trusted Zone" / "logs",
        Path.cwd() / "Exploitation Zone" / "logs",
    ]

    for folder in log_folders:
        if folder.exists():
            try:
                for item in folder.iterdir():
                    # Don't delete the current log file
                    if item.resolve() == log_file.resolve():
                        continue
                    try:
                        if item.is_file():
                            item.unlink()
                        elif item.is_dir():
                            shutil.rmtree(item)
                    except Exception:
                        pass
            except Exception:
                pass
    return True


def main():
    # Record start time and initial resource usage
    start_time = datetime.now()
    process = psutil.Process(os.getpid())
    start_cpu_times = process.cpu_times()
    start_memory = process.memory_info().rss / 1024 / 1024  # Convert to MB
    
    logger.info(f"START_TIMESTAMP: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")

    # Execute cleanup steps in order
    steps = [
        (stop_docker_containers, "Stop Docker containers"),
        (remove_docker_containers, "Remove Docker containers"),
        (remove_docker_volumes, "Remove Docker volumes"),
        (remove_docker_networks, "Remove Docker networks"),
        (remove_docker_images, "Remove Docker images (MinIO)"),
        (remove_chromadb_and_embeddings, "Remove ChromaDB (embeddings)"),
        (remove_minio_data_folder, "Remove MinIO data folder"),
        (remove_temp_workdirs, "Remove temporary working directories"),
        (remove_log_folders, "Remove log folders"),
    ]

    for func, name in steps:
        try:
            func()
        except Exception:
            pass

    # Record end time and final resource usage
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    
    end_cpu_times = process.cpu_times()
    cpu_usage = (end_cpu_times.user - start_cpu_times.user) + (end_cpu_times.system - start_cpu_times.system)
    
    end_memory = process.memory_info().rss / 1024 / 1024  # Convert to MB
    avg_memory = (start_memory + end_memory) / 2
    
    logger.info(f"END_TIMESTAMP: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"DURATION: {duration:.2f} seconds")
    logger.info(f"CPU_USAGE: {cpu_usage:.2f} seconds")
    logger.info(f"MEMORY_USAGE: {avg_memory:.2f} MB")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception:
        sys.exit(1)