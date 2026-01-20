from __future__ import annotations

import base64
from dataclasses import dataclass
from typing import Any, Dict, List

import requests

from app.config import ApiConfig, ImageSize


@dataclass
class GeminiImage:
    data: bytes
    index: int


class GeminiImageClient:
    def __init__(self, config: ApiConfig) -> None:
        self._config = config

    def generate_images(
        self,
        prompt: str,
        size: ImageSize,
        image_count: int,
        image_format: str,
    ) -> List[GeminiImage]:
        payload = self._build_payload(prompt, size, image_count, image_format)
        response = requests.post(
            f"{self._config.endpoint}/v1beta/models/{self._config.model}:generateContent",
            headers={"Content-Type": "application/json"},
            params={"key": self._config.api_key} if self._config.api_key else None,
            json=payload,
            timeout=self._config.timeout_seconds,
        )
        response.raise_for_status()
        return self._parse_images(response.json())

    def _build_payload(
        self,
        prompt: str,
        size: ImageSize,
        image_count: int,
        image_format: str,
    ) -> Dict[str, Any]:
        return {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": prompt,
                        }
                    ],
                }
            ],
            "generationConfig": {
                "responseModalities": ["IMAGE"],
                "imageConfig": {
                    "width": size.width,
                    "height": size.height,
                    "mimeType": f"image/{image_format.lower()}",
                    "numberOfImages": image_count,
                },
            },
        }

    def _parse_images(self, payload: Dict[str, Any]) -> List[GeminiImage]:
        images: List[GeminiImage] = []
        candidates = payload.get("candidates", [])
        image_index = 0
        for candidate in candidates:
            for part in candidate.get("content", {}).get("parts", []):
                inline_data = part.get("inlineData")
                if not inline_data:
                    continue
                image_bytes = base64.b64decode(inline_data.get("data", ""))
                images.append(GeminiImage(data=image_bytes, index=image_index))
                image_index += 1
        return images
