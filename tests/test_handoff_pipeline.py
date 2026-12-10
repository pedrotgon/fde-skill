"""Synthetic technical workflows; these tests never invoke or grade an LLM."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


class HandoffPipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="fde-handoff-")
        self.base = Path(self.temp.name)
        self.vault = self.base / "Vault"
        self.sources = self.base / "Originais"
        self.vault.mkdir()
        self.sources.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def run_json(self, script, *args, expected=0):
        process = subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *map(str, args)],
                                 capture_output=True, text=True, timeout=30, cwd=self.base)
        self.assertEqual(process.returncode, expected, process.stdout + process.stderr)
        return json.loads(process.stdout)

    def snapshot(self, directory):
        return {p.relative_to(directory).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in directory.rglob("*") if p.is_file() and not p.is_symlink()}

    def test_extract_card_index_search_and_audit_preserve_original(self):
        source = self.sources / "Entrega.txt"
        source.write_text("Decisão vigente: entregar protótipo.\nPrazo confirmado: 2026-10-15.\n", encoding="utf-8")
        before = self.snapshot(self.sources)
        mapping = self.run_json("inventory.py", self.sources, "--entries")
        self.assertEqual(mapping["files"], 1)
        evidence = self.run_json("read_file.py", source, "--max-units", "1")
        self.assertIsNotNone(evidence["next_cursor"])
        continuation = self.run_json("read_file.py", source, "--start-unit", "2",
                                     "--expected-version", evidence["source_version"])
        text = "".join(section["text"] for part in (evidence, continuation) for section in part["sections"])
        self.assertEqual(text, source.read_text(encoding="utf-8"))
        card = self.vault / "Entrega.md"
        card.write_text(f'---\ntitle: "Entrega"\ntype: sidecar\nsource: "{source}"\n'
                        'source_locator: "linhas 1 e 2"\nupdated: "2026-09-30"\n'
                        'analysis_status: described\ncontent_access: full\n---\n' + text, encoding="utf-8")
        (self.vault / "index.md").write_text("[Entrega](Entrega.md)\n", encoding="utf-8")
        index = self.vault / "vault-index.json"
        self.run_json("build_vault_index.py", self.vault, "--output", index)
        indexed = json.loads(index.read_text(encoding="utf-8"))
        entry = next(note for note in indexed["notes"] if note["path"] == "Entrega.md")
        self.assertEqual(entry["updated"], "2026-09-30")
        self.assertEqual(entry["source_locator"], "linhas 1 e 2")
        found = self.run_json("search_vault.py", self.vault, "protótipo")
        self.assertEqual(found["results"][0]["path"], "Entrega.md")
        audit = self.run_json("audit_vault.py", self.vault, "--sources", self.sources)
        self.assertEqual(audit["missing_sidecars"], [])
        self.assertEqual(audit["unverified_sources"], [])
        self.assertEqual(audit["matched_sources"][0]["notes"], ["Entrega.md"])
        self.assertTrue(self.run_json("validate.py", self.vault)["valid"])
        self.assertEqual(before, self.snapshot(self.sources))

    def test_fresh_process_recovers_saved_checkpoint_without_source(self):
        # The fixture models a checkpoint already authorized and persisted by an agent.
        (self.vault / "index.md").write_text("[Estado](memory.md)\n", encoding="utf-8")
        (self.vault / "memory.md").write_text(
            "# Agora\nObjetivo: preparar protótipo.\nÚltimo resultado verificado: modelo-base lido.\n"
            "Pendência: conferir tolerância.\nDúvida: tolerância desconhecida bloqueia fabricação.\n"
            "Próxima ação: localizar requisito.\nFonte: [Requisito](Requisito.md).\n", encoding="utf-8")
        (self.vault / "Requisito.md").write_text(
            '---\ntype: source\nsource: "https://example.com/requisito"\ncontent_access: partial\n---\n'
            "Protótipo aprovado para revisão. Tolerância não consta na nota.\n", encoding="utf-8")
        before = self.snapshot(self.vault)
        for _ in range(2):
            located = self.run_json("search_vault.py", self.vault, "tolerância fabricação")
            self.assertEqual(located["results"][0]["path"], "memory.md")
            state = self.run_json("read_file.py", self.vault / located["results"][0]["path"])
            self.assertTrue(any("desconhecida" in part["text"] for part in state["sections"]))
        report = self.run_json("audit_vault.py", self.vault, "--sources", self.sources)
        self.assertEqual(report["unverified_sources"][0]["reason"], "remote_or_foreign_path_not_checked")
        self.assertEqual(before, self.snapshot(self.vault))

    def test_missing_roots_are_errors_not_empty_success(self):
        absent = self.base / "ausente"
        for script, args in (("build_vault_index.py", (absent,)),
                             ("search_vault.py", (absent, "consulta"))):
            self.assertEqual(self.run_json(script, *args, expected=2)["status"], "error")
        self.assertFalse(absent.exists())

    def test_invalid_utf8_does_not_create_an_index(self):
        (self.vault / "Corrompido.md").write_bytes(b"invalid \xff bytes")
        index = self.vault / "vault-index.json"
        self.run_json("build_vault_index.py", self.vault, expected=2)
        self.assertFalse(index.exists())
        self.run_json("search_vault.py", self.vault, "invalid", expected=2)

    def test_index_never_overwrites_a_markdown_source(self):
        note = self.vault / "Fonte.md"
        note.write_text("Conhecimento original", encoding="utf-8")
        before = note.read_bytes()
        self.run_json("build_vault_index.py", self.vault, "--output", note, "--replace", expected=2)
        self.assertEqual(note.read_bytes(), before)

    def test_existing_index_requires_explicit_replace(self):
        (self.vault / "Nota.md").write_text("Conteúdo", encoding="utf-8")
        index = self.vault / "vault-index.json"
        self.run_json("build_vault_index.py", self.vault)
        before = index.read_bytes()
        self.run_json("build_vault_index.py", self.vault, expected=2)
        self.assertEqual(index.read_bytes(), before)
        (self.vault / "Outra.md").write_text("Novo conteúdo", encoding="utf-8")
        self.run_json("build_vault_index.py", self.vault, "--replace")
        self.assertEqual(len(json.loads(index.read_text())["notes"]), 2)

    def test_zero_search_limit_rejected(self):
        self.run_json("search_vault.py", self.vault, "consulta", "--limit", "0", expected=2)

    @unittest.skipIf(os.name == "nt", "Symlinks depend on Windows privileges")
    def test_index_output_symlink_never_modifies_external_file(self):
        external = self.sources / "Dados.json"
        external.write_text('{"original": true}', encoding="utf-8")
        before = external.read_bytes()
        output = self.vault / "vault-index.json"
        output.symlink_to(external)
        self.run_json("build_vault_index.py", self.vault, "--output", output, "--replace", expected=2)
        self.assertEqual(external.read_bytes(), before)

    @unittest.skipIf(os.name == "nt", "Symlinks depend on Windows privileges")
    def test_root_alias_does_not_verify_child_source_symlink(self):
        external = self.base / "Externo.txt"
        external.write_text("Conteúdo externo", encoding="utf-8")
        link = self.sources / "Atalho.txt"
        link.symlink_to(external)
        (self.vault / "Cartão.md").write_text(
            f'---\ntype: sidecar\nsource: "{link}"\n---\nFonte não verificada', encoding="utf-8")
        report = self.run_json("audit_vault.py", self.vault, "--sources", self.sources)
        self.assertEqual(report["matched_sources"], [])
        self.assertEqual(report["unverified_sources"][0]["reason"], "not_in_source_inventory")
        self.assertEqual(report["source_omissions"][0]["reason"], "symlink_not_followed")


if __name__ == "__main__":
    unittest.main()
