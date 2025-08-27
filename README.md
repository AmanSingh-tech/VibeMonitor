# VibeMontior - FastAPI Observability Demo

A complete observability stack demonstrating metrics, logs, and traces for a FastAPI service using Prometheus, Grafana, and Jaeger.

## Architecture

- **FastAPI Service**: Dummy service with multiple endpoints
- **Prometheus**: Metrics collection and storage
- **Grafana**: Visualization dashboards for metrics and logs
- **Jaeger**: Distributed tracing
- **Loki**: Log aggregation
- **Promtail**: Log collection

## Features

### Service Endpoints
- `GET /` - Root endpoint with random processing time
- `GET /health` - Health check endpoint
- `GET /slow` - Intentionally slow endpoint (1-3s)
- `GET /error` - Endpoint that randomly fails 50% of the time
- `GET /users/{user_id}` - Parametrized endpoint for user lookup
- `GET /metrics` - Prometheus metrics endpoint

### Observability Features
- **Metrics**: Request count, latency histograms, error rates
- **Logs**: Structured JSON logs with correlation IDs
- **Traces**: Distributed tracing with OpenTelemetry and Jaeger
- **Dashboards**: Pre-configured Grafana dashboards

## Quick Start

### 1. Start the Stack
```bash
# Build and start all services
docker-compose up --build -d

# Check service status
docker-compose ps
```

### 2. Access the Services
- **FastAPI Service**: http://localhost:8000
- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090
- **Jaeger**: http://localhost:16686

### 3. Generate Traffic
```bash
# Install Python dependencies for traffic simulation
pip install requests

# Generate continuous traffic for 10 minutes
python simulate_traffic.py --duration 10 --rate 60

# Generate burst traffic
python simulate_traffic.py --burst

# Check service health
python simulate_traffic.py --check
```

### 4. View Observability Data

#### Grafana Dashboard
1. Open http://localhost:3000
2. Login with admin/admin
3. Navigate to "FastAPI Monitoring Dashboard"
4. View metrics: request rate, latency percentiles, error rates

#### Prometheus Metrics
1. Open http://localhost:9090
2. Query examples:
   - `rate(http_requests_total[5m])` - Request rate
   - `histogram_quantile(0.95, http_request_duration_seconds_bucket)` - 95th percentile latency

#### Jaeger Traces
1. Open http://localhost:16686
2. Select service "main" from dropdown
3. Click "Find Traces" to see request traces
4. Click on individual traces to see detailed spans

## Development

### Running Locally (without Docker)
```bash
# Install dependencies
pip install -r requirements.txt

# Start the FastAPI service
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# In another terminal, generate traffic
python simulate_traffic.py
```

### Service Logs
```bash
# View service logs
docker-compose logs -f app

# View all logs
docker-compose logs -f
```

### Stopping the Stack
```bash
# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## Monitoring Features

### Metrics Available
- `http_requests_total` - Total HTTP requests counter
- `http_request_duration_seconds` - Request latency histogram

### Log Fields
- `timestamp` - ISO timestamp
- `level` - Log level (INFO, ERROR, etc.)
- `method` - HTTP method
- `path` - Request path
- `status_code` - Response status code
- `duration` - Request duration in seconds
- `client_ip` - Client IP address

### Trace Information
- Request spans with timing
- Database/external service calls
- Error tracking and stack traces
- Service dependencies

## Troubleshooting

### Service Not Starting
```bash
# Check logs
docker-compose logs app

# Rebuild if needed
docker-compose up --build
```

### Metrics Not Appearing
- Ensure Prometheus is scraping the `/metrics` endpoint
- Check Prometheus targets at http://localhost:9090/targets
- Verify the app container is accessible from Prometheus container

### No Traces in Jaeger
- Check Jaeger agent is running: http://localhost:16686
- Verify OpenTelemetry configuration in the FastAPI app
- Ensure trace export is not failing (check app logs)

### Grafana Dashboard Empty
- Verify Prometheus datasource is configured correctly
- Check that metrics are being generated (run traffic simulation)
- Ensure time range is appropriate (last 1 hour)

## Performance Testing

Generate different load patterns:

```bash
# Light load
python simulate_traffic.py --duration 5 --rate 30

# Heavy load  
python simulate_traffic.py --duration 15 --rate 120

# Stress test with bursts
python simulate_traffic.py --burst
```

Monitor the impact on:
- Response times (p50, p95, p99)
- Error rates
- Resource utilization
- Service availability
