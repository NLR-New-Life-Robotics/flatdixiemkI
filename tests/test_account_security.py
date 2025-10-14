import subprocess
import types

from flatline_dixie.checks import account_security


def _pwd_entry(name: str, uid: int, home: str, shell: str):
    return types.SimpleNamespace(
        pw_name=name,
        pw_uid=uid,
        pw_dir=home,
        pw_shell=shell,
    )


def _grp_entry(name: str, gid: int, members):
    return types.SimpleNamespace(
        gr_name=name,
        gr_gid=gid,
        gr_mem=list(members),
    )


def test_review_accounts_identifies_suspects(monkeypatch):
    users = [
        _pwd_entry("jane", 1001, "/home/jane", "/bin/bash"),
        _pwd_entry("rogue", 1002, "/home/rogue", "/bin/bash"),
        _pwd_entry("service", 999, "/nonexistent", "/usr/sbin/nologin"),
        _pwd_entry("shelless", 1003, "/home/shelless", "/bin/false"),
    ]
    groups = [
        _grp_entry("trusted", 1001, []),
        _grp_entry("emptygrp", 1002, []),
        _grp_entry("withmembers", 1003, ["alice"]),
    ]
    suspicious_links = [
        {"path": "/tmp/weird", "target": "/etc/passwd", "reasons": ["points into /etc"]},
    ]

    monkeypatch.setattr(account_security.pwd, "getpwall", lambda: users)
    monkeypatch.setattr(account_security.grp, "getgrall", lambda: groups)
    monkeypatch.setattr(account_security, "scan_suspicious_symlinks", lambda base_paths=None: suspicious_links)

    result = account_security.review_accounts(
        allowed_users=["jane"],
        allowed_groups=["trusted"],
        base_paths=["/tmp"],
    )

    assert [entry["name"] for entry in result["suspect_users"]] == ["rogue"]
    assert [entry["name"] for entry in result["suspect_groups"]] == ["emptygrp"]
    assert result["suspicious_symlinks"] == suspicious_links


def test_remove_user_invokes_command(monkeypatch):
    calls = []

    def fake_maybe_sudo():
        return ["sudo"]

    def fake_run(cmd, dry_run=False):
        calls.append((tuple(cmd), dry_run))
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(account_security, "_maybe_sudo", fake_maybe_sudo)
    monkeypatch.setattr(account_security, "_run", fake_run)

    result = account_security.remove_user("rogue", dry_run=True, remove_home=False)

    assert result["success"] is True
    assert result["command"].startswith("sudo userdel")
    assert calls == [(("sudo", "userdel", "rogue"), True)]


def test_cleanup_accounts_auto_remove_and_break(monkeypatch):
    review_data = {
        "suspect_users": [{"name": "rogue", "uid": 1002}],
        "suspect_groups": [{"name": "emptygrp", "gid": 1002, "members": []}],
        "suspicious_symlinks": [{"path": "/tmp/weird", "target": "/etc/passwd", "reasons": ["points into /etc"]}],
    }

    monkeypatch.setattr(account_security, "review_accounts", lambda **kwargs: review_data)

    user_calls = []
    group_calls = []
    symlink_calls = []

    def fake_remove_user(username, *, dry_run=False, remove_home=True):
        user_calls.append((username, dry_run, remove_home))
        return {"success": True, "stderr": "", "command": f"userdel {username}"}

    def fake_remove_group(groupname, *, dry_run=False):
        group_calls.append((groupname, dry_run))
        return {"success": True, "stderr": "", "command": f"groupdel {groupname}"}

    def fake_neutralize_symlink(path, *, dry_run=False, archive_dir=None, use_antivirus=True):
        symlink_calls.append((path, dry_run, archive_dir, use_antivirus))
        return {"success": True, "message": "ok"}

    monkeypatch.setattr(account_security, "remove_user", fake_remove_user)
    monkeypatch.setattr(account_security, "remove_group", fake_remove_group)
    monkeypatch.setattr(account_security, "neutralize_symlink", fake_neutralize_symlink)

    result = account_security.cleanup_accounts(
        auto_remove=True,
        break_symlinks=True,
        dry_run=False,
        use_antivirus=False,
        archive_dir="/tmp/archive",
    )

    assert result["success"] is True
    assert not result["errors"]
    assert len(result["actions"]) == 3
    assert user_calls == [("rogue", False, True)]
    assert group_calls == [("emptygrp", False)]
    assert symlink_calls == [("/tmp/weird", False, "/tmp/archive", False)]


def test_neutralize_symlink_dry_run(monkeypatch, tmp_path):
    target = tmp_path / "target.txt"
    target.write_text("data", encoding="utf-8")
    link = tmp_path / "link"
    link.symlink_to(target)

    commands = []

    def fake_maybe_sudo():
        return []

    def fake_run(cmd, dry_run=False):
        commands.append((tuple(cmd), dry_run))
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(account_security, "_maybe_sudo", fake_maybe_sudo)
    monkeypatch.setattr(account_security, "_run", fake_run)

    result = account_security.neutralize_symlink(
        str(link),
        dry_run=True,
        archive_dir=str(tmp_path),
        use_antivirus=False,
    )

    assert result["success"] is True
    assert "would be" in result["message"]
    assert commands == [(("rm", "-f", str(link)), True)]
    assert result["archive_result"]["success"] is True
    assert result["antivirus_result"]["success"] is True


def test_neutralize_symlink_rejects_non_symlink(tmp_path):
    file_path = tmp_path / "regular.txt"
    file_path.write_text("data", encoding="utf-8")

    result = account_security.neutralize_symlink(str(file_path), dry_run=False)

    assert result["success"] is False
    assert "Not a symlink" in result["message"]