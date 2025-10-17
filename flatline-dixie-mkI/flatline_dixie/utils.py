def check_firewall_status():
    import subprocess

    try:
        output = subprocess.check_output("netsh advfirewall show allprofiles", shell=True, text=True)
        return "Firewall Status:\n" + output
    except subprocess.CalledProcessError as e:
        return f"Error checking firewall status: {e}"

def check_system_updates():
    import subprocess

    try:
        output = subprocess.check_output("powershell -Command \"Get-WindowsUpdate\"", shell=True, text=True)
        return "System Updates:\n" + output
    except subprocess.CalledProcessError as e:
        return f"Error checking system updates: {e}"

def check_user_account_security():
    import subprocess

    try:
        output = subprocess.check_output("net user", shell=True, text=True)
        return "User Account Security:\n" + output
    except subprocess.CalledProcessError as e:
        return f"Error checking user account security: {e}"