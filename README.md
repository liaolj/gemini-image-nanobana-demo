# Gemini Nano Banana Pro Text-to-Image Demo

This demo showcases a configurable, extensible pipeline for generating images with **Gemini Nano Banana Pro**. The system focuses on:

- Parsing user-provided prompts.
- Supporting resolution levels (1K/2K/4K) and custom sizes.
- Allowing output format selection (PNG/JPEG/WebP).
- Generating multiple images per request.
- Driving everything from a configuration file for easy testing.

## High-level flow

1. **Load config** (`config/sample_config.yaml`) and expand environment variables.
2. **Validate request** (prompt, resolution preset, image count).
3. **Resolve size**: custom size overrides resolution preset; fall back to 1024×1024.
4. **Call Gemini Nano Banana Pro API** with a structured payload.
5. **Write outputs** to the configured directory as individual files.

## Configuration structure

```yaml
api:
  api_key: "${GEMINI_API_KEY}"
  endpoint: "https://generativelanguage.googleapis.com"
  model: "gemini-nano-banana-pro"
  timeout_seconds: 60

request:
  prompt: "A futuristic city floating above the ocean at sunset, cinematic lighting"
  resolution_level: "2K"       # 1K / 2K / 4K
  size:
    width: 2048                # Custom size overrides resolution_level
    height: 1152
  image_count: 3               # Batch generation

output:
  directory: "outputs"
  filename_prefix: "nano_banana"
  format: "png"                # png / jpeg / webp
```

## Payload shape (Gemini call)

```json
{
  "contents": [
    {
      "role": "user",
      "parts": [{"text": "<prompt>"}]
    }
  ],
  "generationConfig": {
    "responseModalities": ["IMAGE"],
    "imageConfig": {
      "width": 2048,
      "height": 1152,
      "mimeType": "image/png",
      "numberOfImages": 3
    }
  }
}
```

## Run

```bash
python -m app.main --config config/sample_config.yaml
```

## Web UI (connection test)

This UI adds a **测试通信链接** button that triggers a real API call with your configured prompt, size, and format to verify your local proxy/relay link.

```bash
python -m app.web_app --config config/sample_config.yaml --host 0.0.0.0 --port 5000
```

Then open `http://localhost:5000` and click the button to confirm connectivity.

Output files are saved as:

```
outputs/nano_banana_1.png
outputs/nano_banana_2.png
outputs/nano_banana_3.png
```

## Extensibility notes

- **Config-driven**: replace YAML with JSON or CLI overrides easily.
- **Pure modules**: `config.py`, `gemini_client.py`, and `output.py` are isolated for testing.
- **Validation hooks**: expand `validate_request` for new constraints or advanced logic.
