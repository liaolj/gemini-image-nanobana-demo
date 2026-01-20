from __future__ import annotations

import argparse
from pathlib import Path

from app.config import load_config, resolve_size, validate_request
from app.gemini_client import GeminiImageClient
from app.output import write_images


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Gemini Nano Banana Pro Text-to-Image demo")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/sample_config.yaml"),
        help="Path to YAML config file.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    validate_request(config.request)
    size = resolve_size(config.request)

    client = GeminiImageClient(config.api)
    images = client.generate_images(
        prompt=config.request.prompt,
        size=size,
        image_count=config.request.image_count,
        image_format=config.output.format,
    )

    written_files = write_images(
        images,
        output_dir=config.output.directory,
        filename_prefix=config.output.filename_prefix,
        image_format=config.output.format,
    )

    for path in written_files:
        print(f"Saved: {path}")


if __name__ == "__main__":
    main()
