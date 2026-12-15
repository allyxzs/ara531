import json
import os
import sys
import threading
import unittest
import urllib.request
from datetime import date
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from pets.cli import main
from pets.core import (DATA_DEMO, EXEMPLO_JSON, analisar, carregar, demo,
                       grafico_svg, idade_texto, racao_diaria, somar_meses)
from pets.server import Manipulador


class TestDatas(unittest.TestCase):
    def test_somar_meses_ano(self):
        self.assertEqual(somar_meses(date(2026, 1, 20), 12), date(2027, 1, 20))

    def test_somar_meses_fim_de_mes(self):
        self.assertEqual(somar_meses(date(2026, 1, 31), 1), date(2026, 2, 28))

    def test_idade(self):
        self.assertEqual(idade_texto(date(2024, 3, 10), DATA_DEMO), "2 anos e 9 meses")
        self.assertEqual(idade_texto(date(2025, 6, 1), DATA_DEMO), "1 ano e 6 meses")


class TestCarteira(unittest.TestCase):
    def setUp(self):
        self.r = demo()

    def test_demo_deterministica(self):
        self.assertEqual(demo(), self.r)
        self.assertEqual(self.r["data"], "2026-12-15")
        self.assertEqual(self.r["total_pets"], 2)
        self.assertEqual(self.r["peso_total_kg"], 16.2)

    def test_completude_e_faltando(self):
        bento, luna = self.r["pets"]
        self.assertEqual(bento["completude_pct"], 75)
        self.assertEqual(luna["completude_pct"], 33)
        self.assertEqual(luna["faltando"], ["FeLV"])
        self.assertEqual(bento["vencidas"], ["Giárdia"])

    def test_alertas_ordenados(self):
        dias = [a["dias"] for a in self.r["alertas"]]
        self.assertEqual(dias, sorted(dias))
        self.assertEqual(self.r["alertas"][0]["item"], "Antirrábica")
        self.assertEqual(self.r["alertas"][0]["dias"], -91)
        self.assertEqual(len(self.r["alertas"]), 7)

    def test_exemplo_arquivo_igual_embutido(self):
        caminho = os.path.join(os.path.dirname(__file__), "..", "exemplo", "pets.json")
        with open(caminho, encoding="utf-8") as f:
            self.assertEqual(analisar(carregar(f.read()), DATA_DEMO), self.r)

    def test_especie_invalida(self):
        with self.assertRaises(ValueError):
            carregar('[{"nome":"X","especie":"peixe","nascimento":"2025-01-01","peso_kg":1}]')


class TestRacao(unittest.TestCase):
    def test_adulto_castrado(self):
        r = racao_diaria(12.4, "cachorro", 33, True)
        self.assertEqual(r["gramas_dia"], 246)
        self.assertEqual(r["por_refeicao_g"], 123)
        self.assertEqual(r["agua_ml_dia"], 682)

    def test_filhote_tres_refeicoes(self):
        r = racao_diaria(2.0, "cachorro", 4, False)
        self.assertEqual((r["gramas_dia"], r["refeicoes"], r["fase"]), (80, 3, "filhote"))

    def test_gato_adulto(self):
        self.assertEqual(racao_diaria(3.8, "gato", 18, True)["gramas_dia"], 68)

    def test_peso_invalido(self):
        with self.assertRaises(ValueError):
            racao_diaria(0, "gato", 18, False)


class TestGraficoECli(unittest.TestCase):
    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("Luna · Antirrábica", grafico_svg())
        self.assertIn("-91 d", grafico_svg())

    def test_cli_demo_e_versao(self):
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["--version"]), 0)
        self.assertEqual(main(["inexistente"]), 2)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as resp:
            return resp.status, resp.read().decode()

    def test_health_e_demo(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(corpo)["ok"])
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["pets"][0]["nome"], "Bento")

    def test_pagina_carteirinha(self):
        _, corpo = self._get("/")
        self.assertIn("Carteirinha de Vacinação", corpo)
        self.assertIn("não substitui o", corpo)

    def test_post_racao(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/racao",
            data=json.dumps({"peso_kg": 12.4, "especie": "cachorro",
                             "meses": 33, "castrado": True}).encode(),
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(json.loads(resp.read())["gramas_dia"], 246)


if __name__ == "__main__":
    unittest.main()
