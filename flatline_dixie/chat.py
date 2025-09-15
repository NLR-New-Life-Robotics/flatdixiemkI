# flatline_dixie/chat.py

import os

def handle_input(user_input):
    if user_input.lower() == "help":
        return "Available commands: help, exit, check_inetd, check_hybrid_crypto, check_init,check_ssh"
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
