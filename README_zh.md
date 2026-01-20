# Gemini Nano Banana Pro 文生图演示

本项目提供一个可配置、可扩展的 Gemini Nano Banana Pro 文生图（Text-to-Image）演示流程，重点支持：

- 解析用户输入的提示词（Prompt）。
- 支持分辨率级别（1K/2K/4K）与自定义尺寸（宽 × 高）。
- 支持输出格式（PNG/JPEG/WebP）。
- 支持一次性批量生成多张图片并保存为独立文件。
- 通过配置文件集中管理所有参数，便于测试与扩展。

## 调用流程概览

1. **加载配置**（`config/sample_config.yaml`），并展开环境变量（如 API Key）。
2. **校验请求**（提示词、分辨率级别、数量、尺寸合法性）。
3. **解析尺寸**：自定义尺寸优先，否则使用分辨率预设；默认 1024×1024。
4. **调用 Gemini Nano Banana Pro API** 生成图片。
5. **写入输出文件**，每张图片保存为独立文件。

## 配置结构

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
    width: 2048                # 自定义尺寸优先于 resolution_level
    height: 1152
  image_count: 3               # 批量生成数量

output:
  directory: "outputs"
  filename_prefix: "nano_banana"
  format: "png"                # png / jpeg / webp
```

## Gemini 请求 Payload 结构示例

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

## 运行（命令行）

```bash
python -m app.main --config config/sample_config.yaml
```

输出文件示例：

```
outputs/nano_banana_1.png
outputs/nano_banana_2.png
outputs/nano_banana_3.png
```

## Web UI 连接测试

Web UI 提供“测试通信链接”按钮，用于验证本地中转/代理 API 是否可用。点击按钮将使用当前配置执行一次实际的生成请求并返回状态。

```bash
python -m app.web_app --config config/sample_config.yaml --host 0.0.0.0 --port 5000
```

浏览器打开 `http://localhost:5000`，点击 **测试通信链接** 即可查看结果。

## 可扩展性建议

- **配置驱动**：可替换为 JSON 或 CLI 参数覆盖。
- **模块清晰**：`config.py`、`gemini_client.py`、`output.py` 均可单独测试。
- **校验扩展**：可在 `validate_request` 中增加更多业务规则。
