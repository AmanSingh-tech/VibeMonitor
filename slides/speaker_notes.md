VibeMontior - Speaker Notes (5-minute Loom)

Slide 1 - Title (0:00-0:15)
- "Hi — I’m [Your Name]. I’ll show a small observability demo: a FastAPI service instrumented with Prometheus, Grafana, Jaeger, and Loki. In two minutes I’ll demo metrics, logs, and a trace, then explain what to watch for."

Slide 2 - Architecture & Goals (0:15-1:00)
- "Architecture: FastAPI app exposing /, /health, /slow, /error, /users/{id}, and /metrics. Prometheus scrapes metrics and Grafana visualizes them. Traces flow to Jaeger via OpenTelemetry. Logs go to Loki via Promtail. The goal: demonstrate request count and latency, show logs, and one trace to correlate."

Slide 3 - Demo Steps (1:00-3:00)
- Start stack or confirm it’s running:
  - `docker-compose up -d`
  - `curl -s http://localhost:8000/ | jq`
  - `curl -s http://localhost:8000/metrics | head -n 20`
- Generate traffic:
  - `python simulate_traffic.py --duration 1 --rate 60` (or `--burst`)
- In Grafana (http://localhost:3000): show Request Count panel and p95 latency panel.
- Show Logs (Loki) in Grafana Explore or `docker-compose logs app --tail=30` and point out JSON fields.
- In Jaeger (http://localhost:16686): find a recent trace, open it and expand spans to show which span is slow/errored.

Slide 4 - What to watch for (3:00-4:00)
- Metrics: spikes in request rate and increases in p95 latency.
- Logs: corresponding 4xx/5xx entries and durations.
- Traces: long spans or errors inside spans indicate where to investigate.

Slide 5 - Takeaways & Next Steps (4:00-5:00)
- "Metrics identify what, logs provide context, traces show where. Next steps: add Prometheus alert rules (high p95, high error rate), instrument more attributes in traces, and add runbook guidance."

End (final 10-15s)
- "Thanks — links and commands are in the repo README. Happy to walk deeper into alerts, instrumentation, or dashboard tweaking."
