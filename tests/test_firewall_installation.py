import subprocess

from flatline_dixie.checks import firewall_installation


def test_install_package_runs_expected_commands(monkeypatch):
    calls = []

    def fake_run(cmd, dry_run=False):
        calls.append((tuple(cmd), dry_run))
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(firewall_installation, "_run", fake_run)
    monkeypatch.setattr(firewall_installation, "_package_installed", lambda pkg: False)
    monkeypatch.setattr(firewall_installation, "_maybe_sudo", lambda: ["sudo"])

    result = firewall_installation.install_package("ufw", dry_run=True)

    assert result["success"] is True
    assert result["commands"] == ["sudo apt-get update -qq", "sudo apt-get install -y ufw"]
    assert calls == [(("sudo", "apt-get", "update", "-qq"), True), (("sudo", "apt-get", "install", "-y", "ufw"), True)]


def test_restore_current_configuration_applies_existing_rules(monkeypatch, tmp_path):
    ufw_dir = tmp_path / "ufw"
    ufw_dir.mkdir()
    rules_v4 = tmp_path / "rules.v4"
    rules_v4.write_text("", encoding="utf-8")
    rules_v6 = tmp_path / "rules.v6"
    rules_v6.write_text("", encoding="utf-8")

    monkeypatch.setattr(firewall_installation, "UFW_CONFIG_DIR", ufw_dir)
    monkeypatch.setattr(firewall_installation, "IPTABLES_RULES_V4", rules_v4)
    monkeypatch.setattr(firewall_installation, "IPTABLES_RULES_V6", rules_v6)
    monkeypatch.setattr(firewall_installation, "_maybe_sudo", lambda: [])

    run_calls = []

    def fake_run(cmd, dry_run=False):
        run_calls.append((tuple(cmd), dry_run))
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(firewall_installation, "_run", fake_run)

    result = firewall_installation.restore_current_configuration(dry_run=False)

    assert result["success"] is True
    assert "systemctl enable --now ufw" in result["commands"][0]
    assert "iptables-restore" in " ".join(result["commands"])
    assert run_calls[0][0] == ("systemctl", "enable", "--now", "ufw")


def test_install_firewall_packages_sequences(monkeypatch):
    install_calls = []

    def fake_install(package, *, dry_run=False, update=True):
        install_calls.append((package, dry_run, update))
        return {"success": True, "message": package, "commands": [], "dry_run": dry_run, "stderr": "", "errors": []}

    monkeypatch.setattr(firewall_installation, "install_package", fake_install)
    monkeypatch.setattr(
        firewall_installation,
        "restore_current_configuration",
        lambda *, dry_run: {"success": True, "message": "ok", "commands": [], "warnings": [], "errors": [], "dry_run": dry_run},
    )

    result = firewall_installation.install_firewall_packages(dry_run=True)

    assert result["success"] is True
    assert install_calls == [
        (firewall_installation.UFW_PACKAGE, True, True),
        (firewall_installation.IPTABLES_PACKAGES[0], True, True),
        (firewall_installation.IPTABLES_PACKAGES[1], True, False),
    ]
    assert result["steps"][-1]["name"] == "restore_configuration"
