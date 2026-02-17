"""Observability configuration — OpenTelemetry + Azure Application Insights.

Configures traces, metrics, and logs to flow from Agent Framework
into Azure Application Insights for end-to-end observability.
"""

import logging
import os

from src.config import get_app_insights_connection_string

logger = logging.getLogger(__name__)


def configure_observability() -> None:
    """Configure OpenTelemetry with Azure Application Insights exporter.

    Call this once at application startup, before creating any agents or workflows.

    Uses the third-party setup pattern:
    1. configure_azure_monitor() — sets up OTel exporters for App Insights
    2. enable_instrumentation() — activates Agent Framework's telemetry code paths

    Telemetry captured automatically by Agent Framework:
    - Distributed traces: agent invocations, chat completions, tool calls, workflow steps
    - Metrics: token usage, request duration, function execution counts
    - Logs: structured logs with trace correlation IDs
    """
    connection_string = get_app_insights_connection_string()

    if connection_string:
        try:
            from azure.monitor.opentelemetry import configure_azure_monitor
            from agent_framework.observability import create_resource, enable_instrumentation

            configure_azure_monitor(
                connection_string=connection_string,
                resource=create_resource(),
                enable_live_metrics=True,
            )

            enable_sensitive = os.environ.get("ENABLE_SENSITIVE_DATA", "false").lower() == "true"
            enable_instrumentation(enable_sensitive_data=enable_sensitive)

            logger.info("Observability configured: Azure Application Insights + Agent Framework instrumentation")
        except ImportError:
            logger.warning(
                "azure-monitor-opentelemetry not installed. "
                "Install with: pip install azure-monitor-opentelemetry"
            )
    else:
        # Fallback: use Agent Framework's built-in OTel configuration (env-var driven)
        try:
            from agent_framework.observability import configure_otel_providers

            configure_otel_providers()
            logger.info("Observability configured via OTEL environment variables")
        except Exception:
            logger.info("No observability backend configured — telemetry disabled")
