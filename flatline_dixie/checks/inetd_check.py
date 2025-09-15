# flatline_dixie/checks/inetd_check.py
import os

def is_inetd_installed():
    return any(os.path.exists(path) for path in ["/usr/sbin/inetd", "/usr/sbin/xinetd"])

def check_inetd_status():
    results = {}
    for service in ["inetd", "xinetd"]:
        service_path = f"/usr/sbin/{service}"
        if os.path.exists(service_path):
            # Check if running
            running = os.system(f"pgrep {service} > /dev/null") == 0
            # Check if enabled at boot (systemd)
            enabled = os.system(f"systemctl is-enabled {service} > /dev/null 2>&1") == 0
            results[service] = {"installed": True, "running": running, "enabled": enabled}
        else:
            results[service] = {"installed": False, "running": False, "enabled": False}
    return results

def secure_inetd_configs():
    # Example: check for world-writable config files
    findings = []
    for conf in ["/etc/inetd.conf", "/etc/xinetd.conf"]:
        if os.path.exists(conf):
            perms = oct(os.stat(conf).st_mode)[-3:]
            if perms != "600":
                findings.append(f"{conf} permissions are {perms}, should be 600.")
    return findings
