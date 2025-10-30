import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import subprocess
import threading
import sys
import os
import logging
from datetime import datetime

# Create logs directory if it doesn't exist
os.makedirs("logs", exist_ok=True)

# Set up logging configuration
log_filename = os.path.join("logs", f"gui_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def select_file():
    # Open a file dialog to allow the user to choose a file
    filename = filedialog.askopenfilename(
        title="Select a file",
        filetypes=[("All files", "*.*"), ("JSON files", "*.json"), ("Text files", "*.txt")]
    )
    if filename:
        selected_path.set(filename)
        log_output(f"Selected file: {filename}")
        logger.info(f"User selected file: {filename}")

def select_folder():
    # Open a folder dialog to allow the user to choose a directory
    foldername = filedialog.askdirectory(title="Select a folder")
    if foldername:
        selected_path.set(foldername)
        log_output(f"Selected folder: {foldername}")
        logger.info(f"User selected folder: {foldername}")

def log_output(message):
    # Display a message in the GUI output text area and scroll to the end
    output_text.insert(tk.END, message + "\n")
    output_text.see(tk.END)
    root.update_idletasks()

def clear_output():
    # Clear all text from the output display area
    output_text.delete(1.0, tk.END)
    logger.info("Output area cleared by user")

def run_command(script_name, button, requires_path=True):
    # Execute a Python script in a separate thread to avoid freezing the GUI
    # If requires_path is True, validate that a path has been selected
    path = selected_path.get()

    if requires_path:
        if not path:
            messagebox.showwarning("Warning", "Please select a file or folder first")
            logger.warning(f"Attempted to run {script_name} without selecting a path")
            return
        if not os.path.exists(path):
            messagebox.showerror("Error", "Selected path does not exist")
            logger.error(f"Selected path does not exist: {path}")
            return

    # Disable the button while the script is running to prevent multiple executions
    button.config(state=tk.DISABLED)
    log_output(f"\n{'='*60}")
    log_output(f"Running {script_name}...")
    log_output(f"{'='*60}\n")
    logger.info(f"Starting execution of {script_name}")

    def run():
        # This function runs in a background thread
        try:
            # Create a copy of the environment variables
            env = os.environ.copy()
            if requires_path:
                # Pass the selected path to the script via environment variable
                env["DATA_PATH"] = path
                logger.info(f"Set DATA_PATH environment variable to: {path}")

            # Start the subprocess and capture its output
            process = subprocess.Popen(
                [sys.executable, script_name],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True,
                env=env
            )

            # Read output line by line and display it in the GUI
            for line in process.stdout:
                root.after(0, log_output, line.rstrip())

            # Wait for the process to complete
            process.wait()

            if process.returncode == 0:
                root.after(0, log_output, f"\n{script_name} completed successfully")
                logger.info(f"{script_name} completed successfully")
            else:
                root.after(0, log_output, f"\n{script_name} failed with return code {process.returncode}")
                logger.error(f"{script_name} failed with return code {process.returncode}")

        except Exception as e:
            root.after(0, log_output, f"\nError: {str(e)}")
            logger.exception(f"Exception occurred while running {script_name}: {str(e)}")
        finally:
            # Re-enable the button after execution completes
            root.after(0, lambda: button.config(state=tk.NORMAL))

    # Start the background thread
    thread = threading.Thread(target=run, daemon=True)
    thread.start()

def run_task_direct(script_path, button=None):
    # Run task scripts that don't require path selection
    if button is not None:
        button.config(state=tk.DISABLED)

    log_output(f"\n{'='*60}")
    log_output(f"Running {script_path}...")
    log_output(f"{'='*60}\n")
    logger.info(f"Starting execution of {script_path}")

    def run():
        # This function runs in a background thread
        try:
            # Start the subprocess and capture its output
            process = subprocess.Popen(
                [sys.executable, script_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )

            # Read output line by line and display it in the GUI
            for line in process.stdout:
                root.after(0, log_output, line.rstrip())

            # Wait for the process to complete
            process.wait()

            if process.returncode == 0:
                root.after(0, log_output, f"\n{script_path} completed successfully")
                logger.info(f"{script_path} completed successfully")
            else:
                root.after(0, log_output, f"\n{script_path} failed with return code {process.returncode}")
                logger.error(f"{script_path} failed with return code {process.returncode}")

        except Exception as e:
            root.after(0, log_output, f"\nError: {str(e)}")
            logger.exception(f"Exception occurred while running {script_path}: {str(e)}")
        finally:
            # Re-enable the button after execution completes
            if button is not None:
                root.after(0, lambda: button.config(state=tk.NORMAL))

    # Start the background thread
    thread = threading.Thread(target=run, daemon=True)
    thread.start()

def run_setup():
    # Execute the setup configuration script with the selected path
    run_command("setup_configuration.py", setup_btn, requires_path=True)

def run_cleanup():
    # Execute the cleanup script which doesn't need a selected path
    run_command("cleanup_all.py", cleanup_btn, requires_path=False)

def run_task1():
    # Execute Task 1: Same-Modality Search
    run_task_direct(os.path.join("Tasks", "task1.py"), task1_btn)

def run_task2():
    # Execute Task 2: Cross-Modality Search
    run_task_direct(os.path.join("Tasks", "task2.py"), task2_btn)

def run_task3():
    # Execute Task 3: Advanced Search
    run_task_direct(os.path.join("Tasks", "task3.py"), task3_btn)

# Initialize the main application window
root = tk.Tk()
root.title("Data Processor - Exploitation Zone")
root.geometry("900x700")

logger.info("GUI application started")

# Variable to store the currently selected file or folder path
selected_path = tk.StringVar()

# Create the top frame for path selection controls
path_frame = tk.Frame(root, padx=10, pady=10)
path_frame.pack(fill=tk.X)

tk.Label(path_frame, text="Selected Path:").pack(side=tk.LEFT)

# Entry field to display the selected path
path_entry = tk.Entry(path_frame, textvariable=selected_path, width=60)
path_entry.pack(side=tk.LEFT, padx=5)

# Buttons to trigger file and folder selection dialogs
tk.Button(path_frame, text="Select File", command=select_file).pack(side=tk.LEFT, padx=2)
tk.Button(path_frame, text="Select Folder", command=select_folder).pack(side=tk.LEFT, padx=2)

# Create the frame for setup and cleanup operations
setup_frame = tk.Frame(root, padx=10, pady=5)
setup_frame.pack(fill=tk.X)

tk.Label(setup_frame, text="Setup & Cleanup:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=5)

setup_buttons = tk.Frame(setup_frame)
setup_buttons.pack(fill=tk.X)

# Button to run the setup configuration script
setup_btn = tk.Button(
    setup_buttons,
    text="Run Setup Configuration",
    command=run_setup,
    bg="#4CAF50",
    fg="white",
    font=("Arial", 9, "bold"),
    padx=15,
    pady=8
)
setup_btn.pack(side=tk.LEFT, padx=5)

# Button to run the cleanup script
cleanup_btn = tk.Button(
    setup_buttons,
    text="Run Cleanup All",
    command=run_cleanup,
    bg="#f44336",
    fg="white",
    font=("Arial", 9, "bold"),
    padx=15,
    pady=8
)
cleanup_btn.pack(side=tk.LEFT, padx=5)

# Button to clear the output display
tk.Button(setup_buttons, text="Clear Output", command=clear_output).pack(side=tk.LEFT, padx=5)

# Visual separator between sections
separator1 = tk.Frame(root, height=2, bd=1, relief=tk.SUNKEN)
separator1.pack(fill=tk.X, padx=10, pady=10)

# Create the frame for task execution buttons
tasks_frame = tk.Frame(root, padx=10, pady=5)
tasks_frame.pack(fill=tk.X)

tk.Label(tasks_frame, text="Tasks:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=5)

task_buttons = tk.Frame(tasks_frame)
task_buttons.pack(fill=tk.X)

# Button to execute Task 1
task1_btn = tk.Button(
    task_buttons,
    text="Task 1: Same-Modality Search",
    command=run_task1,
    bg="#2196F3",
    fg="white",
    font=("Arial", 9, "bold"),
    padx=15,
    pady=8
)
task1_btn.pack(side=tk.LEFT, padx=5)

# Button to execute Task 2
task2_btn = tk.Button(
    task_buttons,
    text="Task 2: Cross-Modality Search",
    command=run_task2,
    bg="#FF9800",
    fg="white",
    font=("Arial", 9, "bold"),
    padx=15,
    pady=8
)
task2_btn.pack(side=tk.LEFT, padx=5)

# Button to execute Task 3
task3_btn = tk.Button(
    task_buttons,
    text="Task 3: Advanced Search",
    command=run_task3,
    bg="#9C27B0",
    fg="white",
    font=("Arial", 9, "bold"),
    padx=15,
    pady=8
)
task3_btn.pack(side=tk.LEFT, padx=5)

# Visual separator between sections
separator2 = tk.Frame(root, height=2, bd=1, relief=tk.SUNKEN)
separator2.pack(fill=tk.X, padx=10, pady=10)

# Create the frame for the output text area
output_frame = tk.Frame(root, padx=10, pady=10)
output_frame.pack(fill=tk.BOTH, expand=True)

tk.Label(output_frame, text="Output:", font=("Arial", 10, "bold")).pack(anchor=tk.W)

# Scrollable text widget to display script output
output_text = scrolledtext.ScrolledText(
    output_frame,
    wrap=tk.WORD,
    width=80,
    height=20,
    bg="#1e1e1e",
    fg="#d4d4d4",
    font=("Consolas", 9)
)
output_text.pack(fill=tk.BOTH, expand=True)

# Start the GUI event loop
logger.info("Starting GUI main loop")
root.mainloop()