"""
watcher.py
Monitors the hot_folder directory for new .dcm files using watchdog.
Enqueues the file path into the shared queue for the worker to process.
"""
from __future__ import annotations
import logging
import queue
import threading
import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler, FileCreatedEvent
from watchdog.observers import Observer

log = logging.getLogger(__name__)

# Wait this many seconds for a file to stabilise before processing
FILE_STABLE_WAIT = 2.0
FILE_STABLE_POLLS = 3


def _wait_for_stable(path: str, wait: float = FILE_STABLE_WAIT, polls: int = FILE_STABLE_POLLS) -> bool:
    """
    Poll the file size until it stops changing.
    Returns True if the file is stable and readable, False if it disappears.
    """
    prev_size = -1
    stable_count = 0
    for _ in range(20):  # max ~40 s total
        try:
            size = Path(path).stat().st_size
        except FileNotFoundError:
            return False
        if size == prev_size:
            stable_count += 1
            if stable_count >= polls:
                return True
        else:
            stable_count = 0
        prev_size = size
        time.sleep(wait)
    return True  # give up waiting and process anyway


class DicomEventHandler(FileSystemEventHandler):
    def __init__(self, file_queue: queue.Queue) -> None:
        super().__init__()
        self._queue = file_queue

    def on_created(self, event: FileCreatedEvent) -> None:
        if event.is_directory:
            return
        path = event.src_path
        if not path.lower().endswith(".dcm"):
            return

        log.info("[Watcher] New file detected: %s", path)

        # Wait in a background thread so we don't block the watchdog event loop
        def defer():
            if _wait_for_stable(path):
                log.info("[Watcher] Enqueuing stable file: %s", path)
                self._queue.put(path)
            else:
                log.warning("[Watcher] File disappeared before processing: %s", path)

        threading.Thread(target=defer, daemon=True).start()


def start_watcher(hot_folder: str, file_queue: queue.Queue) -> Observer:
    """
    Start a watchdog observer on hot_folder.
    Returns the Observer so it can be shut down on app shutdown.
    """
    Path(hot_folder).mkdir(parents=True, exist_ok=True)

    handler = DicomEventHandler(file_queue)
    observer = Observer()
    observer.schedule(handler, path=hot_folder, recursive=False)
    observer.start()

    log.info("[Watcher] Watching hot folder: %s", hot_folder)
    return observer
