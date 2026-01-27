import os
import logging
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.instrumentation.logging import LoggingInstrumentor

def setup_telemetry(app, service_name: str):
    # Resource setup with service name
    resource = Resource.create(attributes={
        "service.name": service_name,
        "deployment.environment": "production"
    })

    # Tracer Provider
    provider = TracerProvider(resource=resource)
    
    # OTLP Exporter (Sending to Otel Collector which forwards to Tempo)
    # Using the k8s service name 'otel-collector'
    otlp_endpoint = os.getenv("OTLP_ENDPOINT", "http://otel-collector:4317")
    processor = BatchSpanProcessor(OTLPSpanExporter(endpoint=otlp_endpoint, insecure=True))
    provider.add_span_processor(processor)
    
    trace.set_tracer_provider(provider)

    # Instrument FastAPI
    FastAPIInstrumentor.instrument_app(app, tracer_provider=provider)
    
    # Instrument Requests (for downstream calls)
    RequestsInstrumentor().instrument(tracer_provider=provider)
    
    # Instrument Logging
    LoggingInstrumentor().instrument(set_logging_format=True)
    
    logging.info(f"Telemetry setup complete for {service_name}")
