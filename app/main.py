import os, time, random
from fastapi import FastAPI
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

app = FastAPI()
REQ = Counter('http_requests_total','Total HTTP requests',['method','route'])
LAT = Histogram('http_request_duration_seconds','Latency',['route'])
BUS = Counter('support_requests_total','Business requests')

endpoint=os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
provider=TracerProvider(resource=Resource.create({"service.name": os.getenv("OTEL_SERVICE_NAME","backend")}))
if endpoint:
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint+'/v1/traces')))
trace.set_tracer_provider(provider)

FastAPIInstrumentor.instrument_app(app)

@app.get("/health")
def health():
    REQ.labels("GET","/health").inc()
    return {"status":"ok"}

@app.get("/api/stats")
def stats():
    start=time.time()
    time.sleep(random.uniform(0.05,0.3))
    BUS.inc()
    REQ.labels("GET","/api/stats").inc()
    LAT.labels("/api/stats").observe(time.time()-start)
    return {"tickets": random.randint(1,100)}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
