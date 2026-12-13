# /comparar-ofertas - Comparador Multidimensional de Ofertas

Ejecuta la skill [.agents/skills/comparador-ofertas/SKILL.md](../../.agents/skills/comparador-ofertas/SKILL.md) y el script `herramientas/comparar_ofertas.py`.

## Flujo
1. Recibir los datos de 2 o más ofertas (moneda ARS/USD, sueldo bruto/neto, modalidad LCT/Contractor/Monotributo, aguinaldo, bono, prepaga, ajustes IPC y vacaciones).
2. Si se proveen archivos JSON, calcular la tabla anualizada con:
   ```bash
   python3 herramientas/comparar_ofertas.py --oferta1 a.json --oferta2 b.json --tipo-cambio 1250
   ```
3. Evaluar carga impositiva aproximada (aportes/Ganancias vs Monotributo Tech/Factura E), protección inflacionaria, prepaga y crecimiento profesional.
4. Emitir veredicto claro y argumentos de negociación.
