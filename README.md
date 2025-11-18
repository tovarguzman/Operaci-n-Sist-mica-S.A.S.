# Simulación de Proceso Productivo — Operación Sistémica S.A.S.

Aplicación de escritorio (Tkinter) que simula el flujo productivo descrito en el diagrama. Permite:
- Registrar entradas de recepción de mercancía por un "wizard" (interfaz con mouse).
- Seguir decisiones del proceso (producto conforme/no conforme, disponibilidad, entregas, reclamos).
- Guardar registros en formato JSON y un TXT legible como respaldo.
- Visualizar todos los registros guardados en una tabla y ver detalles.

---

---

## Estructura del proyecto

- `main.py` — Punto de entrada. Ejecuta la GUI.
- `process_gui.py` — Interfaz gráfica (wizard y tabla).
- `process_logic.py` — Lógica del proceso y persistencia (JSON + TXT).
- `process_context.py` — Definición de `ProcessContext`.
- `inventory_records.json` — Archivo generado/actualizado por la app (lista de objetos).
- `inventory_records.txt` — Exportación legible

---

## Cómo ejecutar la aplicación

1. Abre una terminal y ve a la carpeta del proyecto:
   ```
   cd /ruta/al/proyecto
   ```

2. Ejecuta la aplicación:
   ```
   python main.py
   ```

4. Uso de la ventana:
   - Al iniciar verás dos opciones:
     - **Ver inventario (tabla)**: muestra `inventory_records.json` en una tabla con columnas y detalle por fila.
     - **Agregar entrada (iniciar simulación)**: inicia el wizard para registrar una recepción y procesarla siguiendo el diagrama.
   - Completa los campos con el mouse y botones.
   - Al finalizar (pantalla FIN) el registro se guarda en:
     - `inventory_records.json` (estructura: lista de objetos).
     - `inventory_records.txt` (copia legible, append).
   - Puedes volver a la opción "Ver inventario" para revisar los registros añadidos.

---





