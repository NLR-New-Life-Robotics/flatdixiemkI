# Flatline Dixie Mark I

Flatline Dixie Mark I is a comprehensive security assessment and hardening system for Linux systems.

It provides both passive security checks and active system hardening capabilities through a modular, chat-style interface.

## Features
- **Advanced Security Analysis**: Comprehensive system security assessment
- **Active System Hardening**: SSH, SMB, network, and system-wide security hardening
- **Custom Hardening Playbooks**: Choose specific hardening routines to run in one go
- **Rootkit Detection**: Integrated scanning with chkrootkit and rkhunter
- **Boot Security**: MMC boot partition verification and security
- **Quantum-Safe Assessment**: Hybrid cryptography readiness evaluation
- **GUI Interface**: PyQt5-based graphical interface
- **CLI Interface**: Command-line and interactive chat modes
- **Modular Design**: Extensible architecture for security modules


## Usage
**Note:** Flatline Dixie Mark I may require elevated (root) permissions to perform certain security or system-altering operations. Run with appropriate privileges when necessary.

### Security Assessment Commands

#### Basic Security Checks
- **check_inetd**: Checks inetd/xinetd status and configuration
- **check_hybrid_crypto**: Checks for hybrid cryptography readiness  
- **check_init**: Verifies init process integrity (detects tampering)
- **check_ssh**: Basic SSH configuration security check

#### Advanced Security Hardening Checks  
- **check_ssh_hardening**: Comprehensive SSH security assessment
- **check_smb_hardening**: SMB/Samba security analysis
- **check_system_hardening**: Full system security evaluation
- **check_anti_spying**: Comprehensive protection against spying services

#### Active Hardening Commands (Modify System)
- **harden_ssh**: Apply SSH security hardening (port change, disable root login, etc.)
- **harden_smb**: Secure SMB services (disable, block ports, harden config)
- **harden_system**: Full system hardening (cameras, services, sudo, network)
- **disable_spying_services**: Comprehensive anti-spying protection (disable SSH, RDP, streaming, etc.)
- **custom_hardening**: Interactive/task-driven hardening runner (mix and match hardening steps)

#### Security Scanning
- **scan_rootkits**: Run chkrootkit and rkhunter scans
- **verify_boot**: Check MMC boot partition security
- **install_security_tools**: Install security scanning tools

#### Summary Reports
- **ssh_summary**: Detailed SSH security status
- **smb_summary**: SMB/Samba security overview  
- **system_summary**: Comprehensive system security report
- **anti_spying_summary**: Detailed anti-spying protection analysis

### Example Usage


### GUI Mode
The default PyQt5-based GUI is version **1.1**:
```bash
python -m flatline_dixie.gui
```
Or, if running from the repo root:
```bash
python flatline_dixie/gui.py
```
The GUI provides a chat-style interface for all Flatline Dixie commands.

The previous GUI (**version 1.0**) is archived at `archive/gui_v1_0.py` and can be launched with:
```bash
python archive/gui_v1_0.py
```
Use this legacy build if you need the original layout or workflows.

### CLI Mode
Start the CLI:
```bash
python main.py
```
### Standalone Security Hardening CLI
Use the dedicated security hardening command-line interface:
```bash
python security_hardening_cli.py --help
```

Examples:
```bash
# Check SSH security
python security_hardening_cli.py check_ssh

# Check comprehensive anti-spying protection
python security_hardening_cli.py check_anti_spying

# Preview what SSH hardening would do (dry run)
python security_hardening_cli.py harden_ssh --dry-run

# Apply SSH hardening
python security_hardening_cli.py harden_ssh

# Disable spying services (SSH, RDP, streaming, etc.)
python security_hardening_cli.py disable_spying --dry-run
python security_hardening_cli.py disable_spying

# Run complete system hardening (dry run first!)
python security_hardening_cli.py harden_all --dry-run
python security_hardening_cli.py harden_all

# Run a custom hardening set (interactive or scripted)
python security_hardening_cli.py custom_hardening --list
python security_hardening_cli.py custom_hardening --custom-task harden_ssh --custom-task harden_firewall
python security_hardening_cli.py custom_hardening  # prompts for selections

### Custom Hardening Task Keys

When using `custom_hardening`, you can supply one or more task keys with `--custom-task` (repeatable) or select them interactively. Available keys:

- `harden_ssh` – Apply the opinionated SSH configuration
- `harden_smb` – Disable and harden Samba/SMB services
- `harden_system` – Invoke the full system hardening routine
- `harden_inetd` – Disable inetd/xinetd and lock configuration permissions
- `block_remote_apps` – Apply remote application blocking policies
- `restrict_loopback` – Restrict loopback interfaces per loopback_restriction module
- `cleanup_accounts` – Run account cleanup with conservative safeguards
- `anti_spying` – Apply anti-spying mitigations
- `remediate_rootkits` – Execute the rootkit remediation workflow
- `install_security_tools` – Ensure core security tooling is installed
- `install_firewall_tools` – Install firewall helper packages
- `harden_firewall` – Apply comprehensive firewall hardening
- `configure_fail2ban` – Configure Fail2Ban using bundled policy
- `scan_rootkits` – Run rootkit detection tooling
- `verify_boot` – Verify boot partition integrity
- `run_full_hardening` – Execute the full hardening pipeline

# Get detailed security summaries
python security_hardening_cli.py summary_system
python security_hardening_cli.py summary_anti_spying
```

## 🛡️ Anti-Spying Protection

The comprehensive anti-spying module protects against services that could be exploited for surveillance on infected systems:

### Protected Services & Protocols:
- **Remote Access**: SSH, Telnet, RSH, RLogin, RExec
- **Remote Desktop**: RDP, VNC (all variants), X11 forwarding
- **Screen Sharing**: GNOME Remote Desktop, Vino, Miracast, Chromecast
- **File Sharing**: SMB/Samba, NFS, FTP (all variants), Dropbear
- **Network Discovery**: Avahi, Bonjour, mDNS, UPnP, DLNA
- **Web Services**: Apache, Nginx, Cockpit, Webmin
- **Streaming Protocols**: RTSP, RTMP, RTP, SIP
- **Audio/Video**: Camera devices, audio capture, streaming ports

### Protection Measures:
- **Service Masking**: Prevents services from starting even if re-enabled
- **Port Blocking**: Firewall rules for 30+ spying-related ports
- **Device Security**: Restricts camera and audio device permissions
- **Module Blacklisting**: Prevents loading of video capture kernel modules
- **Udev Rules**: Hardware-level device access restrictions

### Interactive Chat Mode
At the prompt, type:
```
check_init
```
You will see output like:
```
/usr/lib/systemd/systemd hash: <sha256sum>
```
Compare this hash to a trusted baseline to verify integrity. If the file is missing or the hash is unexpected, investigate further.

**Security Tip:**
For improved system security, ensure that `inetd` and `xinetd` are either securely configured or disabled if not required. Unused or misconfigured network services are a security risk.

## Project Structure
- `main.py`: Entry point and chat loop
- `flatline_dixie/`: Modules for security features
- `flatline_dixie/checks/inetd_check.py`: Automated checks and config security for inetd/xinetd
- `flatline_dixie/checks/custom_hardening.py`: Orchestrator for ad-hoc hardening bundles (CLI-integrated)

## Documentation

- **[GitHub Copilot CLI Installation Guide](docs/COPILOT_CLI_INSTALLATION.md)**: Comprehensive guide for installing and using GitHub Copilot CLI to assist with command-line tasks and development

## License
Private 
