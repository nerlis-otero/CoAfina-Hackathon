"""
Servidor local para los 3 Sitios Socios Culturales Simulados.
Ejecución:
    python publishers/serve.py [puerto]
Por defecto corre en http://127.0.0.1:5000
"""

import http.server
import os
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

BASE_DIR = Path(__file__).resolve().parent.parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5000

class MultiPartnerHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Habilitar CORS para pruebas e interoperabilidad abierta
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def translate_path(self, path):
        # Mapeo limpio de URLs a directorios
        clean_path = path.split('?')[0].split('#')[0]

        if clean_path in ('', '/'):
            return str(BASE_DIR / 'publishers' / 'index.html')
        elif clean_path.startswith('/teatro'):
            subpath = clean_path[len('/teatro'):].lstrip('/') or 'index.html'
            return str(BASE_DIR / 'publishers' / 'teatro_puebla' / subpath)
        elif clean_path.startswith('/festival'):
            subpath = clean_path[len('/festival'):].lstrip('/') or 'index.html'
            return str(BASE_DIR / 'publishers' / 'festival_puebla' / subpath)
        elif clean_path.startswith('/museo'):
            subpath = clean_path[len('/museo'):].lstrip('/') or 'index.html'
            return str(BASE_DIR / 'publishers' / 'museo_buap' / subpath)
        elif clean_path.startswith('/widget'):
            subpath = clean_path[len('/widget'):].lstrip('/') or 'radar-widget.js'
            return str(BASE_DIR / 'widget' / subpath)
        else:
            return super().translate_path(path)

if __name__ == '__main__':
    host = os.environ.get('PUBLISHERS_HOST', '127.0.0.1')
    server_address = (host, PORT)
    httpd = http.server.ThreadingHTTPServer(server_address, MultiPartnerHandler)
    print(f"===========================================================")
    print(f"🎭 Red de Sitios Socios Simulados ACTIVA:")
    print(f"   - Portal general:    http://127.0.0.1:{PORT}/")
    print(f"   - Socio 1 (Teatro):  http://127.0.0.1:{PORT}/teatro/   (Microdatos)")
    print(f"   - Socio 2 (Festival):http://127.0.0.1:{PORT}/festival/ (JSON-LD / CSV)")
    print(f"   - Socio 3 (Museo):   http://127.0.0.1:{PORT}/museo/    (Widget)")
    print(f"===========================================================")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
