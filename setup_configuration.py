import subprocess
import sys
import os
from pathlib import Path
import logging
from datetime import datetime
import psutil
import time

# Create logs directory if it doesn't exist
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
log_file = log_dir / f"setup_configuration_{timestamp}.log"

# Set up minimal logging - only performance metrics
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)

# Initialize process monitor for resource tracking
process = psutil.Process()
script_start_time = None


def run_python_script(script_path, script_name):
    # Run a Python script silently and return success status
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            check=True,
            cwd=str(script_path.parent)
        )
        return True
    except subprocess.CalledProcessError:
        return False
    except Exception:
        return False


def verify_configuration_structure():
    # Check that all required configuration files exist
    config_dir = Path.cwd() / "Configuration"
    
    if not config_dir.exists():
        return False
    
    required_files = [
        ".env",
        "docker_compose.yml",
        "minio_utils.py",
        "start_minio.py"
    ]
    
    for file in required_files:
        file_path = config_dir / file
        if not file_path.exists():
            return False
    
    return True


def verify_landing_zone_structure():
    # Check that all required landing zone files exist
    landing_zone_dir = Path.cwd() / "Landing Zone"
    
    if not landing_zone_dir.exists():
        return False
    
    required_files = [
        "landing_zone_setup.py",
        "landing_zone_temporal.py",
        "landing_zone_persistent.py"
    ]
    
    for file in required_files:
        file_path = landing_zone_dir / file
        if not file_path.exists():
            return False
    
    return True


def verify_formatted_zone_structure():
    # Check that all required formatted zone files exist
    formatted_zone_dir = Path.cwd() / "Formatted Zone"
    
    if not formatted_zone_dir.exists():
        return False
    
    required_files = [
        "formatted_zone_setup.py",
        "formatted_zone_image.py",
        "formatted_zone_text.py",
        "formatted_zone_audio.py"
    ]
    
    for file in required_files:
        file_path = formatted_zone_dir / file
        if not file_path.exists():
            return False
    
    return True


def verify_trusted_zone_structure():
    # Check that all required trusted zone files exist
    trusted_zone_dir = Path.cwd() / "Trusted Zone"
    
    if not trusted_zone_dir.exists():
        return False
    
    required_files = [
        "trusted_zone_setup.py",
        "trusted_zone_image.py",
        "trusted_zone_text.py",
        "trusted_zone_audio.py",
        "trusted_zone_quality_image.py",
        "trusted_zone_quality_text.py",
        "trusted_zone_quality_audio.py"
    ]
    
    for file in required_files:
        file_path = trusted_zone_dir / file
        if not file_path.exists():
            return False
    
    return True


def verify_exploitation_zone_structure():
    # Check that all required exploitation zone files exist
    exploitation_zone_dir = Path.cwd() / "Exploitation Zone"
    
    if not exploitation_zone_dir.exists():
        return False
    
    required_files = [
        "exploitation_zone_setup.py",
        "exploitation_zone_image.py",
        "exploitation_zone_text.py",
        "exploitation_zone_audio.py",
        "exploitation_zone_verify.py",
        "exploitation_zone_multimodal_setup.py",
        "chromadb_utils.py"
    ]
    
    for file in required_files:
        file_path = exploitation_zone_dir / file
        if not file_path.exists():
            return False
    
    return True


def verify_data_folder():
    # Check that Data folder exists
    data_dir = Path.cwd() / "Data"
    
    if not data_dir.exists():
        return False
    
    return True


def main():
    # Execute the complete pipeline setup with all stages
    global script_start_time
    
    script_start_time = time.time()
    start_cpu_times = process.cpu_times()
    start_memory = process.memory_info().rss / 1024 / 1024
    
    start_timestamp = datetime.now()
    logger.info(f"START_TIMESTAMP: {start_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Verify all required structures exist before proceeding
    if not verify_configuration_structure():
        sys.exit(1)
    
    if not verify_landing_zone_structure():
        sys.exit(1)
    
    if not verify_formatted_zone_structure():
        sys.exit(1)
    
    if not verify_trusted_zone_structure():
        sys.exit(1)
    
    if not verify_exploitation_zone_structure():
        sys.exit(1)
    
    if not verify_data_folder():
        sys.exit(1)
    
    # Execute all pipeline stages in sequence
    
    # Stage 1: Start MinIO service
    config_dir = Path.cwd() / "Configuration"
    start_minio_path = config_dir / "start_minio.py"
    
    if not run_python_script(start_minio_path, "start_minio.py"):
        sys.exit(1)
    
    # Stage 2: Setup Landing Zone buckets
    landing_zone_dir = Path.cwd() / "Landing Zone"
    landing_zone_setup_path = landing_zone_dir / "landing_zone_setup.py"
    
    if not run_python_script(landing_zone_setup_path, "landing_zone_setup.py"):
        sys.exit(1)
    
    # Stage 3: Upload data to temporal zone
    landing_zone_temporal_path = landing_zone_dir / "landing_zone_temporal.py"
    
    if not run_python_script(landing_zone_temporal_path, "landing_zone_temporal.py"):
        sys.exit(1)
    
    # Stage 4: Organize data to persistent zone
    landing_zone_persistent_path = landing_zone_dir / "landing_zone_persistent.py"
    
    if not run_python_script(landing_zone_persistent_path, "landing_zone_persistent.py"):
        sys.exit(1)
    
    # Stage 5: Setup Formatted Zone buckets
    formatted_zone_dir = Path.cwd() / "Formatted Zone"
    formatted_zone_setup_path = formatted_zone_dir / "formatted_zone_setup.py"
    
    if not run_python_script(formatted_zone_setup_path, "formatted_zone_setup.py"):
        sys.exit(1)
    
    # Stage 6: Format images to PNG
    formatted_zone_image_path = formatted_zone_dir / "formatted_zone_image.py"
    
    if not run_python_script(formatted_zone_image_path, "formatted_zone_image.py"):
        sys.exit(1)
    
    # Stage 7: Format text to TXT
    formatted_zone_text_path = formatted_zone_dir / "formatted_zone_text.py"
    
    if not run_python_script(formatted_zone_text_path, "formatted_zone_text.py"):
        sys.exit(1)
    
    # Stage 8: Format audio to FLAC
    formatted_zone_audio_path = formatted_zone_dir / "formatted_zone_audio.py"
    
    if not run_python_script(formatted_zone_audio_path, "formatted_zone_audio.py"):
        sys.exit(1)
    
    # Stage 9: Setup Trusted Zone buckets
    trusted_zone_dir = Path.cwd() / "Trusted Zone"
    trusted_zone_setup_path = trusted_zone_dir / "trusted_zone_setup.py"
    
    if not run_python_script(trusted_zone_setup_path, "trusted_zone_setup.py"):
        sys.exit(1)
    
    # Stage 10: Apply quality checks to images
    trusted_zone_image_path = trusted_zone_dir / "trusted_zone_image.py"
    
    if not run_python_script(trusted_zone_image_path, "trusted_zone_image.py"):
        sys.exit(1)
    
    # Stage 11: Apply quality checks to text
    trusted_zone_text_path = trusted_zone_dir / "trusted_zone_text.py"
    
    if not run_python_script(trusted_zone_text_path, "trusted_zone_text.py"):
        sys.exit(1)
    
    # Stage 12: Apply quality checks to audio
    trusted_zone_audio_path = trusted_zone_dir / "trusted_zone_audio.py"
    
    if not run_python_script(trusted_zone_audio_path, "trusted_zone_audio.py"):
        sys.exit(1)
    
    # Stage 13: Generate image quality report (non-critical)
    trusted_zone_quality_image_path = trusted_zone_dir / "trusted_zone_quality_image.py"
    run_python_script(trusted_zone_quality_image_path, "trusted_zone_quality_image.py")
    
    # Stage 14: Generate text quality report (non-critical)
    trusted_zone_quality_text_path = trusted_zone_dir / "trusted_zone_quality_text.py"
    run_python_script(trusted_zone_quality_text_path, "trusted_zone_quality_text.py")
    
    # Stage 15: Generate audio quality report (non-critical)
    trusted_zone_quality_audio_path = trusted_zone_dir / "trusted_zone_quality_audio.py"
    run_python_script(trusted_zone_quality_audio_path, "trusted_zone_quality_audio.py")
    
    # Stage 17: Setup Exploitation Zone
    exploitation_zone_dir = Path.cwd() / "Exploitation Zone"
    exploitation_zone_setup_path = exploitation_zone_dir / "exploitation_zone_setup.py"
    
    if not run_python_script(exploitation_zone_setup_path, "exploitation_zone_setup.py"):
        sys.exit(1)
    
    # Stage 18: Generate image embeddings
    exploitation_zone_image_path = exploitation_zone_dir / "exploitation_zone_image.py"
    
    if not run_python_script(exploitation_zone_image_path, "exploitation_zone_image.py"):
        sys.exit(1)
    
    # Stage 19: Generate text embeddings
    exploitation_zone_text_path = exploitation_zone_dir / "exploitation_zone_text.py"
    
    if not run_python_script(exploitation_zone_text_path, "exploitation_zone_text.py"):
        sys.exit(1)
    
    # Stage 20: Generate audio embeddings
    exploitation_zone_audio_path = exploitation_zone_dir / "exploitation_zone_audio.py"
    
    if not run_python_script(exploitation_zone_audio_path, "exploitation_zone_audio.py"):
        sys.exit(1)
    
    # Stage 21: Setup multi-modal collection
    exploitation_zone_multimodal_path = exploitation_zone_dir / "exploitation_zone_multimodal_setup.py"
    
    if not run_python_script(exploitation_zone_multimodal_path, "exploitation_zone_multimodal_setup.py"):
        sys.exit(1)
    
    # Stage 22: Verify Exploitation Zone (non-critical)
    exploitation_zone_verify_path = exploitation_zone_dir / "exploitation_zone_verify.py"
    run_python_script(exploitation_zone_verify_path, "exploitation_zone_verify.py")
    
    # Record end time and calculate performance metrics
    end_timestamp = datetime.now()
    script_end_time = time.time()
    total_duration = script_end_time - script_start_time
    
    end_cpu_times = process.cpu_times()
    cpu_usage = (end_cpu_times.user - start_cpu_times.user) + (end_cpu_times.system - start_cpu_times.system)
    
    end_memory = process.memory_info().rss / 1024 / 1024
    avg_memory = (start_memory + end_memory) / 2
    
    logger.info(f"END_TIMESTAMP: {end_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"DURATION: {total_duration:.2f} seconds")
    logger.info(f"CPU_USAGE: {cpu_usage:.2f} seconds")
    logger.info(f"MEMORY_USAGE: {avg_memory:.2f} MB")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception:
        sys.exit(1)