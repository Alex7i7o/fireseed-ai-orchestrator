# Developed by FireSeed - Fueling Innovation
from django.apps import AppConfig


class AIOrchestratorPluginConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "plugins.ai_orchestrator.backend"
    label = "plugin_ai_orchestrator"

    def ready(self) -> None:
        from backend_core.hooks import registry
        from .hooks import on_booking_cancelled_proactive_hook

        registry.register("after_booking_cancel", on_booking_cancelled_proactive_hook)
