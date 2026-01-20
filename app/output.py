from __future__ import annotations

from pathlib import Path
from typing import Iterable, List

from app.gemini_client import GeminiImage


def ensure_output_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def write_images(
    images: Iterable[GeminiImage],
    output_dir: Path,
    filename_prefix: str,
    image_format: str,
) -> List[Path]:
    ensure_output_dir(output_dir)
    written: List[Path] = []
    for image in images:
        filename = f"{filename_prefix}_{image.index + 1}.{image_format.lower()}"
        path = output_dir / filename
        path.write_bytes(image.data)
        written.append(path)
    return written
