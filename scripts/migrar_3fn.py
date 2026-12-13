"""
CC-002 / T29 · Migración de la base SQLite al modelo de 10 entidades en 3FN.

Uso:
    python scripts/migrar_3fn.py --inspeccionar          # solo muestra el esquema actual (no cambia nada)
    python scripts/migrar_3fn.py --db ruta/crediya.db    # respalda y migra
Crea (si no existen): ubigeo, tramos_mora, clasificacion_riesgo; enlaza agencias->ubigeo y cartera->clasificacion_riesgo;
crea la vista v_cartera_detalle con los campos calculados (tramo, provisión).
Es idempotente: se puede ejecutar más de una vez. Hace un respaldo .bak antes de modificar.
IMPORTANTE: los nombres de columnas candidatas están al inicio; ajústalos si tu base usa otros.
"""
import argparse, glob, os, shutil, sqlite3, sys

COLS_UBI = ("departamento", "provincia", "distrito")
CAND_CLASIF = ("clasificacion_sbs", "clasificacion", "calificacion")
CAND_SIT = ("situacion",)
CAND_PROV = ("provision_pct", "pct_provision", "porcentaje_provision")
TRAMOS = [("Al día", 0, 0), ("1-8", 1, 8), ("9-30", 9, 30), ("31-60", 31, 60), ("61-90", 61, 90), ("91-120", 91, 120), (">120", 121, 99999)]

def cols(con, t):
    return [r[1] for r in con.execute(f"pragma table_info({t})")]

def existe(con, t):
    return con.execute("select 1 from sqlite_master where name=? and type='table'", (t,)).fetchone() is not None

def buscar_db():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dbs = glob.glob(os.path.join(raiz, "*.db")) + glob.glob(os.path.join(raiz, "**", "*.db"), recursive=True)
    return dbs[0] if dbs else None

def inspeccionar(con):
    print("Esquema actual:")
    for n, t in con.execute("select name,type from sqlite_master where type in ('table','view') and name not like 'sqlite_%'"):
        print(f"  [{t}] {n}: {cols(con, n)}")
        if t == "table": print(f"      filas: {con.execute(f'select count(*) from {n}').fetchone()[0]}")

def conteos(con):
    return {t: con.execute(f"select count(*) from {t}").fetchone()[0] for t in ("clientes", "creditos", "pagos", "cartera") if existe(con, t)}

def soltar(con, tabla, columnas):
    for c in columnas:
        if c in cols(con, tabla):
            try: con.execute(f"alter table {tabla} drop column {c}")
            except sqlite3.OperationalError as e: print(f"  (aviso) no se pudo eliminar {tabla}.{c}: {e}. Requiere SQLite >= 3.35; puede dejarse sin usar.")

def migrar(con):
    # 1) UBIGEO
    con.execute("create table if not exists ubigeo(id_ubigeo text primary key, departamento text not null, provincia text not null, distrito text not null, unique(departamento,provincia,distrito))")
    if existe(con, "agencias"):
        ca = cols(con, "agencias")
        if all(c in ca for c in COLS_UBI):
            if "id_ubigeo" not in ca: con.execute("alter table agencias add column id_ubigeo text references ubigeo(id_ubigeo)")
            combos = con.execute("select distinct departamento,provincia,distrito from agencias").fetchall()
            for i, (d, p, di) in enumerate(combos, 1):
                con.execute("insert or ignore into ubigeo(id_ubigeo,departamento,provincia,distrito) values (?,?,?,?)", (f"UB{i:04d}", d, p, di))
            con.execute("""update agencias set id_ubigeo=(select u.id_ubigeo from ubigeo u where u.departamento=agencias.departamento
                           and u.provincia=agencias.provincia and u.distrito=agencias.distrito) where id_ubigeo is null""")
            soltar(con, "agencias", COLS_UBI)
            print(f"  ubigeo: {con.execute('select count(*) from ubigeo').fetchone()[0]} ubicaciones")
        else: print("  (aviso) agencias no tiene departamento/provincia/distrito: se omite UBIGEO. Revisa el esquema con --inspeccionar.")
    # 2) TRAMOS_MORA
    con.execute("create table if not exists tramos_mora(id_tramo integer primary key, nombre_tramo text not null, dias_min integer not null, dias_max integer not null)")
    if con.execute("select count(*) from tramos_mora").fetchone()[0] == 0:
        con.executemany("insert into tramos_mora(nombre_tramo,dias_min,dias_max) values (?,?,?)", TRAMOS)
    # 3) CLASIFICACION_RIESGO
    con.execute("create table if not exists clasificacion_riesgo(id_clasificacion integer primary key, clasificacion_sbs text not null, situacion text not null, provision_pct real not null, unique(clasificacion_sbs,situacion,provision_pct))")
    if existe(con, "cartera"):
        cc = cols(con, "cartera")
        cl = next((c for c in CAND_CLASIF if c in cc), None); si = next((c for c in CAND_SIT if c in cc), None); pv = next((c for c in CAND_PROV if c in cc), None)
        if cl and si and pv:
            if "id_clasificacion" not in cc: con.execute("alter table cartera add column id_clasificacion integer references clasificacion_riesgo(id_clasificacion)")
            con.execute(f"insert or ignore into clasificacion_riesgo(clasificacion_sbs,situacion,provision_pct) select distinct {cl},{si},{pv} from cartera")
            con.execute(f"""update cartera set id_clasificacion=(select r.id_clasificacion from clasificacion_riesgo r where r.clasificacion_sbs=cartera.{cl}
                            and r.situacion=cartera.{si} and r.provision_pct=cartera.{pv}) where id_clasificacion is null""")
            extra = [c for c in ("tramo_mora", "tramo") if c in cc]
            soltar(con, "cartera", [cl, si, pv] + extra)
            print(f"  clasificacion_riesgo: {con.execute('select count(*) from clasificacion_riesgo').fetchone()[0]} combinaciones")
        else: print(f"  (aviso) cartera no tiene columnas de clasificación/situación/provisión ({cc}). Se omite CLASIFICACION_RIESGO.")
    # 4) Vista con campos calculados (tramo y provisión)
    if existe(con, "cartera") and "id_clasificacion" in cols(con, "cartera"):
        con.execute("drop view if exists v_cartera_detalle")
        con.execute("""create view v_cartera_detalle as
            select c.*, t.nombre_tramo as tramo_mora, r.clasificacion_sbs, r.situacion, r.provision_pct,
                   round(c.saldo_capital * r.provision_pct, 2) as provision_monto
            from cartera c
            left join tramos_mora t on c.dias_mora between t.dias_min and t.dias_max
            left join clasificacion_riesgo r on r.id_clasificacion = c.id_clasificacion""")
        print("  vista v_cartera_detalle creada")
    con.commit()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--db"); ap.add_argument("--inspeccionar", action="store_true")
    a = ap.parse_args(); ruta = a.db or buscar_db()
    if not ruta or not os.path.exists(ruta): sys.exit("No se encontró la base .db. Usa --db ruta")
    con = sqlite3.connect(ruta)
    print("Base:", ruta)
    if a.inspeccionar: inspeccionar(con); sys.exit()
    antes = conteos(con); print("Conteos antes:", antes)
    shutil.copy(ruta, ruta + ".bak"); print("Respaldo:", ruta + ".bak")
    migrar(con)
    despues = conteos(con); print("Conteos después:", despues)
    print("OK: los conteos se mantienen." if antes == despues else "¡ATENCIÓN! Los conteos cambiaron. Restaura el respaldo .bak.")
    inspeccionar(con)
