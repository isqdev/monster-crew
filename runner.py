import subprocess, sys, time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class Reloader(FileSystemEventHandler):
    def __init__(self):
        self.proc = self.start()

    def start(self):
        return subprocess.Popen([sys.executable, "play.py"])

    def on_modified(self, event):
        if event.src_path.endswith(".py"):
            print("Alteração detectada, reiniciando...")
            self.proc.terminate()
            time.sleep(0.2)
            self.proc = self.start()

handler = Reloader()
obs = Observer()
obs.schedule(handler, path=".", recursive=False)
obs.start()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    handler.proc.terminate()
    obs.stop()
obs.join()