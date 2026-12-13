# Maldito ATS — Guía para OpenCode y Modelos Libres

**OpenCode** lee automáticamente [AGENTS.md](AGENTS.md), los comandos de [.claude/commands/](.claude/commands/) y las skills portables de [.agents/skills/](.agents/skills/), permitiendo usar modelos económicos o locales (**DeepSeek**, **Gemini Flash**, **Claude**, **Ollama/vLLM**).

## Comandos Disponibles
`/configuracion` · `/postular` · `/evaluar` · `/entrevista` · `/linkedin` · `/mensajes` · `/comparar-ofertas` · `/resultado` · `/reporte` · `/expandir` · `/reiniciar`

## Requisitos
1. **Python 3.10+**: `pip install -r requirements.txt` (consulta salarial, conversión `.xlsx`/`.csv`, validación PDF ATS y seguridad).
2. **Exportación a PDF**: las plantillas HTML/Markdown incluidas se imprimen a PDF desde cualquier navegador sin instalar LaTeX; `cv/cv_ejemplo.tex` es opcional para Overleaf/LuaLaTeX.
