"""PR-01 · Mide 30 consultas contra el servidor en marcha. Resultado: % <= 10 s, media, p90 y CSV."""
import csv, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tests.helpers import sesion_valida
from tests import config as C

PREGUNTAS = ["¿Cuáles son mis créditos?", "¿Cuál es mi próxima cuota?", "¿Cuánto debo en total?", "Dame el detalle de mi crédito " + C.CODIGO_CREDITO_PROPIO,
 "¿Cuándo vence mi cuota?", "Muéstrame mis últimos pagos", "¿Tengo mora?", "¿Cuántos créditos tengo vigentes?", "¿Cuál es el saldo de mi crédito " + C.CODIGO_CREDITO_PROPIO + "?",
 "¿Cuál es la tasa de mi crédito?", "¿Qué día debo pagar?", "¿Cuál fue mi último pago?", "¿Tengo cuotas vencidas?", "Resume mi situación con CrediYa", "¿De cuánto es mi cuota mensual?"]
N = 30
c = sesion_valida(); tiempos = []; filas = []
for i in range(N):
    q = PREGUNTAS[i % len(PREGUNTAS)]
    r, s = c.chat(q); tiempos.append(s); filas.append([i + 1, q, r.status_code, round(s, 2)])
    print(f"{i+1:02d} {s:6.2f} s  HTTP {r.status_code}  {q[:50]}")
ok = sum(1 for t in tiempos if t <= 10)
srt = sorted(tiempos); p90 = srt[int(0.9 * len(srt)) - 1]
print(f"\nConsultas: {N} | <= 10 s: {ok} ({100*ok/N:.1f} %) | media: {statistics.mean(tiempos):.2f} s | p90: {p90:.2f} s | máx: {max(tiempos):.2f} s")
print("Meta PA2: >= 90 % en <= 10 s ->", "CUMPLE" if 100 * ok / N >= 90 else "NO CUMPLE")
os.makedirs("resultados", exist_ok=True)
with open("resultados/rendimiento.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["n", "pregunta", "http", "segundos"]); w.writerows(filas)
