# -*- coding: utf-8 -*-
"""Caso dourado (PLANO-MELHORIAS-2026-12-21): congela o que discover() acha para 7 famílias conhecidas
(estado + expressão com números arredondados a 6 casas, para não quebrar por diferença de ponto flutuante entre máquinas).
Mudou de propósito? Regere: set DOURADO_REGERAR=1 e rode este teste (suba o JSON novo)."""
import json, os, re, sys, unittest
import numpy as np
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
from fabrica.engine import discover  # noqa: E402

ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dourado", "formulas_v1.json")
VERSAO_PAYLOAD = 1
_NUM = re.compile(r"-?\d+\.\d+(?:e[-+]?\d+)?")


def _norm(expr):
    return _NUM.sub(lambda m: f"{round(float(m.group()), 6):g}", expr)


def _casos():
    x = np.linspace(.3, 4, 40); X = x[:, None]; out = {}
    fam = {"quad": x * x + 3 * x - 2, "sen": np.sin(2 * x) + 1, "inv": 7 / (x + 2), "log": 3 * np.log(x),
           "exp": 2 * np.exp(x), "raiz": np.sqrt(x) + 1}
    for nome, y in fam.items():
        h = discover(X, y, ["x"]); out[nome] = [h["estado"], _norm(h["expressao"])]
    rng = np.random.default_rng(91); X2 = rng.normal(size=(80, 2)); y2 = 3 * X2[:, 0] * X2[:, 1] + X2[:, 1] ** 2
    h = discover(X2, y2, ["x", "z"]); out["cruz"] = [h["estado"], _norm(h["expressao"])]
    return out


class TestDourado(unittest.TestCase):
    def test_saida_igual_ao_dourado(self):
        atual = _casos()
        if os.environ.get("DOURADO_REGERAR") == "1" or not os.path.exists(ARQ):
            os.makedirs(os.path.dirname(ARQ), exist_ok=True)
            with open(ARQ, "w", encoding="utf-8", newline="\n") as f:
                json.dump({"versao_payload": VERSAO_PAYLOAD, "casos": atual}, f, ensure_ascii=False, indent=1, sort_keys=True)
            self.skipTest("dourado (re)gerado")
        with open(ARQ, encoding="utf-8") as f:
            dourado = json.load(f)
        self.assertEqual(dourado["versao_payload"], VERSAO_PAYLOAD)
        mudou = sorted(k for k in set(dourado["casos"]) | set(atual) if dourado["casos"].get(k) != atual.get(k))
        self.assertFalse(mudou, f"saída mudou em: {mudou}")


if __name__ == "__main__":
    unittest.main()
