"""Tests for CLI."""

import json
import os

import pytest

from failure_memory.cli import main


class TestCLI:
    def _setup(self, tmp_path):
        os.chdir(tmp_path)

    def test_record(self, tmp_path, capsys):
        self._setup(tmp_path)
        main(["record", "apply hotfix", "--failure", "schema mismatch",
              "--fix", "run migrations", "--sig", "hotfix,prod"])
        assert "recorded" in capsys.readouterr().out
        assert (tmp_path / "failures.jsonl").exists()

    def test_check_clean(self, tmp_path, capsys):
        self._setup(tmp_path)
        main(["record", "apply hotfix to prod", "--failure", "schema mismatch",
              "--fix", "migrate first"])
        capsys.readouterr()
        with pytest.raises(SystemExit) as exc:
            main(["check", "summarize the report"])
        assert exc.value.code == 0

    def test_check_warn(self, tmp_path, capsys):
        self._setup(tmp_path)
        main(["record", "apply hotfix to prod", "--failure", "schema mismatch",
              "--fix", "migrate first", "--sig", "hotfix"])
        capsys.readouterr()
        with pytest.raises(SystemExit) as exc:
            main(["check", "apply hotfix to prod"])
        assert exc.value.code == 0  # unverified warns, exit 0
        assert "WARN" in capsys.readouterr().out

    def test_check_block_after_verify(self, tmp_path, capsys):
        self._setup(tmp_path)
        main(["record", "apply hotfix to prod", "--failure", "schema mismatch",
              "--fix", "migrate first", "--sig", "hotfix"])
        capsys.readouterr()
        import json as j
        rec = j.loads((tmp_path / "failures.jsonl").read_text(encoding="utf-8").strip().splitlines()[0])
        with pytest.raises(SystemExit) as exc:
            main(["verify", rec["failure_id"]])
        assert exc.value.code == 0
        capsys.readouterr()
        with pytest.raises(SystemExit) as exc:
            main(["check", "apply hotfix to prod", "--json"])
        assert exc.value.code == 1  # verified -> blocks
        d = json.loads(capsys.readouterr().out)
        assert d["should_block"] is True

    def test_list(self, tmp_path, capsys):
        self._setup(tmp_path)
        main(["record", "a", "--failure", "b", "--fix", "c"])
        main(["list"])
        assert "a" in capsys.readouterr().out
