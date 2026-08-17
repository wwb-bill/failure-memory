"""Tests for FailureStore."""

import json
from pathlib import Path

from failure_memory import FailureStore


class TestStore:
    def test_record(self, tmp_path: Path):
        s = FailureStore(tmp_path / "f.jsonl")
        r = s.record("apply hotfix", "schema mismatch", fix="run migrations first")
        assert r.action == "apply hotfix"
        assert r.verified is False
        assert s.count() == 1

    def test_persistence(self, tmp_path: Path):
        p = tmp_path / "f.jsonl"
        FailureStore(p).record("a", "b", fix="c")
        assert FailureStore(p).count() == 1

    def test_roundtrip_fields(self, tmp_path: Path):
        s = FailureStore(tmp_path / "f.jsonl")
        r = s.record("apply hotfix", "schema mismatch", fix="migrate first",
                     signatures=["hotfix", "prod"], verified=True)
        loaded = s.all()[0]
        assert loaded.fix == "migrate first"
        assert loaded.signatures == ["hotfix", "prod"]
        assert loaded.verified is True

    def test_get_by_id(self, tmp_path: Path):
        s = FailureStore(tmp_path / "f.jsonl")
        r = s.record("a", "b")
        assert s.get(r.failure_id).failure_id == r.failure_id
        assert s.get("nope") is None

    def test_verify(self, tmp_path: Path):
        s = FailureStore(tmp_path / "f.jsonl")
        r = s.record("a", "b", fix="c")
        assert s.verify(r.failure_id) is True
        assert s.get(r.failure_id).verified is True
        assert s.verify("missing") is False

    def test_skips_corrupt(self, tmp_path: Path):
        p = tmp_path / "f.jsonl"
        p.write_text(json.dumps(FailureStore(p).record("a", "b").to_dict()) + "\nbad\n",
                     encoding="utf-8")
        assert FailureStore(p).count() == 1

    def test_missing_file(self, tmp_path: Path):
        assert FailureStore(tmp_path / "none.jsonl").all() == []
