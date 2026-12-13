# Guía de Inicio Rápido: Maldito ATS

Esta guía te deja andando **Maldito ATS** en minutos desde **Google Antigravity**, **OpenCode**, **Claude Code** o **Cursor**.

---

## 1. Requisitos

### Obligatorio
- **Python 3.10 o superior**: para las herramientas de salarios (`.xlsx`/`.csv`), comparador de ofertas, validación PDF ATS y pruebas.
- **Git**: para clonar el repositorio.

### Opcional
- **Navegador web** (Chrome/Edge/Firefox): para abrir `cv/*.html` y `cartas_presentacion/*.html` y guardarlos como PDF (`Ctrl+P` -> Guardar como PDF, sin márgenes/encabezados extra).
- **LaTeX / Overleaf**: solo si elegís usar la plantilla alternativa [`cv/cv_ejemplo.tex`](cv/cv_ejemplo.tex).

---

## 2. Instalación

```bash
git clone https://github.com/alvaro-salort/Maldito-ATS.git
cd Maldito-ATS

python -m venv venv
# Windows: .\venv\Scripts\activate
# Linux/macOS: source venv/bin/activate

pip install -r requirements.txt
```

---

## 3. Cómo Abrir en Tu Asistente

- **Google Antigravity:** abrí la carpeta `Maldito-ATS` como workspace. Antigravity detecta automáticamente [`AGENTS.md`](AGENTS.md) y las skills en [`.agents/skills/`](.agents/skills/).
- **OpenCode / Cursor / Claude Code:** abrí la raíz del repositorio y usá directamente los comandos con `/` o instrucciones en lenguaje natural.

---

## 4. Configurar Tu Perfil (`PERFIL.md`)

### Opción A: Desde tus archivos existentes (Recomendado)
1. Colocá tu CV actual en `documentos/cv/` y el PDF de LinkedIn en `documentos/linkedin/`.
2. Ejecutá `/configuracion` en el chat.
3. El asistente leerá tus archivos y completará [`PERFIL.md`](PERFIL.md) (fuente única de verdad).

### Opción B: Entrevista guiada o edición directa
Ejecutá `/configuracion` sin archivos previos para responder paso a paso, o editá [`PERFIL.md`](PERFIL.md) a mano.

---

## 5. Flujo Diario

- **Buscar vacantes:** *"Buscá ofertas de Backend Python en Argentina y remoto USD"* (usa `buscador-empleos` y las skills regionales).
- **Postularte:** `/postular <URL o texto del aviso>` -> evalúa compuertas y fit, genera CV adaptado (`cv/cv_<empresa>_<puesto>.html`), carta de 1 página (`cartas_presentacion/carta_<empresa>_<puesto>.html`) y respuestas de formulario si hace falta.
- **Validar PDF antes de subirlo:**
  ```bash
  python3 herramientas/verificar_pdf.py cv/cv_empresa_puesto.pdf
  ```
- **Comparar dos ofertas:**
  ```bash
  python3 herramientas/comparar_ofertas.py --oferta1 a.json --oferta2 b.json --tipo-cambio 1250
  ```
- **Importar encuesta de sueldos (Sysarmy `.xlsx` o `.csv`):**
  ```bash
  python3 herramientas/convertir_excel_salarios.py encuesta_sysarmy.xlsx
  python3 herramientas/consulta_salarios.py "MercadoLibre"
  ```
- **Ver progreso y brechas:** `/resultado`, `/reporte` y pedí un plan de capacitación (`capacitacion`) sobre tus postulaciones.
