import time
import random
import logging
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from prometheus_client import start_http_server
import structlog
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = structlog.get_logger()

# Setup OpenTelemetry tracing
trace.set_tracer_provider(TracerProvider())
tracer = trace.get_tracer(__name__)

# Configure Jaeger exporter
jaeger_exporter = JaegerExporter(
    agent_host_name="jaeger",
    agent_port=6831,
)

span_processor = BatchSpanProcessor(jaeger_exporter)
trace.get_tracer_provider().add_span_processor(span_processor)

# Prometheus metrics
REQUEST_COUNT = Counter(
    'http_requests_total', 
    'Total HTTP requests', 
    ['method', 'handler', 'status']
)

REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds', 
    'HTTP request latency', 
    ['method', 'handler']
)

# Initialize FastAPI app
app = FastAPI(title="VibeMontior Service", version="1.0.0")

# Instrument FastAPI with OpenTelemetry
FastAPIInstrumentor.instrument_app(app)
RequestsInstrumentor().instrument()

# Middleware for metrics and logging
@app.middleware("http")
async def monitor_requests(request, call_next):
    start_time = time.time()
    
    # Create a span for this request
    with tracer.start_as_current_span(f"{request.method} {request.url.path}") as span:
        span.set_attribute("http.method", request.method)
        span.set_attribute("http.url", str(request.url))
        
        # Log request start
        logger.info(
            "Request started",
            method=request.method,
            path=request.url.path,
            client_ip=request.client.host
        )
        
        response = await call_next(request)
        
        # Calculate latency
        process_time = time.time() - start_time
        
        # Record metrics
        REQUEST_COUNT.labels(
            method=request.method,
            handler=request.url.path,
            status=response.status_code
        ).inc()
        
        REQUEST_LATENCY.labels(
            method=request.method,
            handler=request.url.path
        ).observe(process_time)
        
        # Add span attributes
        span.set_attribute("http.status_code", response.status_code)
        span.set_attribute("http.response_time", process_time)
        
        # Log request completion
        logger.info(
            "Request completed",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration=process_time,
            client_ip=request.client.host
        )
        
        return response

@app.get("/")
async def root():
    """Root endpoint with random processing time to simulate real workload."""
    with tracer.start_as_current_span("process_root_request") as span:
        # Simulate some processing time
        processing_time = random.uniform(0.1, 0.5)
        span.set_attribute("processing_time", processing_time)
        
        logger.info("Processing root request", processing_time=processing_time)
        time.sleep(processing_time)
        
        return {"message": "Hello from VibeMontior!", "timestamp": time.time()}

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    with tracer.start_as_current_span("health_check") as span:
        logger.info("Health check requested")
        return {"status": "healthy", "timestamp": time.time()}

@app.get("/slow")
async def slow_endpoint():
    """Intentionally slow endpoint to demonstrate latency monitoring."""
    with tracer.start_as_current_span("slow_processing") as span:
        # Simulate slow processing
        processing_time = random.uniform(1.0, 3.0)
        span.set_attribute("processing_time", processing_time)
        
        logger.info("Processing slow request", processing_time=processing_time)
        time.sleep(processing_time)
        
        return {"message": "This was slow!", "processing_time": processing_time}

@app.get("/error")
async def error_endpoint():
    """Endpoint that randomly fails to demonstrate error monitoring."""
    with tracer.start_as_current_span("error_prone_processing") as span:
        if random.random() < 0.5:
            logger.error("Simulated error occurred")
            span.set_attribute("error", True)
            raise HTTPException(status_code=500, detail="Simulated error")
        
        logger.info("Error endpoint succeeded")
        return {"message": "No error this time!"}

@app.get("/users/{user_id}")
async def get_user(user_id: int):
    """Parametrized endpoint to demonstrate different URL patterns."""
    with tracer.start_as_current_span("get_user") as span:
        span.set_attribute("user_id", user_id)
        
        logger.info("Getting user", user_id=user_id)
        
        # Simulate user lookup time
        lookup_time = random.uniform(0.05, 0.2)
        time.sleep(lookup_time)
        
        if user_id <= 0:
            logger.warning("Invalid user ID requested", user_id=user_id)
            raise HTTPException(status_code=400, detail="Invalid user ID")
        
        return {
            "user_id": user_id,
            "username": f"user_{user_id}",
            "status": "active",
            "lookup_time": lookup_time
        }

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    from fastapi import Response
    metrics_text = generate_latest().decode('utf-8')
    return Response(
        content=metrics_text,
        media_type="text/plain; version=0.0.4; charset=utf-8"
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
