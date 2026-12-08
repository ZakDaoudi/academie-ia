"""Client Azure OpenAI partagé (point de terminaison compatible OpenAI /openai/v1)."""

from openai import OpenAI

from academie.config import Settings


class LlmNotConfiguredError(RuntimeError):
    pass


def openai_client(settings: Settings) -> OpenAI:
    if not (settings.azure_openai_endpoint and settings.azure_openai_api_key):
        raise LlmNotConfiguredError("Azure OpenAI non configuré (AZURE_OPENAI_ENDPOINT / _API_KEY)")
    return OpenAI(
        base_url=settings.azure_openai_endpoint.rstrip("/") + "/openai/v1/",
        api_key=settings.azure_openai_api_key,
        timeout=30,
        max_retries=2,
    )


def chat_extra(settings: Settings) -> dict:
    """Paramètres optionnels du modèle de chat (effort de raisonnement)."""
    effort = settings.azure_openai_reasoning_effort.strip()
    return {"reasoning_effort": effort} if effort else {}


def json_schema(name: str, schema: dict) -> dict:
    """Format de réponse JSON strict (structured outputs)."""
    return {"type": "json_schema", "json_schema": {"name": name, "strict": True, "schema": schema}}
