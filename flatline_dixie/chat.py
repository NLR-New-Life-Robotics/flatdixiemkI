# flatline_dixie/chat.py

import os

def handle_input(user_input):
    if user_input.lower() == "help":
        return """Available commands:
Basic checks: check_inetd, check_hybrid_crypto, check_init, check_ssh
Security hardening: check_ssh_hardening, check_smb_hardening, check_system_hardening
Anti-spying: check_anti_spying, disable_spying_services, anti_spying_summary
Hardening actions: harden_ssh, harden_smb, harden_system, harden_all
Security scans: scan_rootkits, verify_boot, install_security_tools
Other: help, exit"""
    if user_input.lower() == "check_init":
        from flatline_dixie.checks import init_check
        ok, msg = init_check.verify_init_integrity()
        return msg
    if user_input.lower() == "check_inetd":
        from flatline_dixie.checks import inetd_check
        status = inetd_check.check_inetd_status()
        findings = inetd_check.secure_inetd_configs()
        response = []
        for svc, info in status.items():
            response.append(f"{svc}: installed={info['installed']}, running={info['running']}, enabled={info['enabled']}")
        if findings:
            response.append("Config findings:")
            response.extend(findings)
        else:
            response.append("No config permission issues found.")
        return "\n".join(response)
    if user_input.lower() == "check_hybrid_crypto":
        if is_hybrid_crypto_ready():
            return "Hybrid cryptography readiness detected: Post-Quantum Cryptography, Quantum Key Distribution, Zero Trust Architecture, Cryptoagility."
        else:
            return "Hybrid cryptography not fully configured. Please ensure all four requirements are met."
    if user_input.lower() == "check_ssh":
        from flatline_dixie.checks import ssh_check
        ok, msg = ssh_check.verify_ssh_hardening()
        return msg
    
    # Security hardening checks
    if user_input.lower() == "check_ssh_hardening":
        from flatline_dixie.checks import ssh_hardening_check
        ok, msg = ssh_hardening_check.verify_ssh_hardening()
        return msg
    if user_input.lower() == "check_smb_hardening":
        from flatline_dixie.checks import smb_hardening_check
        ok, msg = smb_hardening_check.verify_smb_security()
        return msg
    if user_input.lower() == "check_system_hardening":
        from flatline_dixie.checks import system_hardening_check
        ok, msg = system_hardening_check.verify_system_hardening()
        return msg
    if user_input.lower() == "check_anti_spying":
        from flatline_dixie.checks import anti_spying_check
        ok, msg = anti_spying_check.verify_anti_spying()
        return msg
    
    # Hardening actions (require confirmation)
    if user_input.lower() == "harden_ssh":
        return "SSH hardening will modify system configuration. Type 'confirm_harden_ssh' to proceed or 'preview_harden_ssh' to see what would be changed."
    if user_input.lower() == "preview_harden_ssh":
        from flatline_dixie.checks import ssh_hardening_check
        success, msg = ssh_hardening_check.apply_ssh_hardening(dry_run=True)
        return f"SSH hardening preview:\n{msg}"
    if user_input.lower() == "confirm_harden_ssh":
        from flatline_dixie.checks import ssh_hardening_check
        success, msg = ssh_hardening_check.apply_ssh_hardening(dry_run=False)
        return f"SSH hardening {'completed' if success else 'failed'}: {msg}"
    
    if user_input.lower() == "harden_smb":
        return "SMB hardening will modify system configuration. Type 'confirm_harden_smb' to proceed or 'preview_harden_smb' to see what would be changed."
    if user_input.lower() == "preview_harden_smb":
        from flatline_dixie.checks import smb_hardening_check
        success, msg = smb_hardening_check.apply_smb_hardening(dry_run=True)
        return f"SMB hardening preview:\n{msg}"
    if user_input.lower() == "confirm_harden_smb":
        from flatline_dixie.checks import smb_hardening_check
        success, msg = smb_hardening_check.apply_smb_hardening(dry_run=False)
        return f"SMB hardening {'completed' if success else 'failed'}: {msg}"
    
    if user_input.lower() == "harden_system":
        return "Full system hardening will make extensive changes. Type 'confirm_harden_system' to proceed or 'preview_harden_system' to see what would be changed."
    if user_input.lower() == "preview_harden_system":
        from flatline_dixie.checks import system_hardening_check
        success, msg = system_hardening_check.apply_full_hardening(dry_run=True)
        return f"System hardening preview:\n{msg}"
    if user_input.lower() == "confirm_harden_system":
        from flatline_dixie.checks import system_hardening_check
        success, msg = system_hardening_check.apply_full_hardening(dry_run=False)
        return f"System hardening {'completed' if success else 'failed'}: {msg}"
    
    # Anti-spying actions
    if user_input.lower() == "disable_spying_services":
        return "Anti-spying measures will disable SSH, remote desktop, and other services. Type 'confirm_disable_spying' to proceed or 'preview_disable_spying' to see what would be changed."
    if user_input.lower() == "preview_disable_spying":
        from flatline_dixie.checks import anti_spying_check
        success, msg = anti_spying_check.apply_anti_spying_hardening(dry_run=True)
        return f"Anti-spying preview:\n{msg}"
    if user_input.lower() == "confirm_disable_spying":
        from flatline_dixie.checks import anti_spying_check
        success, msg = anti_spying_check.apply_anti_spying_hardening(dry_run=False)
        return f"Anti-spying measures {'completed' if success else 'failed'}: {msg}"
    
    # Security scanning functions
    if user_input.lower() == "scan_rootkits":
        from flatline_dixie.checks.security_hardening import scan_rootkits
        result = scan_rootkits(dry_run=False)
        return f"Rootkit scan: {result['message']}"
    
    if user_input.lower() == "verify_boot":
        from flatline_dixie.checks.security_hardening import verify_boot_partitions
        result = verify_boot_partitions(dry_run=False)
        return f"Boot verification: {result['message']}"
    
    if user_input.lower() == "install_security_tools":
        from flatline_dixie.checks.security_hardening import install_security_tools
        result = install_security_tools(dry_run=False)
        return f"Security tools installation: {result['message']}"
    
    # Summary commands
    if user_input.lower() == "ssh_summary":
        from flatline_dixie.checks import ssh_hardening_check
        return ssh_hardening_check.get_ssh_hardening_summary()
    if user_input.lower() == "smb_summary":
        from flatline_dixie.checks import smb_hardening_check
        return smb_hardening_check.get_smb_security_summary()
    if user_input.lower() == "system_summary":
        from flatline_dixie.checks import system_hardening_check
        return system_hardening_check.get_system_hardening_summary()
    if user_input.lower() == "anti_spying_summary":
        from flatline_dixie.checks import anti_spying_check
        return anti_spying_check.get_anti_spying_summary()
    
    # Placeholder for future command routing
    return f"Command '{user_input}' not recognized. Type 'help' for options."

def is_hybrid_crypto_ready():
    # Placeholder: In a real system, implement actual checks for each requirement
    # For now, return False to simulate not ready, or True to simulate ready
    # Example logic (to be replaced with real checks):
    requirements = [
        os.environ.get("POST_QUANTUM_CRYPTO") == "1",
        os.environ.get("QUANTUM_KEY_DISTRIBUTION") == "1",
        os.environ.get("ZERO_TRUST_ARCHITECTURE") == "1",
        os.environ.get("CRYPTOAGILITY") == "1"
    ]
    return all(requirements)
