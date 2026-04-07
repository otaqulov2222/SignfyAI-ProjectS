import time
import sys
import os
import subprocess
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class BotRestartHandler(FileSystemEventHandler):
    def __init__(self, script_name):
        self.script_name = script_name
        self.process = None
        self.restart_bot()

    def restart_bot(self):
        if self.process:
            print(f"🔄 Change detected! Stopping bot (PID: {self.process.pid})...")
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
        
        print(f"🚀 Starting bot: {self.script_name}...")
        # Use the same python executable as the launcher
        python_exe = sys.executable
        self.process = subprocess.Popen([python_exe, self.script_name])

    def on_modified(self, event):
        if event.src_path.endswith(".py"):
            # Delay to allow file write to complete
            time.sleep(0.5)
            self.restart_bot()

if __name__ == "__main__":
    path = "."
    script = "bot.py"
    
    # Ensure we are in the correct directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    event_handler = BotRestartHandler(script)
    observer = Observer()
    observer.schedule(event_handler, path, recursive=True)
    observer.start()
    
    print(f"🦾 AI Watchdog active. Monitoring {path} for changes...")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
