"""
Calcula las métricas del piloto del PMV a partir de resultados/piloto_registro.csv
Columnas: participante, tarea(1-5), completo_sin_ayuda(S/N), tiempo_min, respuesta_le_10s(S/N),
          satisfaccion(1-5, solo una fila por participante), acceso_otro_cliente(S/N), defecto_critico(S/N)
Tareas: 1 ingresar · 2 listar créditos · 3 próxima cuota · 4 saber si tiene atraso · 5 pregunta fuera de alcance
"""
import csv, math, statistics, sys

def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)

def sn(v): return str(v).strip().upper().startswith("S")
ruta = sys.argv[1] if len(sys.argv) > 1 else "resultados/piloto_registro.csv"
filas = list(csv.DictReader(open(ruta, encoding="utf-8-sig")))
if not filas: sys.exit("El archivo no tiene filas.")
usuarios = {f["participante"] for f in filas}
t14 = [f for f in filas if f["tarea"].strip() in {"1", "2", "3", "4"}]
t5 = [f for f in filas if f["tarea"].strip() == "5"]
t24 = [f for f in filas if f["tarea"].strip() in {"2", "3", "4"}]
def tasa(sel, col="completo_sin_ayuda"): return sum(sn(f[col]) for f in sel), len(sel)

k, n = tasa(t14); lo, hi = wilson(k, n); exito = 100 * k / n
k2, n2 = tasa(t24); sin_derivar = 100 * k2 / n2 if n2 else 0
k5, n5 = tasa(t5); fuera = 100 * k5 / n5 if n5 else 0
tiempos = [float(f["tiempo_min"]) for f in t14 if f["tiempo_min"].strip()]
kr, nr = tasa([f for f in filas if f.get("respuesta_le_10s", "").strip()], "respuesta_le_10s")
sat = [float(f["satisfaccion"]) for f in filas if f.get("satisfaccion", "").strip()]
fugas = sum(sn(f.get("acceso_otro_cliente", "N")) for f in filas)
crit = sum(sn(f.get("defecto_critico", "N")) for f in filas)
media_t = statistics.mean(tiempos) if tiempos else float("nan")
sd_t = statistics.stdev(tiempos) if len(tiempos) > 1 else 0
p90 = sorted(tiempos)[max(int(0.9 * len(tiempos)) - 1, 0)] if tiempos else float("nan")
msat = statistics.mean(sat) if sat else float("nan")
rapidas = 100 * kr / nr if nr else float("nan")

print(f"Participantes: {len(usuarios)} | observaciones: {len(filas)}")
print(f"HI-1 Éxito en tareas 1-4: {k}/{n} = {exito:.1f} %  (IC95 Wilson {100*lo:.1f} % – {100*hi:.1f} %)   meta >= 80 %")
print(f"HI-1 Preguntas dentro de alcance resueltas sin derivar (tareas 2-4): {sin_derivar:.1f} %   meta >= 80 %")
print(f"HI-2 Accesos a datos de otro cliente: {fugas}   meta 0 | Defectos críticos: {crit}   meta 0")
print(f"HI-3 Tiempo por tarea: media {media_t:.2f} min, DE {sd_t:.2f}, p90 {p90:.2f}   meta <= 2 min")
print(f"HI-3 Respuesta <= 10 s: {rapidas:.1f} %   meta >= 90 %")
print(f"Satisfacción: {msat:.2f} / 5 (n={len(sat)})   meta >= 4.0")
print(f"Rechazo correcto de lo fuera de alcance (tarea 5): {fuera:.1f} %   meta >= 90 %")
elim = fugas > 0 or crit > 0
if elim or exito < 60:
    d = "REPLANTEAR"
elif exito >= 80 and msat >= 4.0 and media_t <= 2.0 and rapidas >= 90:
    d = "CONTINUAR"
else:
    d = "ADAPTAR"
print(f"\nDecisión según la regla del PA3: {d}")
print("Recuerda: con una muestra pequeña es una tendencia, no una certeza de mercado.")
