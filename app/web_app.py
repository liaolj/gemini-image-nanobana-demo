from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict

from flask import Flask, jsonify, render_template

from app.config import load_config, resolve_size, validate_request
from app.gemini_client import GeminiImageClient


def create_app(config_path: Path) -> Flask:
    app = Flask(__name__)

    @app.route("/")
    def index() -> str:
        config = load_config(config_path)
        return render_template(
            "index.html",
            prompt=config.request.prompt,
            resolution=config.request.resolution_level,
            size=resolve_size(config.request),
            image_count=config.request.image_count,
            output_format=config.output.format,
        )

    @app.post("/api/test")
    def api_test() -> Any:
        config = load_config(config_path)
        validate_request(config.request)
        size = resolve_size(config.request)

        client = GeminiImageClient(config.api)
        images = client.generate_images(
            prompt=config.request.prompt,
            size=size,
            image_count=1,
            image_format=config.output.format,
        )
        return jsonify(
            {
                "status": "ok",
                "message": "Connection succeeded.",
                "generated": len(images),
            }
        )

    return app


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Gemini Nano Banana Pro demo web app")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config/sample_config.yaml"),
        help="Path to YAML config file.",
    )
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=5000)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    app = create_app(args.config)
    app.run(host=args.host, port=args.port, debug=False)


if __name__ == "__main__":
    main()
