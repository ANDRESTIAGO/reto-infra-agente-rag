"""Cliente mínimo de Claude: una llamada, texto o JSON, con uso de tokens y latencia.

Se usa el SDK oficial `anthropic`. La API key se lee de ANTHROPIC_API_KEY (.env).
"""
import json
import time
from dataclasses import dataclass, field
from functools import lru_cache

import anthropic

from app import config


@dataclass
class LLMResult:
    text: str
    data: dict | None = None          # salida estructurada (JSON) cuando se pide esquema
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: int = 0
    stop_reason: str = ""
    error: str | None = None
    model: str = config.ANTHROPIC_MODEL
    extra: dict = field(default_factory=dict)


@lru_cache(maxsize=1)
def _client() -> anthropic.Anthropic:
    return anthropic.Anthropic(timeout=60.0, max_retries=2)


class ClaudeLLM:
    """Envoltorio fino: el agente depende de esta interfaz (fácil de sustituir en pruebas)."""

    def __init__(self, model: str = config.ANTHROPIC_MODEL, effort: str = config.LLM_EFFORT):
        self.model, self.effort = model, effort

    def complete(self, system: str, user: str, schema: dict | None = None,
                 max_tokens: int = config.LLM_MAX_TOKENS) -> LLMResult:
        output_config: dict = {"effort": self.effort}
        if schema:
            output_config["format"] = {"type": "json_schema", "schema": schema}
        start = time.perf_counter()
        try:
            response = _client().messages.create(
                model=self.model, max_tokens=max_tokens, system=system,
                messages=[{"role": "user", "content": user}], output_config=output_config,
            )
        except anthropic.APIConnectionError:
            return LLMResult("", error="sin conexión con la API", latency_ms=_ms(start), model=self.model)
        except anthropic.RateLimitError:
            return LLMResult("", error="límite de uso de la API", latency_ms=_ms(start), model=self.model)
        except anthropic.APIStatusError as exc:
            return LLMResult("", error=f"error de la API ({exc.status_code})", latency_ms=_ms(start), model=self.model)

        text = "".join(b.text for b in response.content if b.type == "text").strip()
        result = LLMResult(text, None, response.usage.input_tokens, response.usage.output_tokens,
                           _ms(start), response.stop_reason or "", model=self.model)
        if response.stop_reason == "refusal":
            result.error = "el modelo rechazó la solicitud"
        elif schema:
            try:
                result.data = json.loads(text)
            except json.JSONDecodeError:
                result.error = "respuesta JSON inválida"
        return result


def _ms(start: float) -> int:
    return int((time.perf_counter() - start) * 1000)
