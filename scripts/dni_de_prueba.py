"""Lista DNI de la base sintética y datos útiles para las pruebas (sin imprimir el score interno)."""
import sqlite3, glob, os, sys
raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dbs = glob.glob(os.path.join(raiz, "*.db")) + glob.glob(os.path.join(raiz, "**", "*.db"), recursive=True)
if not dbs:
    sys.exit("No se encontró ningún archivo .db. Ejecuta primero: python crear_bd.py")
con = sqlite3.connect(dbs[0]); con.row_factory = sqlite3.Row
print("Base:", dbs[0])
print("Tablas:", [r[0] for r in con.execute("select name from sqlite_master where type in ('table','view')")])
for t in ("clientes", "creditos", "pagos", "cartera"):
    try: print(f"  {t}: {con.execute(f'select count(*) from {t}').fetchone()[0]} filas")
    except Exception as e: print(f"  {t}: (no existe) {e}")
print("\nClientes con nº de créditos y días de mora máximo:")
q = """select c.dni, c.nombres, c.apellido_paterno, count(cr.id_credito) as n_creditos,
              coalesce(max(ca.dias_mora),0) as max_mora
       from clientes c left join creditos cr on cr.id_cliente=c.id_cliente
       left join cartera ca on ca.id_credito=cr.id_credito
       group by c.id_cliente order by n_creditos desc, max_mora desc limit 12"""
for r in con.execute(q): print(" ", dict(r))
print("\nCliente SIN créditos (para PF-10):")
for r in con.execute("""select c.dni, c.nombres from clientes c left join creditos cr on cr.id_cliente=c.id_cliente
                        group by c.id_cliente having count(cr.id_credito)=0 limit 3"""): print(" ", dict(r))
print("\nCréditos de ejemplo (código, titular):")
for r in con.execute("select id_credito, id_cliente from creditos limit 6"): print(" ", dict(r))
