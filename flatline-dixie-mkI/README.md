# Flatline Dixie Mark I

Flatline Dixie Mark I is a modular, chat-style CLI security assistant for Linux systems. It helps with security audits, log monitoring, and system hardening.

## Features
- Chat-style command interface
- Modular design for future expansion
- Security-focused utilities
- Windows operating system security checks

## Usage
**Note:** Flatline Dixie Mark I may require elevated (root) permissions to perform certain security or system-altering operations. Run with appropriate privileges when necessary.

**Security Tip:** For improved system security, ensure that `inetd` and `xinetd` are either securely configured or disabled if not required. Unused or misconfigured network services can be a security risk.

Run the main script:

```bash
python main.py
```

## Project Structure
- `main.py`: Entry point and chat loop
- `flatline_dixie/`: Modules for security features
- `flatline_dixie/checks/inetd_check.py`: Automated checks and config security for inetd/xinetd
- `flatline_dixie/checks/windows_check.py`: Security checks and features for Windows operating systems
- `flatline_dixie/utils.py`: Utility functions for the project

## License
MIT