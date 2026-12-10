from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SkillContractTests(unittest.TestCase):
    def read(self, relative: str) -> str:
        return (ROOT / relative).read_text(encoding="utf-8")

    def test_snapshot_declares_trigger_and_seven_parts(self):
        text = self.read("references/strategic-snapshot.md")
        self.assertIn("por onde paramos?", text)
        for part in ("Estado atual", "Decisões tomadas", "Prioridades", "Pendências", "Lacunas", "Riscos", "Próxima decisão"):
            self.assertIn(part, text)

    def test_onboarding_does_not_force_generic_interview(self):
        round_one = self.read("rounds/01-perfil.md")
        start = self.read("references/start.md")
        install = self.read("references/install.md")
        self.assertNotIn("calibração de", round_one)
        self.assertNotIn("Ofereça preferências opcionais", round_one)
        self.assertIn("Não inicie questionário genérico", start)
        self.assertNotIn("perguntas do perfil por modal", install)

    def test_priority_requires_four_evidence_dimensions(self):
        snapshot = self.read("references/strategic-snapshot.md")
        priority = self.read("references/prioridade-impacto-nao-fazer.md")
        for term in ("objetivo", "impacto", "prazo", "consequência"):
            self.assertIn(term, snapshot)
            self.assertIn(term, priority)
        self.assertIn("prazo ausente como desconhecido", snapshot)

    def test_voice_turn_taking_is_highest_priority_and_explicit(self):
        skill = self.read("SKILL.md")
        qa = self.read("references/qa-protocol.md")
        self.assertIn("Prioridade máxima na voz", skill)
        self.assertIn("dois segundos de silêncio", skill)
        self.assertIn("não interrompa", skill)
        self.assertIn("transcrições parciais", skill)
        self.assertIn("SKILL.md", qa)

    def test_behavioral_acceptance_cases_are_complete(self):
        cases = json.loads(self.read("tests/strategic_snapshot_cases.json"))
        self.assertGreaterEqual(len(cases), 5)
        ids = [case["id"] for case in cases]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({"vault-portatil-sem-original", "conversa-com-correcao-intermediaria", "fonte-chat-nao-limita-escopo"}.issubset(ids))
        for case in cases:
            self.assertTrue(case["pedido"])
            self.assertTrue(case["contexto"])
            self.assertTrue(case["deve"])
            self.assertTrue(case["nao_deve"])


if __name__ == "__main__":
    unittest.main()
