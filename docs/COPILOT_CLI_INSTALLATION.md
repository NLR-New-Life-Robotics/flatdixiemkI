# GitHub Copilot CLI Installation Guide

GitHub Copilot CLI is an AI-powered command-line tool that helps you with shell commands, git operations, and general terminal tasks. This guide will walk you through the installation and setup process.

## Prerequisites

Before installing GitHub Copilot CLI, ensure you have:

1. **GitHub Account**: You need an active GitHub account
2. **GitHub Copilot Subscription**: Either:
   - GitHub Copilot Individual subscription
   - GitHub Copilot Business (through your organization)
   - GitHub Copilot access as part of GitHub Education or Open Source programs
3. **GitHub CLI (gh)**: Version 2.20.0 or higher (check with `gh --version`)

## Installation Methods

### Method 1: Using GitHub CLI (Recommended)

This is the standard and recommended method:

```bash
# First, ensure GitHub CLI is installed and you're authenticated
gh auth login

# Install GitHub Copilot CLI extension
gh extension install github/gh-copilot
```

The authentication process will:
1. Open your web browser (or provide a device code)
2. Prompt you to authorize the application
3. Complete the authentication process

### Method 2: Using Homebrew (macOS/Linux)

If you're on macOS or Linux with Homebrew installed:

```bash
# Install GitHub CLI if not already installed
brew install gh

# Authenticate with GitHub
gh auth login

# Install GitHub Copilot CLI extension
gh extension install github/gh-copilot
```

### Method 3: Manual GitHub CLI Installation

If you don't have GitHub CLI installed:

**On Debian/Ubuntu:**
```bash
curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list > /dev/null
sudo apt update
sudo apt install gh
```

**On Fedora/CentOS/RHEL:**
```bash
sudo dnf install gh
```

**On Windows:**
Download the installer from https://github.com/cli/cli/releases or use:
```powershell
winget install --id GitHub.cli
```

Then install the Copilot extension:
```bash
gh auth login
gh extension install github/gh-copilot
```

## Verification

After installation, verify it's working:

```bash
# Check GitHub CLI version
gh --version

# Check installed extensions
gh extension list

# Test GitHub Copilot CLI
gh copilot --version
```

## Setting Up Aliases (Optional but Recommended)

GitHub Copilot CLI works best with shell aliases. Add these to your shell configuration file:

### For Bash (~/.bashrc or ~/.bash_profile):

```bash
# GitHub Copilot CLI aliases
eval "$(gh copilot alias -- bash)"
```

### For Zsh (~/.zshrc):

```bash
# GitHub Copilot CLI aliases
eval "$(gh copilot alias -- zsh)"
```

### For Fish (~/.config/fish/config.fish):

```bash
# GitHub Copilot CLI aliases
gh copilot alias -- fish | source
```

### For PowerShell (Microsoft.PowerShell_profile.ps1):

```powershell
# GitHub Copilot CLI aliases
Invoke-Expression (& gh copilot alias -- pwsh | Out-String)
```

After adding the alias, reload your shell configuration:

```bash
# For Bash
source ~/.bashrc

# For Zsh
source ~/.zshrc

# For Fish
source ~/.config/fish/config.fish
```

## Common Aliases

The setup typically creates these helpful aliases:

- `??` - Get explanations for commands
- `git?` - Get help with git commands
- `gh?` - Get help with GitHub CLI commands

## Usage Examples

### Basic Command Suggestions

```bash
# Ask Copilot to suggest a command
?? list all files modified in the last 7 days

# Ask for git help
git? undo my last commit

# Ask for GitHub CLI help
gh? create a pull request from current branch
```

### Getting Command Explanations

```bash
# Explain a command before running it
?? what does 'tar -xzf file.tar.gz' do
```

### Interactive Mode

```bash
# Start interactive session
gh copilot

# Or use specific modes
gh copilot suggest  # For shell command suggestions
gh copilot explain  # For explaining commands
```

## Troubleshooting

### Issue: "command not found: gh"

**Solution**: 
- Ensure GitHub CLI is installed (see installation methods above)
- Check if it's in your PATH: `which gh`
- Restart your terminal after installation

### Issue: "extension not found" or gh copilot not working

**Solution**:
1. Verify the extension is installed: `gh extension list`
2. Reinstall if needed: `gh extension remove gh-copilot && gh extension install github/gh-copilot`
3. Upgrade the extension: `gh extension upgrade gh-copilot`

### Issue: Authentication fails

**Solution**:
1. Check your GitHub Copilot subscription status at https://github.com/settings/copilot
2. Ensure you're logged in to the correct GitHub account: `gh auth status`
3. Try re-authenticating: `gh auth logout && gh auth login`
4. Make sure you have the necessary scopes enabled during authentication

### Issue: "permission denied" during installation

**Solution**:
```bash
# Ensure you're not using sudo unnecessarily
# GitHub CLI extensions should install in user space

# If using Homebrew and experiencing permission issues:
# Option 1: Reinstall GitHub CLI (recommended)
brew reinstall gh

# Option 2: Fix specific Homebrew directories (safer than recursive chown)
# Use your primary group instead of 'admin'
sudo chown -R $(whoami):$(id -gn) $(brew --prefix)/share
sudo chown -R $(whoami):$(id -gn) $(brew --prefix)/lib

# Option 3: If issues persist, reinstall Homebrew entirely
# Follow instructions at https://brew.sh
```

### Issue: Aliases not working

**Solution**:
1. Ensure you've added the eval statement to your shell config
2. Reload your shell configuration
3. Verify the alias command: `type ??` should show it's defined
4. If still not working, restart your terminal

## Updating GitHub Copilot CLI

To update to the latest version:

```bash
# Update GitHub CLI itself using your package manager
# On macOS/Linux with Homebrew:
brew upgrade gh

# On Debian/Ubuntu:
sudo apt update && sudo apt upgrade gh

# On Fedora/CentOS/RHEL:
sudo dnf upgrade gh

# Update the Copilot extension
gh extension upgrade gh-copilot

# Or update all extensions
gh extension upgrade --all
```

## Uninstalling

If you need to uninstall:

```bash
# Remove the Copilot extension
gh extension remove gh-copilot

# If you want to remove GitHub CLI entirely
# On macOS/Linux with Homebrew:
brew uninstall gh

# On Debian/Ubuntu:
sudo apt remove gh

# On Fedora/CentOS/RHEL:
sudo dnf remove gh
```

## Best Practices

1. **Use Descriptive Queries**: Be specific about what you want
   - Good: `?? find all python files larger than 10MB`
   - Bad: `?? find files`

2. **Review Before Running**: Always review suggested commands before executing them, especially those that modify files or system settings

3. **Learn from Suggestions**: Copilot CLI can help you learn new commands and patterns

4. **Combine with Other Tools**: Use Copilot CLI alongside traditional tools like `man` pages and `--help` flags

5. **Privacy**: Be mindful that commands you query are sent to GitHub's servers for processing

## Additional Resources

- [GitHub Copilot CLI Documentation](https://docs.github.com/en/copilot/github-copilot-in-the-cli)
- [GitHub Copilot CLI Repository](https://github.com/github/gh-copilot)
- [GitHub Copilot Subscription](https://github.com/features/copilot)
- [Report Issues](https://github.com/github/gh-copilot/issues)

## Security Considerations

When using GitHub Copilot CLI in a security-focused project like Flatline Dixie:

1. **Sensitive Commands**: Be cautious when asking about commands that might expose sensitive information
2. **Review Suggestions**: Always review security-related command suggestions carefully
3. **Local Execution**: Remember that while queries go to GitHub, actual command execution is local
4. **Audit Trail**: Consider logging important commands for security auditing

## Integration with Flatline Dixie

You can use GitHub Copilot CLI to help with:

- Understanding complex security commands
- Exploring system hardening options
- Learning about security tools and their usage
- Generating scripts for security automation (with review)

Example queries:
```bash
?? check all listening ports on linux
?? find files with setuid bit set
?? scan for world-writable files
git? show security-related commits from last month
```

Remember to always review and understand commands before running them, especially in production security contexts.
