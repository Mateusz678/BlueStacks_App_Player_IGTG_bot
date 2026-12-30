from datetime import datetime
import sys
import inspect
import os

class Logger:
    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log = open(filename, "a", encoding="utf-8")

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
        self.log.flush()

    def flush(self):
        self.terminal.flush()
        self.log.flush()

# =========================
# log output to file
# =========================
def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    caller = inspect.stack()[1]
    filename = os.path.basename(caller.filename)

    print(timestamp, "|", filename[:-3].upper(), "|", message)
