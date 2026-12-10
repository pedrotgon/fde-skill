from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


class MemoryArchitectureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="fde-memory-")
        self.vault = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, relative: str, text: str) -> Path:
        path = self.vault / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_json(self, script: str, *args: str):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / script), *args],
            text=True,
            capture_output=True,
            check=True,
        )
        return json.loads(result.stdout)

    def test_index_uses_paths_for_unique_ids_and_preserves_sources(self):
        content = """---
title: "Ideia"
type: "concept"
source: "https://example.com"
source_locator: "página 3"
aliases:
  - "Nome antigo"
---
Liga a [[Outra nota]].
"""
        self.write("Projeto A/Ideia.md", content)
        self.write("Projeto B/Ideia.md", content)
        output = self.vault / "index.json"
        summary = self.run_json("build_vault_index.py", str(self.vault), "--output", str(output))
        data = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(summary["notes"], 2)
        self.assertEqual(len({note["id"] for note in data["notes"]}), 2)
        self.assertTrue(all(note["source_locator"] == "página 3" for note in data["notes"]))
        self.assertEqual(data["edge_count"], 2)

    def test_audit_flags_human_underscore_without_changing_files(self):
        path = self.write("Minha_Nota.md", "# Conteúdo\n")
        before = path.read_text(encoding="utf-8")
        report = self.run_json("audit_vault.py", str(self.vault))
        self.assertEqual(report["human_names_with_underscore"], ["Minha_Nota.md"])
        self.assertEqual(path.read_text(encoding="utf-8"), before)

    def test_index_preserves_conversation_provenance_and_multiple_relations(self):
        self.write("3 Resources/Conversas/Revisão FDE.md", """---
title: "Revisão FDE"
type: "sidecar"
source: "https://example.com/chat/123"
source_kind: "conversation"
source_id: "chat-123"
provider: "OpenAI"
app: "ChatGPT Web"
analysis_status: "described"
content_access: "partial"
projects:
  - "FDE"
  - "Vault portátil"
areas:
  - "Engenharia de IA"
---
Correções e riscos com fonte.
""")
        output = self.vault / "index.json"
        self.run_json("build_vault_index.py", str(self.vault), "--output", str(output))
        note = json.loads(output.read_text(encoding="utf-8"))["notes"][0]
        self.assertEqual(note["source_id"], "chat-123")
        self.assertEqual(note["projects"], ["FDE", "Vault portátil"])
        self.assertEqual(note["areas"], ["Engenharia de IA"])
        self.assertEqual(note["analysis_status"], "described")
        self.assertEqual(note["content_access"], "partial")

    def test_search_prefers_title_and_requires_query_terms(self):
        self.write("Memória/Preferências.md", "Pedro prefere respostas breves e críticas.")
        self.write("Notas/Outra.md", "Uma nota sobre respostas sem preferência definida.")
        result = self.run_json("search_vault.py", str(self.vault), "preferência respostas")
        self.assertEqual(result["results"][0]["path"], "Memória/Preferências.md")

    def test_index_preserves_markdown_routes_and_ignores_code_examples(self):
        self.write("index.md", '[Mapa](Projetos/Meu%20Projeto.md)\n[Outro](<Notas/Outro Tema.md>)\n[[Decisões]]\n```md\n[falso](nao-existe.md)\n```\n')
        output = self.vault / "index.json"
        self.run_json("build_vault_index.py", str(self.vault), "--output", str(output))
        note = json.loads(output.read_text(encoding="utf-8"))["notes"][0]
        self.assertEqual(set(note["links"]), {"Projetos/Meu%20Projeto.md", "Notas/Outro Tema.md", "Decisões"})

    def test_separate_sources_are_matched_by_identity_not_card_name(self):
        with tempfile.TemporaryDirectory(prefix="fde-originals-") as directory:
            sources = Path(directory).resolve()
            original = sources / "contrato.txt"
            original.write_text("Fonte intacta", encoding="utf-8")
            (sources / "sem nota.md").write_text("Também é original", encoding="utf-8")
            card = self.write("2 Areas/Acordo.md", f'---\ntype: "sidecar"\nsource: "{original}"\n---\nResumo fiel.\n')
            before = {path: path.read_bytes() for path in (original, card)}
            report = self.run_json("audit_vault.py", str(self.vault), "--sources", str(sources))
            self.assertEqual(report["original_files"], 2)
            self.assertEqual(report["missing_sidecars"], ["sem nota.md"])
            self.assertEqual(report["matched_sources"], [{"source": "contrato.txt", "notes": ["2 Areas/Acordo.md"]}])
            self.assertEqual(before, {path: path.read_bytes() for path in before})

    def test_audit_reports_unknown_remote_sources_and_source_changes(self):
        with tempfile.TemporaryDirectory(prefix="fde-originals-") as directory:
            sources = Path(directory).resolve()
            original = sources / "alterado.txt"
            original.write_text("nova versão", encoding="utf-8")
            card = self.write("Nota.md", f'---\ntype: source\nsource: "{original}"\n---\nResumo anterior.\n')
            os.utime(original, ns=(original.stat().st_atime_ns, card.stat().st_mtime_ns + 1000000))
            self.write("Nuvem.md", '---\ntype: source\nsource: "https://example.com/pagina"\n---\n')
            report = self.run_json("audit_vault.py", str(self.vault), "--sources", str(sources))
            self.assertEqual(report["stale_sidecars"], ["alterado.txt"])
            self.assertEqual(report["unverified_sources"][0]["reason"], "remote_or_foreign_path_not_checked")

    @unittest.skipIf(os.name == "nt", "Criação de symlinks depende de permissão no Windows")
    def test_links_do_not_import_external_markdown_into_the_vault(self):
        with tempfile.TemporaryDirectory(prefix="fde-external-") as directory:
            external = Path(directory) / "externo.md"
            external.write_text("sentinelaexterna", encoding="utf-8")
            (self.vault / "Atalho.md").symlink_to(external)
            (self.vault / "Ausente.md").symlink_to(Path(directory) / "ausente.md")
            self.write("Resumo.md", "Contexto portátil local")
            report = self.run_json("audit_vault.py", str(self.vault))
            self.assertEqual(report["markdown_notes"], 1)
            self.assertEqual(len(report["vault_omissions"]), 2)
            found = self.run_json("search_vault.py", str(self.vault), "sentinelaexterna")
            self.assertEqual(found["results"], [])
            output = self.vault / "index.json"
            summary = self.run_json("build_vault_index.py", str(self.vault), "--output", str(output))
            self.assertEqual(summary["notes"], 1)

    def test_audit_rejects_missing_root_instead_of_reporting_empty_success(self):
        result = subprocess.run([sys.executable, str(SCRIPTS / "audit_vault.py"), str(self.vault / "ausente")], text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "error")


if __name__ == "__main__":
    unittest.main()
