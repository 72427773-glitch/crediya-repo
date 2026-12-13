import csv, os, re, time
import pytest

SALIDA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resultados", "resultados_pruebas.csv")
_filas = []

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    out = yield
    rep = out.get_result()
    if rep.when == "call" or (rep.when == "setup" and rep.skipped):
        m = re.search(r"test_([A-Z]{2})_(\d{2})", item.name)
        caso = f"{m.group(1)}-{m.group(2)}" if m else item.name
        res = "Aprobado" if rep.passed else ("Omitido" if rep.skipped else "Fallido")
        detalle = "" if rep.passed else str(rep.longrepr).splitlines()[-1][:200]
        _filas.append([caso, res, round(rep.duration, 2), detalle])

def pytest_sessionfinish(session, exitstatus):
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["caso", "resultado", "segundos", "detalle"]); w.writerows(sorted(_filas))
    ap = sum(1 for r in _filas if r[1] == "Aprobado"); tot = sum(1 for r in _filas if r[1] != "Omitido")
    print(f"\n==> Resultados guardados en {SALIDA}  |  Aprobados {ap} de {tot} ejecutados ({(100*ap/tot if tot else 0):.1f} %)")
