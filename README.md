# Simulación de Proceso Productivo — Operación Sistémica S.A.S.

Aplicación de escritorio hecha con python que simula el flujo productivo de un inventario. Permite:
- Registrar entradas de recepción de mercancía.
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

1. Descargar el proyecto

### — Descargar ZIP desde GitHub 

   1.1. En el repositorio de GitHub, haz clic en el botón **Code** (verde).

   1.2. Selecciona **Download ZIP**.

   1.3. Extrae el ZIP en cualquier carpeta de tu computador.


2. ve a la carpeta del proyecto llamada invent:

3. Ejecuta la aplicación:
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





