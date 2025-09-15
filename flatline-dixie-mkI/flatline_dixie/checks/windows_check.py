# Security checks and features for Windows, MacOS, and Linux operating systems

import subprocess
import sys

def check_windows_updates():
    """Check for pending Windows updates."""
    if not sys.platform.startswith('win'):
        return "This check is only supported on Windows."
    try:
        result = subprocess.run(['powershell', '-Command', 'Get-WindowsUpdate'], capture_output=True, text=True)
        if result.returncode == 0:
            updates = result.stdout.strip()
            if updates:
                return "Pending updates:\n" + updates
            else:
                return "No pending updates."
        else:
            return "Error checking for updates: " + result.stderr.strip()
    except Exception as e:
        return f"An error occurred while checking for updates: {str(e)}"

def check_windows_firewall_status():
    """Check the status of the Windows Firewall."""
    if not sys.platform.startswith('win'):
        return "This check is only supported on Windows."
    try:
        result = subprocess.run(['netsh', 'advfirewall', 'show', 'allprofiles'], capture_output=True, text=True)
        if result.returncode == 0:
            return "Firewall status:\n" + result.stdout.strip()
        else:
            return "Error checking firewall status: " + result.stderr.strip()
    except Exception as e:
        return f"An error occurred while checking firewall status: {str(e)}"

def check_windows_user_account_security():
    """Check for user account security settings."""
    if not sys.platform.startswith('win'):
        return "This check is only supported on Windows."
    try:
        result = subprocess.run(['net', 'user'], capture_output=True, text=True)
        if result.returncode == 0:
            return "User account details:\n" + result.stdout.strip()
        else:
            return "Error checking user account security: " + result.stderr.strip()
    except Exception as e:
        return f"An error occurred while checking user account security: {str(e)}"

def check_macos_updates():
    """Check for pending MacOS updates."""
    if not sys.platform == 'darwin':
        return "This check is only supported on MacOS."
    try:
        result = subprocess.run(['softwareupdate', '-l'], capture_output=True, text=True)
        if result.returncode == 0:
            updates = result.stdout.strip()
            if 'No new software available.' in updates:
                return "No pending updates."
            else:
                return "Pending updates:\n" + updates
        else:
            return "Error checking for updates: " + result.stderr.strip()
    except Exception as e:
        return f"An error occurred while checking for updates: {str(e)}"

def check_macos_firewall_status():
    """Check the status of the MacOS Firewall."""
    if not sys.platform == 'darwin':
        return "This check is only supported on MacOS."
    try:
        result = subprocess.run(['/usr/libexec/ApplicationFirewall/socketfilterfw', '--getglobalstate'], capture_output=True, text=True)
        if result.returncode == 0:
            return "Firewall status:\n" + result.stdout.strip()
        else:
            return "Error checking firewall status: " + result.stderr.strip()
    except Exception as e:
        return f"An error occurred while checking firewall status: {str(e)}"

def check_macos_user_account_security():
    """Check for user account security settings on MacOS."""
    if not sys.platform == 'darwin':
        return "This check is only supported on MacOS."
    try:
        result = subprocess.run(['dscl', '.', 'list', '/Users'], capture_output=True, text=True)
        if result.returncode == 0:
            return "User accounts:\n" + result.stdout.strip()
        else:
            return "Error checking user accounts: " + result.stderr.strip()
    except Exception as e:
        return f"An error occurred while checking user accounts: {str(e)}"

def check_linux_updates():
    """Check for pending Linux updates (Debian/Ubuntu and RedHat/CentOS)."""
    if not sys.platform.startswith('linux'):
        return "This check is only supported on Linux."
    try:
        # Try apt first
        result = subprocess.run(['apt', 'list', '--upgradable'], capture_output=True, text=True)
        if result.returncode == 0 and 'upgradable' in result.stdout:
            updates = result.stdout.strip()
            if updates:
                return "Pending updates (apt):\n" + updates
            else:
                return "No pending updates (apt)."
        # Try yum/dnf if apt is not available
        result = subprocess.run(['yum', 'check-update'], capture_output=True, text=True)
        if result.returncode == 100:
            return "Pending updates (yum):\n" + result.stdout.strip()
        elif result.returncode == 0:
            return "No pending updates (yum)."
        else:
            return "Error checking updates with yum: " + result.stderr.strip()
    except FileNotFoundError:
        return "Neither apt nor yum found. Please check your package manager manually."
    except Exception as e:
        return f"An error occurred while checking for updates: {str(e)}"

def check_linux_firewall_status():
    """Check the status of the Linux firewall (ufw or firewalld)."""
    if not sys.platform.startswith('linux'):
        return "This check is only supported on Linux."
    try:
        # Try ufw first
        result = subprocess.run(['ufw', 'status'], capture_output=True, text=True)
        if result.returncode == 0:
            return "Firewall status (ufw):\n" + result.stdout.strip()
        # Try firewalld
        result = subprocess.run(['firewall-cmd', '--state'], capture_output=True, text=True)
        if result.returncode == 0:
            return "Firewall status (firewalld):\n" + result.stdout.strip()
        else:
            return "Error checking firewall status: " + result.stderr.strip()
    except FileNotFoundError:
        return "Neither ufw nor firewalld found. Please check your firewall status manually."
    except Exception as e:
        return f"An error occurred while checking firewall status: {str(e)}"

def check_linux_user_account_security():
    """Check for user account security settings on Linux."""
    if not sys.platform.startswith('linux'):
        return "This check is only supported on Linux."
    try:
        result = subprocess.run(['cat', '/etc/passwd'], capture_output=True, text=True)
        if result.returncode == 0:
            return "User accounts (/etc/passwd):\n" + result.stdout.strip()
        else:
            return "Error checking user accounts: " + result.stderr.strip()
    except Exception as e:
        return f"An error occurred while checking user accounts: {str(e)}"

def main_menu():
    print("\n=== System Security Checks Menu ===")
    print("1. Windows Checks")
    print("2. MacOS Checks")
    print("3. Linux (All Distros) Checks")
    print("0. Exit")
    while True:
        choice = input("Select an option (0-3): ").strip()
        if choice == '1':
            print("\n[Windows Checks]")
            print(check_windows_updates())
            print(check_windows_firewall_status())
            print(check_windows_user_account_security())
        elif choice == '2':
            print("\n[MacOS Checks]")
            print(check_macos_updates())
            print(check_macos_firewall_status())
            print(check_macos_user_account_security())
        elif choice == '3':
            print("\n[Linux Checks]")
            print(check_linux_updates())
            print(check_linux_firewall_status())
            print(check_linux_user_account_security())
        elif choice == '0':
            print("Exiting. Stay secure!")
            break
        else:
            print("Invalid option. Please select 0, 1, 2, or 3.")

if __name__ == "__main__":
    main_menu()