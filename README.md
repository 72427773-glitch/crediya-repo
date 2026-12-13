# Asistente CrediYa

Agente conversacional web con IA generativa (Gemini) integrado en **modo de solo lectura** a una base de datos de créditos (SQLite, datos sintéticos).
El cliente se identifica con su DNI y consulta, en lenguaje natural, sus créditos, próxima cuota, historial de pagos y situación de mora.

Proyecto del curso **Taller de Proyectos 1** · Universidad Continental · Grupo 9 · Docente: Oscar Edgardo Ríos Cassana.

## Integrantes
| Integrante | Rol |
|---|---|
| Rafael Sosa Ortiz | Product Owner / QA y Seguridad |
| Deyvin Steven Anchiraico Uscuvilca | Líder técnico Backend / BD e IA |
| Rossy Reyes Campos | Scrum Master / Líder UX-UI |
| Johana Miriam Gamarra Gozar | Analista de pruebas y documentación |

## Requisitos
- Python 3.10 o superior
- Clave de API de Gemini

## Instalación
```bash
git clone https://github.com/<usuario>/<repositorio>.git
cd <repositorio>
python -m venv venv
venv\Scripts\activate          # Windows   (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # Linux/macOS: cp .env.example .env
# editar .env y escribir la clave de API
python crear_bd.py             # crea la base SQLite desde el Excel de datos sintéticos
python app.py                  # http://127.0.0.1:5000
```

## Pruebas
```bash
pip install -r requirements-dev.txt
python scripts/listar_rutas.py            # muestra las rutas reales de app.py
# ajustar tests/config.py con esas rutas y con un DNI de prueba
python scripts/dni_de_prueba.py           # lista DNI de la base sintética
pytest tests -v                           # con el servidor corriendo; genera resultados/resultados_pruebas.csv
python scripts/medir_rendimiento.py       # 30 consultas: % <= 10 s, media y percentil 90
python scripts/estadisticas_piloto.py resultados/piloto_registro.csv
```

## Gestión del proyecto
- Tablero de tareas y de cambios en Trello (Asistente CrediYa).
- Cronograma y línea base en GanttPRO: v1.0 (17/11/2026) y v1.1 (30/11/2026).
- Hitos: H0 (17/11), H1 (17/11), H2 (01/12), H3 (15/12), H4 (29/12/2026). Ver `CHANGELOG.md`.
- Cada solicitud de cambio (CC-00X) se desarrolla en una rama `cc-00X-descripcion` y se integra con un Pull Request.

## Seguridad
- Conexión a la base de datos de solo lectura y consultas parametrizadas.
- El identificador del cliente se toma de la sesión, nunca del modelo.
- Los campos internos (score, provisión, clasificación) no se envían al modelo.
- No subir `.env` ni claves al repositorio.
