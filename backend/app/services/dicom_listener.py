"""
dicom_listener.py
Runs a DICOM C-STORE SCP (Storage Class Provider) using pynetdicom.
Imaging machines send DICOM files over the network to this listener.
Received files are saved to dicom_incoming/ and enqueued for processing.
"""
from __future__ import annotations
import logging
import queue
import threading
import uuid
from pathlib import Path

log = logging.getLogger(__name__)


def _build_handler(incoming_dir: Path, file_queue: queue.Queue):
    """
    Returns an EVT_C_STORE handler that saves received DICOM data to disk
    and enqueues the path for the shared worker.
    """
    def handle_store(event):
        incoming_dir.mkdir(parents=True, exist_ok=True)
        filename = incoming_dir / f"{uuid.uuid4()}.dcm"
        try:
            with open(filename, "wb") as f:
                f.write(event.encoded_dataset())
            log.info("[DICOM Listener] Received file: %s", filename)
            file_queue.put(str(filename))
            return 0x0000  # Success status
        except Exception as exc:
            log.error("[DICOM Listener] Failed to save file: %s", exc)
            return 0xC001  # Failure status

    return handle_store


def start_dicom_listener(
    ae_title: str,
    port: int,
    incoming_dir: str,
    file_queue: queue.Queue,
) -> None:
    """
    Start the pynetdicom C-STORE SCP in a daemon background thread.
    The server listens on 0.0.0.0:{port} and accepts all standard
    DICOM storage SOP classes with all transfer syntaxes.
    """
    from pynetdicom import AE, evt, AllStoragePresentationContexts, ALL_TRANSFER_SYNTAXES

    incoming_path = Path(incoming_dir)

    def run():
        ae = AE(ae_title=ae_title)

        # Accept all standard DICOM storage SOP classes
        for cx in AllStoragePresentationContexts:
            ae.add_supported_context(cx.abstract_syntax, ALL_TRANSFER_SYNTAXES)

        handler = _build_handler(incoming_path, file_queue)
        handlers = [(evt.EVT_C_STORE, handler)]

        log.info(
            "[DICOM Listener] Starting C-STORE SCP — AE Title: %s  Port: %d",
            ae_title, port,
        )

        # block=False: returns immediately; server runs in pynetdicom's own threads
        server = ae.start_server(
            ("0.0.0.0", port),
            block=True,       # block inside the daemon thread
            evt_handlers=handlers,
        )

    thread = threading.Thread(target=run, daemon=True, name="DicomListener")
    thread.start()
    log.info("[DICOM Listener] Listener thread launched on port %d.", port)
