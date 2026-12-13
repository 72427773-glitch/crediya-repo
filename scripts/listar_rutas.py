"""Muestra las rutas reales de app.py para completar tests/config.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app          # requiere que app.py exponga la variable `app`
print(f"{'RUTA':40} {'MÉTODOS':20} FUNCIÓN")
for r in app.url_map.iter_rules():
    print(f"{r.rule:40} {','.join(sorted(r.methods - {'HEAD','OPTIONS'})):20} {r.endpoint}")
