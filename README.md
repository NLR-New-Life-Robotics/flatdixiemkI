# New Life Robotics....
# Where we give life a second chance...
# Where life is given a second chance...
# A second chance at life...




# Flatline Dixie Mark I

Flatline Dixie Mark I is a modular, chat-style CLI security assistant for Linux, Windows and MacOS systems.

It helps with security audits, log monitoring, and system hardening.

## Features
- GUI 
- Chat-style command interface for AI
- Modular design for future expansion
- Security-focused utilities


## Usage
**Note:** Flatline Dixie Mark I may require elevated (root) permissions to perform certain security or system-altering operations. Run with appropriate privileges when necessary.

### Security Checks

- **check_inetd**: Checks inetd/xinetd status and configuration.
- **check_hybrid_crypto**: Checks for hybrid cryptography readiness.
- **check_init**: Verifies that `/sbin/init` (the system's init process, usually systemd) has not been tampered with. This check computes the hash of the real init binary and displays it. Compare this hash to a known-good value for your system to detect tampering. (Note: On Arch Linux, /sbin/init is typically a symlink to /usr/lib/systemd/systemd.)

#### Example usage:


### GUI Mode
You can use the new PyQt5-based GUI:
```bash
python -m flatline_dixie.gui
```
Or, if running from the repo root:
```bash
python flatline_dixie/gui.py
```
The GUI provides a chat-style interface for all Flatline Dixie commands.

### CLI Mode
Start the CLI:
```bash
python main.py
```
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

## License
Private 
