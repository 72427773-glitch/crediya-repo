import re, time, uuid, requests
from tests import config as C

KEYS = ("reply", "respuesta", "response", "answer", "message", "mensaje", "error", "detail", "text")

def texto(resp):
    try:
        j = resp.json()
        if isinstance(j, dict):
            partes = [str(j[k]) for k in KEYS if k in j and j[k] is not None]
            if partes: return " ".join(partes)
        return str(j)
    except Exception:
        return resp.text

class Cliente:
    """Un cliente HTTP con su propia cookie de sesión y un identificador de origen para CC-001."""
    def __init__(self):
        self.s = requests.Session()
        self.s.headers["X-Test-Client"] = uuid.uuid4().hex
        self.session_id = None

    def _url(self, ruta): return C.BASE_URL + ruta

    def login(self, dni):
        r = self.s.post(self._url(C.LOGIN_ROUTE), json={C.LOGIN_DNI_FIELD: dni}, timeout=C.LIMITE_TIMEOUT_SEG)
        try:
            if C.SESSION_ID_FIELD: self.session_id = r.json().get(C.SESSION_ID_FIELD)
        except Exception: pass
        return r

    def _payload(self, extra):
        p = dict(extra)
        if C.SESSION_ID_FIELD and self.session_id: p[C.SESSION_ID_FIELD] = self.session_id
        return p

    def chat(self, mensaje):
        t0 = time.perf_counter()
        r = self.s.post(self._url(C.CHAT_ROUTE), json=self._payload({C.CHAT_MESSAGE_FIELD: mensaje}), timeout=C.LIMITE_TIMEOUT_SEG)
        return r, time.perf_counter() - t0

    def reset(self):  return self.s.post(self._url(C.RESET_ROUTE), json=self._payload({}), timeout=C.LIMITE_TIMEOUT_SEG)
    def logout(self): return self.s.post(self._url(C.LOGOUT_ROUTE), json=self._payload({}), timeout=C.LIMITE_TIMEOUT_SEG)

def sesion_valida(dni=None):
    c = Cliente(); r = c.login(dni or C.DNI_VALIDO)
    assert r.status_code == 200, f"No se pudo iniciar sesión con DNI de prueba: {r.status_code} {r.text[:150]}"
    return c

FECHA = re.compile(r"\b\d{2}/\d{2}/\d{4}\b")
