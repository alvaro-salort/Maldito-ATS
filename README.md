<div align="center">

<pre>
   *                                            (     
 (  `        (  (          )        (      *   ))\ )  
 )\))(     ) )\ )\ ) (  ( /(        )\   ` )  /(()/(  
((_)()\ ( /(((_|()/( )\ )\())(   ((((_)(  ( )(_))(_)) 
(_()((_))(_))_  ((_)|(_|_))/ )\   )\ _ )\(_(_()|_))   
|  \/  ((_)_| | _| | (_) |_ ((_)  (_)_\(_)_   _/ __|  
| |\/| / _` | / _` | | |  _/ _ \   / _ \   | | \__ \  
|_|  |_\__,_|_\__,_| |_|\__\___/  /_/ \_\  |_| |___/  
                                                      
</pre>

### El framework de búsqueda laboral con Inteligencia Artificial para Argentina y Latinoamérica

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10+-brightgreen.svg)](https://www.python.org/)
[![Antigravity Ready](https://img.shields.io/badge/Antigravity-Compatible-4285F4.svg)](AGENTS.md)
[![OpenCode Ready](https://img.shields.io/badge/OpenCode-Compatible-orange.svg)](OPENCODE.md)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg)](https://github.com/alvaro-salort/Maldito-ATS/pulls)

*Multi-agente, 100% en español, compatible con **Google Antigravity**, **OpenCode**, **Claude Code**, **Cursor** y modelos abiertos (DeepSeek, Gemini, Ollama).*

</div>

---

## ¿Qué es Maldito ATS?

**Maldito ATS** convierte tu repositorio local y tu asistente de IA en un equipo personal de búsqueda laboral adaptado al mercado de **Argentina y Latinoamérica** (esquema bimonetario ARS/USD, relación de dependencia vs. Contractor/Monotributo Tech, filtros ATS y alta competencia):

- **Fuente única de verdad ([`PERFIL.md`](PERFIL.md))**: todos tus datos, idiomas, expectativas ARS/USD y logros en un solo archivo.
- **Prospección de ofertas**: estrategias para LinkedIn Jobs, Bumeran, Zonajobs, Computrabajo, Get on Board y portales remotos en USD.
- **Evaluación objetiva (Fit Scoring)**: compuertas previas de modalidad/idioma y puntuación ponderada contra tus requisitos reales.
- **CVs y Cartas ATS sin dependencias pesadas**: plantillas HTML/Markdown listas para imprimir a PDF desde cualquier navegador (`Ctrl+P` -> PDF) con viñetas en **Fórmula Google XYZ** (*"Logré [X], medido por [Y], haciendo [Z]"*), más una alternativa ligera en LaTeX para Overleaf.
- **Respuestas a formularios ATS, LinkedIn y Networking**: textos con límite de caracteres verificados, mensajes *cold outreach* y *follow-ups*.
- **Entrevistas, capacitación y sueldos**: simulador STAR, mapas de calor de brechas técnicas y herramientas Python para convertir encuestas `.xlsx`/`.csv` (Sysarmy/Openqube), comparar ofertas ARS/USD y validar la capa de texto del PDF.

---

## Uso con Antigravity, OpenCode, Claude Code y Cursor

El framework evita duplicar instrucciones utilizando estándares abiertos:

- **Google Antigravity**: abrís el repositorio como workspace y Antigravity carga automáticamente [`AGENTS.md`](AGENTS.md) (reglas globales) y las 12 skills portables de [`.agents/skills/`](.agents/skills/). Podés pedir cualquier flujo en lenguaje natural o invocar los comandos de [`.claude/commands/`](.claude/commands/).
- **OpenCode / Cursor / Codex**: leen [`AGENTS.md`](AGENTS.md), [`OPENCODE.md`](OPENCODE.md) y [`.agents/skills/`](.agents/skills/).
- **Claude Code**: lee [`CLAUDE.md`](CLAUDE.md) y [`.claude/commands/`](.claude/commands/).

---

## Comandos del Asistente

| Comando | Acción |
|---|---|
| `/configuracion` | Completa [`PERFIL.md`](PERFIL.md) leyendo tus documentos de `documentos/` o mediante entrevista guiada. |
| `/postular` | Evalúa fit, adapta tu CV (HTML imprimible o `.tex`), redacta carta de 1 página y respuestas de formulario. |
| `/evaluar` | Clasifica y puntúa vacantes pendientes guardadas en `buscador_empleos/empleos_vistos.json`. |
| `/entrevista` | Simula entrevistas técnicas/conductuales (STAR) y prepara negociación salarial ARS/USD. |
| `/linkedin` | Audita y propone titulares con palabras clave y sección *Acerca de*. |
| `/mensajes` | Genera mensajes directos (*cold outreach*) para recruiters/hiring managers y correos de seguimiento. |
| `/comparar-ofertas` | Compara propuestas considerando ARS bruto/neto, USD contractor, aguinaldo, prepaga, IPC y vacaciones. |
| `/resultado` | Registra o actualiza postulaciones en `registro_postulaciones.csv`. |
| `/reporte` | Genera un dashboard interactivo en HTML (`reporte_postulaciones.html`) con métricas de tu búsqueda. |
| `/expandir` | Propone roles adyacentes y amplía las consultas de búsqueda según tu perfil. |
| `/reiniciar` | Restablece [`PERFIL.md`](PERFIL.md) o limpia `empleos_vistos.json` para empezar de nuevo. |

---

## Estructura del Repositorio

```text
Maldito-ATS/
├── PERFIL.md                 # Fuente única de verdad con tu perfil, idiomas, logros XYZ y pretensión ARS/USD
├── AGENTS.md                 # Reglas y arquitectura agnóstica (Antigravity, OpenCode, Cursor)
├── CLAUDE.md / OPENCODE.md   # Punteros de compatibilidad para Claude Code y OpenCode
├── .agents/skills/           # 12 skills portables (asistente, buscador, capacitación, portales y XYZ)
├── .claude/commands/         # 11 comandos interactivos en español
├── cv/                       # Plantilla HTML imprimible a PDF (plantilla_cv.html) + alternativa .tex
├── cartas_presentacion/      # Plantilla HTML (plantilla_carta.html) y Markdown (carta_ejemplo.md)
├── plantillas/               # Modelos de mensajes de LinkedIn y emails de seguimiento
├── documentos/               # Carpeta local ignorada por Git (cv, linkedin, titulos, postulaciones, avisos)
├── buscador_empleos/         # Estado local de vacantes vistas y evaluadas
├── investigacion_empresas/   # Caché local de análisis de empresas (TTL 30 días)
├── capacitacion/             # Mapas de calor de brechas y planes de estudio
├── herramientas/             # Scripts Python (sueldos .xlsx/.csv, comparador, validador PDF, seguridad)
└── pruebas/                  # Suite de pruebas automatizadas (pytest / unittest)
```

---

## Guía de Inicio Rápido

Consulta el paso a paso completo en [`INICIO_RAPIDO.md`](INICIO_RAPIDO.md).

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/alvaro-salort/Maldito-ATS.git
   cd Maldito-ATS
   ```

2. **Instalar dependencias Python:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Cargar tus documentos (opcional):**
   Coloca tu CV actual o export de LinkedIn en `documentos/cv/` y `documentos/linkedin/`.

4. **Configurar tu perfil:**
   Abrí el proyecto en **Antigravity**, **OpenCode**, **Claude Code** o **Cursor** y ejecutá:
   ```text
   /configuracion
   ```

> [!TIP]
> No necesitás instalar LaTeX: las plantillas HTML (`cv/plantilla_cv.html` y `cartas_presentacion/plantilla_carta.html`) se abren en el navegador y se guardan como PDF con texto 100% seleccionable para sistemas ATS.

---

## Privacidad y Seguridad

> [!WARNING]
> Nunca subas datos personales reales (teléfono, DNI, CVs generados ni `registro_postulaciones.csv`) a un repositorio público en GitHub.

- Tus documentos personales, CVs/cartas generadas, `registro_postulaciones.csv`, `datos_salarios.json` y reportes quedan excluidos en [`.gitignore`](.gitignore).
- Podés verificar que todas las guardas de privacidad estén activas y correr la suite de pruebas con:
  ```bash
  python3 herramientas/guardas_seguridad.py
  python3 -m pytest -v pruebas/
  ```

---

## Agradecimientos y Créditos

Este proyecto se inspiró y apoya en trabajo de la comunidad open source:

- **[Mads Lorentzen / ai-job-search](https://github.com/MadsLorentzen/ai-job-search)**: por la arquitectura original de flujos de postulación, compuertas de evaluación, formularios y capacitación asistida por IA.
- **[Param Choudhary / ResumeSkills](https://github.com/Paramchoudhary/ResumeSkills)**: por las metodologías de viñetas con fórmula Google XYZ, optimización de perfil y networking.

---

## Licencia

Distribuido bajo la Licencia MIT. Consulta [LICENSE](LICENSE) para más detalles.
