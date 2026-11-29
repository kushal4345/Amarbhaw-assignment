import time
import logging
import threading
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from src.core.config import DPR_INCOMING_DIR
from src.core.database import SessionLocal
from src.watchdog.watchdog_runner import DPRWatchdogRunner

logger = logging.getLogger(__name__)

class DPRIncomingHandler(FileSystemEventHandler):
    def __init__(self, runner_factory):
        self.runner_factory = runner_factory

    def on_created(self, event):
        if event.is_directory:
            return
        path = Path(event.src_path)
        if path.suffix.lower() in [".xlsx", ".xls", ".pdf"]:
            logger.info(f"New DPR detected: {path.name}. Waiting for write to finalize...")
            time.sleep(1.0) # Ensure file write is completed by OS
            db = SessionLocal()
            try:
                runner = self.runner_factory(db)
                runner.process_dpr_file(str(path))
            except Exception as e:
                logger.error(f"Error processing DPR {path.name}: {e}")
            finally:
                db.close()

class DPRWatchdogMonitor:
    def __init__(self, watch_dir: Path = DPR_INCOMING_DIR):
        self.watch_dir = watch_dir
        self.watch_dir.mkdir(parents=True, exist_ok=True)
        self.observer = None
        self._is_running = False

    def start(self):
        if self._is_running:
            return
        event_handler = DPRIncomingHandler(lambda db: DPRWatchdogRunner(db))
        self.observer = Observer()
        self.observer.schedule(event_handler, str(self.watch_dir), recursive=False)
        self.observer.start()
        self._is_running = True
        logger.info(f"DPR Watchdog monitor started. Watching directory: {self.watch_dir}")

    def stop(self):
        if self.observer and self._is_running:
            self.observer.stop()
            self.observer.join()
            self._is_running = False
            logger.info("DPR Watchdog monitor stopped.")

    def scan_now(self) -> list[dict]:
        """
        Manually scan directory for any un-processed files currently present.
        """
        results = []
        db = SessionLocal()
        try:
            runner = DPRWatchdogRunner(db)
            for f in self.watch_dir.iterdir():
                if f.is_file() and f.suffix.lower() in [".xlsx", ".xls", ".pdf"]:
                    res = runner.process_dpr_file(str(f))
                    results.append(res)
        finally:
            db.close()
        return results
