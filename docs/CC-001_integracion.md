# CC-001 · Integrar el límite de intentos de DNI en app.py (tarea T28)

1. Copiar `limite_intentos.py` junto a `app.py`.
2. En `app.py`, importar:
```python
from limite_intentos import bloqueado, registrar_fallo, limpiar_fallos, MENSAJE_E08
```
3. En la ruta de ingreso con DNI (la que valida el DNI y crea la sesión), agregar:
```python
# --- al INICIO de la ruta de ingreso ---
if bloqueado():
    return jsonify({"error": MENSAJE_E08, "codigo": "E08"}), 429

# --- donde hoy devuelves E01 (DNI sin 8 dígitos) o E02 (DNI no registrado), ANTES del return ---
registrar_fallo()

# --- cuando el DNI es válido y se crea la sesión ---
limpiar_fallos()
```
4. En `index.html`, mostrar el mensaje cuando la respuesta sea 429 (igual que E01/E02, bajo el campo DNI).
5. Rama y commit:
```bash
git checkout -b cc-001-limite-dni
git add limite_intentos.py app.py index.html
git commit -m "CC-001 T28: limite de 5 intentos de DNI por 10 min (E08)"
git push -u origin cc-001-limite-dni
```
6. Probar: `PS-06` del plan de pruebas (`pytest tests -k PS_06 -v`) y registrar el resultado.

Ajustar el nombre de la función `jsonify` y la forma de devolver errores al formato que ya use tu `app.py`.
Para pruebas automáticas, iniciar el servidor con la variable `CREDIYA_TEST=1`:
```bash
set CREDIYA_TEST=1        # Windows (CMD)      | PowerShell: $env:CREDIYA_TEST="1"
python app.py             # Linux/macOS: CREDIYA_TEST=1 python app.py
```
