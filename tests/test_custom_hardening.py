from flatline_dixie.checks import custom_hardening


def test_run_custom_hardening_requires_selection(monkeypatch):
    monkeypatch.setattr(custom_hardening, "HARDENING_TASKS", {})

    result = custom_hardening.run_custom_hardening([], dry_run=True)

    assert result["success"] is False
    assert result["results"] == []
    assert result["missing"] == []


def test_run_custom_hardening_reports_missing(monkeypatch):
    monkeypatch.setattr(custom_hardening, "HARDENING_TASKS", {})

    result = custom_hardening.run_custom_hardening(["fake"], dry_run=False)

    assert result["success"] is False
    assert result["results"] == []
    assert result["missing"] == ["fake"]


def test_run_custom_hardening_executes_tasks(monkeypatch):
    calls = []

    def fake_runner(dry_run):
        calls.append(dry_run)
        return {"success": True, "message": "done"}

    fake_task = custom_hardening.HardeningTask(
        key="fake",
        name="Fake",
        description="",
        runner=fake_runner,
    )

    monkeypatch.setattr(custom_hardening, "HARDENING_TASKS", {"fake": fake_task})

    result = custom_hardening.run_custom_hardening(["fake"], dry_run=True)

    assert calls == [True]
    assert result["success"] is True
    assert result["missing"] == []
    assert result["results"][0]["message"] == "done"


def test_run_custom_hardening_handles_exceptions(monkeypatch):
    def bad_runner(dry_run):
        raise RuntimeError("boom")

    bad_task = custom_hardening.HardeningTask(
        key="bad",
        name="Bad",
        description="",
        runner=bad_runner,
    )

    monkeypatch.setattr(custom_hardening, "HARDENING_TASKS", {"bad": bad_task})

    result = custom_hardening.run_custom_hardening(["bad"], dry_run=False)

    assert result["success"] is False
    assert result["missing"] == []
    entry = result["results"][0]
    assert entry["success"] is False
    assert "encountered an error" in entry["message"]
    assert entry["error"] == "boom"
