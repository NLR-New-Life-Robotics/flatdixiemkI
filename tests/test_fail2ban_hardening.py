import subprocess

from flatline_dixie.checks import fail2ban_hardening


def test_install_fail2ban_when_already_installed(monkeypatch):
    monkeypatch.setattr(fail2ban_hardening, "_fail2ban_installed", lambda: True)

    result = fail2ban_hardening.install_fail2ban(dry_run=False)

    assert result["success"] is True
    assert result["message"] == "fail2ban already installed"
    assert result["command"] == ""


def test_install_fail2ban_runs_commands(monkeypatch):
    calls = []

    monkeypatch.setattr(fail2ban_hardening, "_fail2ban_installed", lambda: False)
    monkeypatch.setattr(fail2ban_hardening, "_maybe_sudo", lambda: ["sudo"])

    def fake_run(cmd, dry_run=False):
        calls.append((tuple(cmd), dry_run))
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(fail2ban_hardening, "_run", fake_run)

    result = fail2ban_hardening.install_fail2ban(dry_run=False)

    assert result["success"] is True
    install_commands = [call[0] for call in calls]
    assert ("sudo", "apt-get", "install", "-y", "fail2ban") in install_commands
    assert result["command"] == "sudo apt-get install -y fail2ban"


def test_enable_fail2ban_service_systemctl(monkeypatch):
    monkeypatch.setattr(fail2ban_hardening, "_systemctl_available", lambda: True)
    monkeypatch.setattr(fail2ban_hardening, "_maybe_sudo", lambda: ["sudo"])

    commands = []

    def fake_run(cmd, dry_run=False):
        commands.append((tuple(cmd), dry_run))
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(fail2ban_hardening, "_run", fake_run)

    result = fail2ban_hardening.enable_fail2ban_service(dry_run=False)

    assert result["success"] is True
    expected = [
        ("sudo", "systemctl", "enable", "fail2ban"),
        ("sudo", "systemctl", "start", "fail2ban"),
    ]
    assert [call[0] for call in commands] == expected
    assert result["commands"] == ["sudo systemctl enable fail2ban", "sudo systemctl start fail2ban"]


def test_enable_fail2ban_service_collects_errors(monkeypatch):
    monkeypatch.setattr(fail2ban_hardening, "_systemctl_available", lambda: True)
    monkeypatch.setattr(fail2ban_hardening, "_maybe_sudo", lambda: [])

    def fake_run(cmd, dry_run=False):
        return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="boom")

    monkeypatch.setattr(fail2ban_hardening, "_run", fake_run)

    result = fail2ban_hardening.enable_fail2ban_service(dry_run=False)

    assert result["success"] is False
    assert result["errors"] == ["boom", "boom"]
    assert "Failed" in result["message"]


def test_apply_fail2ban_hardening_combines_sections(monkeypatch):
    monkeypatch.setattr(
        fail2ban_hardening,
        "install_fail2ban",
        lambda dry_run=False: {"success": True, "message": "install", "command": "install"},
    )
    monkeypatch.setattr(
        fail2ban_hardening,
        "enable_fail2ban_service",
        lambda dry_run=False: {"success": True, "message": "service", "commands": []},
    )
    monkeypatch.setattr(
        fail2ban_hardening,
        "reload_fail2ban",
        lambda dry_run=False: {"success": True, "message": "reload", "command": "reload"},
    )
    monkeypatch.setattr(
        fail2ban_hardening,
        "_discover_jail_files",
        lambda: [
            {"path": "/etc/fail2ban/jail.d/default.conf", "enabled": True, "size": 10},
        ],
    )
    monkeypatch.setattr(
        fail2ban_hardening,
        "_list_active_jails",
        lambda dry_run=False: ["sshd"],
    )

    result = fail2ban_hardening.apply_fail2ban_hardening(dry_run=False)

    assert result["success"] is True
    assert result["jail_files"][0]["path"].endswith("default.conf")
    assert result["active_jails"] == ["sshd"]


def test_preview_fail2ban_hardening_includes_commands(monkeypatch):
    seen = {}

    def fake_apply(*, dry_run):
        seen["dry_run"] = dry_run
        return {
            "message": "preview",
            "installation": {"command": "sudo apt-get install -y fail2ban"},
            "service": {"commands": ["sudo systemctl enable fail2ban"]},
            "reload": {"command": "sudo fail2ban-client reload"},
            "jail_files": [{"path": "/etc/fail2ban/jail.d/sshd.conf", "enabled": True}],
        }

    monkeypatch.setattr(fail2ban_hardening, "apply_fail2ban_hardening", fake_apply)

    text = fail2ban_hardening.preview_fail2ban_hardening()

    assert seen["dry_run"] is True
    assert "sudo apt-get install -y fail2ban" in text
    assert "Detected jail configuration files:" in text
    assert "sshd.conf" in text