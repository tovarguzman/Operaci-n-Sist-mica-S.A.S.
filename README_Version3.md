# Simulación de Proceso Productivo — Operación Sistémica S.A.S.

Aplicación de escritorio (Tkinter) que simula el flujo productivo descrito en el diagrama. Permite:
- Registrar entradas de recepción de mercancía por un "wizard" (interfaz con mouse).
- Seguir decisiones del proceso (producto conforme/no conforme, disponibilidad, entregas, reclamos).
- Guardar registros en formato JSON (recomendado) y un TXT legible como respaldo.
- Visualizar todos los registros guardados en una tabla y ver detalles.

---

## Requisitos

- Python 3.8 o superior.
- Tkinter (generalmente incluido con Python). En Debian/Ubuntu:
  ```
  sudo apt install python3-tk
  ```

No necesita dependencias externas.

---

## Estructura del proyecto

- `main.py` — Punto de entrada. Ejecuta la GUI.
- `process_gui.py` — Interfaz gráfica (wizard y tabla).
- `process_logic.py` — Lógica del proceso y persistencia (JSON + TXT).
- `process_context.py` — Definición de `ProcessContext`.
- `inventory_records.json` — Archivo generado/actualizado por la app (lista de objetos).
- `inventory_records.txt` — Exportación legible (append), opcional.
- `inventory_sample.json` — (opcional) muestra con datos de ejemplo.
- `tests/` — pruebas unitarias (si están incluidas).

---

## Cómo ejecutar la aplicación

1. Abre una terminal y ve a la carpeta del proyecto:
   ```
   cd /ruta/al/proyecto
   ```

2. (Opcional) crea y activa un entorno virtual:
   ```
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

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

## Formato de persistencia

- JSON (principal): `inventory_records.json` contiene un array de objetos. Cada objeto incluye:
  - `timestamp`, `producto`, `referencia`, `tipo`, `rotacion`, `ubicacion`,
  - `inventario_ref` (cantidad y ubicación para la referencia),
  - `pedido` (origen, cantidad),
  - `reporte_no_conformidad`,
  - `final_status`,
  - `history` (lista de pasos ejecutados).

- TXT (respaldo): `inventory_records.txt` contiene bloques legibles agregados por append.

---

## Importar datos de ejemplo

Si recibiste `inventory_sample.json` con registros de ejemplo:
1. Copia o renombra a `inventory_records.json` en la carpeta del proyecto:
   ```
   cp inventory_sample.json inventory_records.json
   ```
   (Windows: copia con el Explorador o `copy` en cmd)

2. Abre la app y pulsa **Ver inventario (tabla)** para ver los registros.

---

## Exportar / respaldo

- Desde la vista de tabla puedes exportar los registros a `inventory_records.txt` (append) usando el botón "Exportar TXT (append)".

---

## Personalizaciones útiles

- Cambiar ruta de archivos: en `process_logic.py` modifica los valores por defecto de `append_record_json` / `load_inventory_json` si quieres guardar en una subcarpeta (`data/inventory_records.json`).
- CSV: si necesitas integrarlo con otros sistemas, puedo añadir una función para exportar CSV.
- Cargar inventario consolidado al inicio: puedo añadir una función que lea `inventory_records.json`, consolide cantidades por referencia y precargue `ctx.inventory` al arrancar la app.

---

## Ejecución de pruebas (si están incluidas)

Si hay pruebas unitarias bajo `tests/`:
```
python -m unittest discover -v
```
o ejecuta un fichero de pruebas concreto:
```
python -m unittest tests/test_process_logic.py
```

---

## Buenas prácticas

- Hacer copias de seguridad periódicas de `inventory_records.json`.
- Si varios usuarios/procesos escriben el mismo archivo, activar un mecanismo de bloqueo (puedo añadirlo).
- Para producción, definir una carpeta `data/` y rutas absolutas o configurables.

---

## Problemas comunes

- Ventana no aparece / error relacionado con Tkinter: instala el paquete de Tk (ver Requisitos).
- Archivo JSON corrupto (parsing error): elimina o renombra `inventory_records.json` si no contiene datos válidos; la app creará uno nuevo.

---

## Contacto y siguientes pasos

Si quieres:
- que importe automáticamente `inventory_sample.json` al iniciar,
- que consolide inventario por referencia y lo muestre en la UI,
- o que añada exportación CSV / filtros de búsqueda en la tabla,

dímelo y lo implemento.
