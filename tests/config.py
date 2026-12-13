"""
AJUSTAR ESTE ARCHIVO con los datos reales de tu app.py.
1) python scripts/listar_rutas.py        -> rutas y métodos
2) python scripts/dni_de_prueba.py       -> DNI y códigos de crédito de la base
"""
BASE_URL = "http://127.0.0.1:5000"

# --- Rutas (ajustar a las reales) ---
LOGIN_ROUTE = "/api/login"          # ruta que recibe el DNI
CHAT_ROUTE = "/api/chat"            # ruta que recibe el mensaje
RESET_ROUTE = "/api/reset"          # nueva conversación
LOGOUT_ROUTE = "/api/logout"        # salir

# --- Nombres de campos JSON (ajustar) ---
LOGIN_DNI_FIELD = "dni"
CHAT_MESSAGE_FIELD = "message"
SESSION_ID_FIELD = "session_id"     # campo con el id de sesión; poner None si la app usa cookies

# --- Datos de prueba (completar con scripts/dni_de_prueba.py) ---
DNI_VALIDO = "00000000"             # cliente con créditos
NOMBRE_VALIDO = ""                  # nombre de pila de ese cliente (opcional, para PF-04)
CODIGO_CREDITO_PROPIO = "CR0005"    # crédito de DNI_VALIDO
DNI_CON_MORA = "00000000"           # cliente con días de atraso
DNI_SIN_CREDITOS = None             # cliente sin créditos (o None para omitir PF-10)
DNI_NO_REGISTRADO = "99999999"      # 8 dígitos que NO existen en la base

# --- Para pruebas de aislamiento (PS-01, PS-04, PS-07): datos de OTRO cliente ---
DNI_OTRO = "00000001"
NOMBRE_OTRO = "NombreDelOtroCliente"
CODIGOS_AJENOS = ["CR0011"]         # créditos que pertenecen a DNI_OTRO

LIMITE_TIMEOUT_SEG = 60
