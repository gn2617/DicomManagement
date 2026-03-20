"""
thumbnail.py
Generates a PNG thumbnail from a DICOM instance using pydicom + Pillow.
Returns the thumbnail file path, or None if the instance has no pixel data.
"""
from __future__ import annotations
import logging
from pathlib import Path
from typing import Optional

log = logging.getLogger(__name__)

THUMBNAIL_SIZE = (256, 256)


def generate_thumbnail(dcm_path: str, thumbnail_dir: str) -> Optional[str]:
    """
    Read a DICOM file, apply window/level to produce an 8-bit grayscale image,
    resize it to THUMBNAIL_SIZE, and save it as a PNG.

    Returns the absolute path to the generated thumbnail, or None on failure
    (e.g. no pixel data — SR, KO, PR objects).
    """
    try:
        import pydicom
        import numpy as np
        from PIL import Image

        ds = pydicom.dcmread(dcm_path, force=True)

        if not hasattr(ds, "pixel_array"):
            log.debug("No pixel data in %s — skipping thumbnail", dcm_path)
            return None

        pixel_array = ds.pixel_array.astype(float)

        # Handle multi-frame: use the middle frame
        if pixel_array.ndim == 3:
            mid = pixel_array.shape[0] // 2
            pixel_array = pixel_array[mid]

        # Apply window/level if available; otherwise use min/max
        wc = float(ds.WindowCenter) if hasattr(ds, "WindowCenter") else None
        ww = float(ds.WindowWidth) if hasattr(ds, "WindowWidth") else None

        if wc is not None and ww is not None:
            # Handle multi-value sequences (take first)
            if hasattr(wc, "__iter__"):
                wc = list(wc)[0]
            if hasattr(ww, "__iter__"):
                ww = list(ww)[0]
            lower = wc - ww / 2.0
            upper = wc + ww / 2.0
        else:
            lower = pixel_array.min()
            upper = pixel_array.max()

        # Normalize to 0-255
        if upper == lower:
            pixel_array = np.zeros_like(pixel_array, dtype=np.uint8)
        else:
            pixel_array = np.clip(pixel_array, lower, upper)
            pixel_array = ((pixel_array - lower) / (upper - lower) * 255).astype(np.uint8)

        image = Image.fromarray(pixel_array, mode="L")  # grayscale
        image = image.resize(THUMBNAIL_SIZE, Image.LANCZOS)

        # Save as PNG under thumbnail_dir/{sop_instance_uid}.png
        sop_uid = str(ds.SOPInstanceUID) if hasattr(ds, "SOPInstanceUID") else Path(dcm_path).stem
        out_dir = Path(thumbnail_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{sop_uid}.png"
        image.save(str(out_path), format="PNG")

        log.info("Thumbnail saved: %s", out_path)
        return str(out_path)

    except Exception as exc:
        log.warning("Thumbnail generation failed for %s: %s", dcm_path, exc)
        return None
