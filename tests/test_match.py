"""Tests for the pre-action gate."""

from pathlib import Path

from failure_memory import (FailureStore, FailureRecord, check_action,
                              signature_score, failure_report)


class TestSignatureScore:
    def test_explicit_signature_wins(self):
        rec = FailureRecord(action="apply hotfix", failure="x", signatures=["hotfix"])
        assert signature_score("apply hotfix to prod now", rec) == 1.0

    def test_token_overlap(self):
        rec = FailureRecord(action="deploy the auth service", failure="x")
        score = signature_score("deploy auth service", rec)
        assert score == 1.0  # identical significant tokens (stop words filtered)

    def test_unrelated(self):
        rec = FailureRecord(action="deploy the auth service", failure="x")
        assert signature_score("summarize the quarterly report", rec) == 0.0

    def test_empty_action(self):
        rec = FailureRecord(action="deploy auth", failure="x")
        assert signature_score("", rec) == 0.0


class TestCheckAction:
    def _store(self, tmp_path: Path, **rec_kwargs) -> FailureStore:
        s = FailureStore(tmp_path / "f.jsonl")
        kwargs = {"action": "apply hotfix to prod", "failure": "schema mismatch",
                  "fix": "run migrations first", **rec_kwargs}
        s.record(**kwargs)
        return s

    def test_no_match(self, tmp_path: Path):
        s = self._store(tmp_path)
        result = check_action(s, "summarize the quarterly report")
        assert result.matched is False
        assert result.should_block is False

    def test_unverified_warns_not_blocks(self, tmp_path: Path):
        s = self._store(tmp_path, verified=False)
        result = check_action(s, "apply hotfix to prod")
        assert result.matched is True
        assert result.should_block is False  # unverified — warn only
        assert "WARN" in result.message

    def test_verified_blocks(self, tmp_path: Path):
        s = self._store(tmp_path, verified=True)
        result = check_action(s, "apply hotfix to prod now")
        assert result.matched is True
        assert result.should_block is True
        assert "BLOCK" in result.message

    def test_signature_match(self, tmp_path: Path):
        s = FailureStore(tmp_path / "f.jsonl")
        s.record("anything", "x", fix="y", signatures=["migrate"], verified=True)
        result = check_action(s, "migrate the database")
        assert result.should_block is True

    def test_threshold(self, tmp_path: Path):
        s = self._store(tmp_path, verified=True)
        result = check_action(s, "summarize the quarterly report", threshold=0.1)
        # unrelated still below even relaxed threshold
        assert result.matched is False


class TestFailureReport:
    def test_report_shape(self, tmp_path: Path):
        s = FailureStore(tmp_path / "f.jsonl")
        s.record("a", "b", verified=True)
        items = failure_report(s)
        assert len(items) == 1
        assert items[0]["verified"] is True
        assert "signatures" in items[0]
