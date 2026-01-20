from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


RESOLUTION_PRESETS = {
    "1K": (1024, 1024),
    "2K": (2048, 2048),
    "4K": (4096, 4096),
}


@dataclass
class ImageSize:
    width: int
    height: int


@dataclass
class OutputConfig:
    directory: Path
    filename_prefix: str
    format: str


@dataclass
class RequestConfig:
    prompt: str
    resolution_level: Optional[str]
    size: Optional[ImageSize]
    image_count: int


@dataclass
class ApiConfig:
    api_key: Optional[str]
    endpoint: str
    model: str
    timeout_seconds: int


@dataclass
class AppConfig:
    api: ApiConfig
    request: RequestConfig
    output: OutputConfig


def _load_yaml(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def _parse_size(raw: Optional[Dict[str, Any]]) -> Optional[ImageSize]:
    if not raw:
        return None
    return ImageSize(width=int(raw["width"]), height=int(raw["height"]))


def load_config(path: Path) -> AppConfig:
    raw = _load_yaml(path)
    api_raw = raw.get("api", {})
    request_raw = raw.get("request", {})
    output_raw = raw.get("output", {})

    api_key_raw = api_raw.get("api_key")
    api_key = os.path.expandvars(api_key_raw) if api_key_raw else None
    api = ApiConfig(
        api_key=api_key,
        endpoint=api_raw.get("endpoint", "https://generativelanguage.googleapis.com"),
        model=api_raw.get("model", "gemini-nano-banana-pro"),
        timeout_seconds=int(api_raw.get("timeout_seconds", 60)),
    )
    request = RequestConfig(
        prompt=request_raw.get("prompt", ""),
        resolution_level=request_raw.get("resolution_level"),
        size=_parse_size(request_raw.get("size")),
        image_count=int(request_raw.get("image_count", 1)),
    )
    output = OutputConfig(
        directory=Path(output_raw.get("directory", "outputs")),
        filename_prefix=output_raw.get("filename_prefix", "generated"),
        format=output_raw.get("format", "png"),
    )
    return AppConfig(api=api, request=request, output=output)


def resolve_size(request: RequestConfig) -> ImageSize:
    if request.size:
        return request.size
    if request.resolution_level:
        preset = RESOLUTION_PRESETS.get(request.resolution_level.upper())
        if preset:
            return ImageSize(width=preset[0], height=preset[1])
    return ImageSize(width=1024, height=1024)


def validate_request(request: RequestConfig) -> None:
    if not request.prompt:
        raise ValueError("Prompt must not be empty.")
    if request.image_count < 1:
        raise ValueError("image_count must be >= 1")
    if request.resolution_level and request.resolution_level.upper() not in RESOLUTION_PRESETS:
        raise ValueError(
            f"Unsupported resolution level: {request.resolution_level}. "
            f"Supported: {', '.join(RESOLUTION_PRESETS.keys())}"
        )
    if request.size:
        if request.size.width < 1 or request.size.height < 1:
            raise ValueError("size width/height must be >= 1")
