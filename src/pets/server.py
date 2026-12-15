"""Servidor local do ARA 531 — só 127.0.0.1:5310, só stdlib."""
from __future__ import annotations

import json
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import VERSAO, analisar, carregar, demo, racao_diaria
from .web import pagina

PORTA = 5310


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silêncio no terminal
        pass

    def _json(self, obj, status=200):
        corpo = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == "/":
            corpo = pagina().encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        elif self.path == "/api/health":
            self._json({"ok": True, "agente": "ara531", "versao": VERSAO, "porta": PORTA})
        elif self.path == "/api/demo":
            self._json(demo())
        else:
            self._json({"erro": "rota não encontrada"}, 404)

    def do_POST(self):
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            dados = json.loads(self.rfile.read(tamanho) or b"{}")
            if self.path == "/api/racao":
                self._json(racao_diaria(float(dados["peso_kg"]), dados["especie"],
                                        int(dados["meses"]), bool(dados.get("castrado"))))
            elif self.path == "/api/carteira":
                hoje = date.fromisoformat(dados.get("data", date.today().isoformat()))
                pets = carregar(json.dumps(dados["pets"] if "pets" in dados else dados))
                self._json(analisar(pets, hoje))
            else:
                self._json({"erro": "rota não encontrada"}, 404)
        except (ValueError, KeyError, TypeError) as exc:
            self._json({"erro": str(exc)}, 400)


def servir(porta: int = PORTA) -> None:
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 531 · Pets em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
