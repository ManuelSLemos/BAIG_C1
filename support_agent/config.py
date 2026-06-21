# ─────────────────────────────────────────────────────────────────────────────
#  CONFIGURACIÓN DEL MODELO  (un único sitio donde cambiarlo)
#
#  Por defecto usamos Gemini 2.5 Flash vía Google AI Studio (lee GOOGLE_API_KEY
#  del .env). Es rápido y fiable generando SQL.
#
#  ¿Quieres usar Ollama (local) en su lugar? Descomenta las dos líneas de abajo
#  (necesitas un modelo capaz, p.ej. `ollama pull qwen2.5-coder:7b`):
#
#     from google.adk.models import LiteLlm
#     MODELO = LiteLlm(model="ollama_chat/qwen2.5-coder:7b")
# ─────────────────────────────────────────────────────────────────────────────

MODELO = "gemini-2.5-flash"
