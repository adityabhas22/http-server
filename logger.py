import threading
from datetime import datetime
import os

LOGS_DIR = "logs"
LOG_FILE = None  # Will be set by init_logging()

def get_log_filename():
    """Generate timestamped log filename"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"logs/server_{timestamp}.log"

def init_logging():
    """Initialize log file at server startup"""
    global LOG_FILE
    try:
        # Create logs directory if it doesn't exist
        os.makedirs(LOGS_DIR, exist_ok=True)
        
        # Generate timestamped log filename
        LOG_FILE = get_log_filename()
        
        # Create the log file with header
        start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write(f"[{start_time}] === HTTP Server Log Started ===\n")
            f.write(f"[{start_time}] Log file: {LOG_FILE}\n")
    except Exception as e:
        print(f"[ERROR] Failed to initialize log file: {e}")
        # Fallback to console-only logging
        LOG_FILE = None

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    thread_name = threading.current_thread().name
    
    if thread_name == "MainThread":
        log_line = f"[{timestamp}] {message}"
    else:
        log_line = f"[{timestamp}] [{thread_name}] {message}"
    
    # Print to console
    print(log_line)
    
    # Write to log file (if available)
    if LOG_FILE:
        try:
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(log_line + "\n")
        except Exception as e:
            # If file logging fails, at least we have console output
            print(f"[ERROR] Failed to write to log file: {e}")
