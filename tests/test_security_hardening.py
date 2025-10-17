from flatline_dixie.checks import security_hardening
from flatline_dixie.checks import fail2ban_hardening


def test_configure_fail2ban_respects_override(monkeypatch):
    calls = []

    def fake_apply_fail2ban(*, dry_run):
        calls.append(dry_run)
        return {"success": True, "message": "ok"}

    monkeypatch.setattr(fail2ban_hardening, "apply_fail2ban_hardening", fake_apply_fail2ban)

    hardener = security_hardening.SecurityHardening(dry_run=True)
    result = hardener.configure_fail2ban(dry_run_override=False)

    assert result["success"] is True
    assert calls == [False]


def test_configure_fail2ban_convenience_function(monkeypatch):
    calls = []

    def fake_configure(self, *, dry_run_override=None):
        calls.append((self.dry_run, dry_run_override))
        return {"success": True}

    monkeypatch.setattr(security_hardening.SecurityHardening, "configure_fail2ban", fake_configure)

    result = security_hardening.configure_fail2ban(dry_run=True)

    assert result["success"] is True
    assert calls == [(True, True)]


def test_run_full_hardening_executes_all_steps(monkeypatch):
    method_names = [
        "harden_ssh",
        "disable_rdp_vnc",
        "secure_smb",
        "disable_camera_devices",
        "disable_spying_services",
        "disable_unnecessary_servers",
        "disable_inetd_services",
        "block_remote_app_traffic",
        "block_loopback_interfaces",
        "cleanup_accounts",
        "remove_passwordless_sudo",
        "install_security_tools",
    "install_firewall_packages",
        "configure_fail2ban",
        "harden_firewall",
        "scan_rootkits",
        "remediate_rootkit_findings",
        "verify_boot_partitions",
    ]

    calls = []

    def make_stub(name):
        def stub(self, *args, **kwargs):
            calls.append(name)
            return {"success": True, "message": name}

        return stub

    for name in method_names:
        monkeypatch.setattr(security_hardening.SecurityHardening, name, make_stub(name))

    monkeypatch.setattr(security_hardening.SecurityHardening, "generate_report", lambda self: "report")

    hardener = security_hardening.SecurityHardening(dry_run=True)
    result = hardener.run_full_hardening()

    assert result["success"] is True
    assert result["message"].startswith("Hardening completed")
    assert calls == method_names