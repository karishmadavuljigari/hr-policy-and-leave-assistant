# Jaeger and OpenTelemetry (day 33)

## What they are
- **OpenTelemetry** is a free, open standard (and a set of libraries) for recording *traces*,
  metrics and logs from software. Your code records spans; an exporter sends them somewhere.
- **Jaeger** is a free viewer for those traces (Apache-2.0). It runs in one container.

## Try it
1. Replace the placeholder in `docker-compose.yml`; then `docker compose up -d`.
2. Install the libraries (uv writes the versions into `uv.lock`):
   ```bash
   uv add opentelemetry-sdk opentelemetry-exporter-otlp-proto-http
   ```
   The official Python guide (<https://opentelemetry.io/docs/languages/python/getting-started/>)
   also shows the zero-code route with `opentelemetry-distro` and `opentelemetry-instrument`.
3. Run `python otel_demo.py` and open <http://127.0.0.1:16686>. Pick the service `fde-demo`.
4. Read the timeline. Add a `time.sleep(1)` in the retrieval step and find it in the picture.
5. Add a span for a step of your own service and show it to your mentor.
6. Add the same names to your real FastAPI service (request ID, model, token counts) and define three
   service indicators with alert thresholds (latency, error rate, groundedness failures).

## Names to use for model calls
The OpenTelemetry **GenAI semantic conventions** (status: development) live in their own repository:
<https://github.com/open-telemetry/semantic-conventions-genai>. The span name is
`{gen_ai.operation.name} {gen_ai.request.model}`; token counts use `gen_ai.usage.input_tokens` and
`gen_ai.usage.output_tokens`. Never put prompt text or personal data into attributes.

## Tests (no Jaeger needed)
```bash
uv run pytest -q
```

Jaeger keeps traces in memory only: they vanish when the container stops.
