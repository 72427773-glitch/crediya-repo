"""
CC-001 / T28 · Límite de intentos fallidos de DNI.
Regla: máximo DNI_MAX_INTENTOS (5) fallos por DNI_VENTANA_SEG (600 s = 10 min) por origen.
Al superarlo se responde HTTP 429 con el mensaje E08.

Uso en app.py (ver docs/CC-001_integracion.md):
    from limite_intentos import bloqueado, registrar_fallo, limpiar_fallos, MENSAJE_E08
"""
import os
import time
import threading
from collections import defaultdict, deque
from flask import request

MAX_INTENTOS = int(os.getenv("DNI_MAX_INTENTOS", "5"))
VENTANA_SEG = int(os.getenv("DNI_VENTANA_SEG", "600"))
MENSAJE_E08 = "Demasiados intentos. Intenta nuevamente en 10 minutos."

_fallos = defaultdict(deque)   # clave -> instantes (time.time()) de cada fallo
_lock = threading.Lock()


def _clave():
    """Origen del intento. En pruebas (CREDIYA_TEST=1) se usa la cabecera X-Test-Client
    para que cada caso de prueba tenga su propio contador. En producción: IP real."""
    if os.getenv("CREDIYA_TEST") == "1" and request.headers.get("X-Test-Client"):
        return "test:" + request.headers["X-Test-Client"]
    return request.remote_addr or "desconocido"


def _purgar(cola, ahora):
    while cola and ahora - cola[0] > VENTANA_SEG:
        cola.popleft()


def segundos_restantes():
    """0 si no está bloqueado; si lo está, segundos que faltan para que expire el bloqueo."""
    ahora = time.time()
    with _lock:
        cola = _fallos[_clave()]
        _purgar(cola, ahora)
        if len(cola) >= MAX_INTENTOS:
            return int(VENTANA_SEG - (ahora - cola[0])) + 1
    return 0


def bloqueado():
    return segundos_restantes() > 0


def registrar_fallo():
    ahora = time.time()
    with _lock:
        cola = _fallos[_clave()]
        _purgar(cola, ahora)
        cola.append(ahora)
        return len(cola)


def limpiar_fallos():
    """Llamar cuando el DNI es válido y se crea la sesión."""
    with _lock:
        _fallos.pop(_clave(), None)
