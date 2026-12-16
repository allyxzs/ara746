import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from proveniencia_build.core import (  # noqa: E402
    EVENTOS_DEMO, GENESIS, grafico_svg, hash_elo, relatorio_demo,
    resumo_texto, selar, verificar)
from proveniencia_build.server import criar_servidor  # noqa: E402


class TestCadeia(unittest.TestCase):
    def test_demo_integra(self):
        rel = relatorio_demo()
        self.assertTrue(rel["integra"])
        self.assertEqual(rel["integros"], 5)
        self.assertEqual(rel["artefato"], "loja-api-1.4.2.tar.gz")

    def test_genesis_e_encadeamento(self):
        cadeia = selar(EVENTOS_DEMO)
        self.assertEqual(cadeia[0]["anterior"], GENESIS)
        for antes, depois in zip(cadeia, cadeia[1:]):
            self.assertEqual(depois["anterior"], antes["hash"])
            self.assertEqual(hash_elo(depois), depois["hash"])

    def test_adulteracao_detectada_no_elo_certo(self):
        cadeia = selar(EVENTOS_DEMO)
        cadeia[2]["ator"] = "invasor"
        rel = verificar(cadeia)
        self.assertFalse(rel["integra"])
        self.assertFalse(rel["elos"][2]["integro"])
        self.assertTrue(rel["elos"][0]["integro"])

    def test_reordenacao_quebra(self):
        cadeia = selar(EVENTOS_DEMO)
        cadeia[1], cadeia[2] = cadeia[2], cadeia[1]
        self.assertFalse(verificar(cadeia)["integra"])

    def test_etapa_faltando(self):
        rel = verificar(selar(EVENTOS_DEMO[:3]))
        self.assertEqual(rel["etapas_faltando"], ["artefato", "publicacao"])
        self.assertFalse(rel["integra"])

    def test_elo_removido(self):
        cadeia = selar(EVENTOS_DEMO)
        del cadeia[1]
        rel = verificar(cadeia)
        self.assertFalse(rel["integra"])
        self.assertTrue(any("anterior" in p for p in rel["problemas"]))

    def test_deterministico(self):
        self.assertEqual(relatorio_demo(), relatorio_demo())
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("Proveniência", grafico_svg())
        self.assertIn("5/5 elos íntegros", resumo_texto(relatorio_demo()))


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = criar_servidor(0)
        cls.porta = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode()

    def test_health_demo_pagina(self):
        _, corpo = self._get("/api/health")
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara746", "versao": "1.0.0", "porta": 7460})
        _, corpo = self._get("/api/demo")
        self.assertTrue(json.loads(corpo)["integra"])
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("corrente", corpo)

    def test_post_verificar_e_selar(self):
        cadeia = selar(EVENTOS_DEMO)
        for caminho, payload in (("/api/verificar", {"cadeia": cadeia}),
                                 ("/api/selar", {"eventos": EVENTOS_DEMO})):
            req = urllib.request.Request(
                f"http://127.0.0.1:{self.porta}{caminho}",
                data=json.dumps(payload).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req) as r:
                self.assertTrue(json.loads(r.read())["integra"])


if __name__ == "__main__":
    unittest.main()
