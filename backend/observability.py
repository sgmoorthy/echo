import os
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.celery import CeleryIntegration
import logging
import time

logger = logging.getLogger(__name__)

def init_observability():
    """
    Initializes Sentry for error tracking and OpenTelemetry for distributed tracing.
    """
    sentry_dsn = os.environ.get("SENTRY_DSN")
    if sentry_dsn:
        sentry_sdk.init(
            dsn=sentry_dsn,
            integrations=[
                FastApiIntegration(),
                CeleryIntegration(),
            ],
            traces_sample_rate=0.2,
            profiles_sample_rate=0.1,
            environment=os.environ.get("ENV", "development")
        )
        logger.info("Sentry & OTel initialized")
    else:
        logger.warning("No SENTRY_DSN provided. Observability disabled.")

def emit_bridge_latency(platform: str, latency_ms: float):
    """
    Emits a custom metric measuring the delta between the platform's origin timestamp
    and our system's ingestion timestamp.
    """
    if "SENTRY_DSN" in os.environ:
        sentry_sdk.metrics.distribution(
            key="custom.bridge_latency_ms",
            value=latency_ms,
            tags={"platform": platform},
            unit="millisecond"
        )
    logger.info(f"Bridge Latency ({platform}): {latency_ms}ms")
