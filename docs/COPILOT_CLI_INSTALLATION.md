# GitHub Copilot CLI Installation Guide

GitHub Copilot CLI is an AI-powered command-line tool that helps you with shell commands, git operations, and general terminal tasks. This guide will walk you through the installation and setup process.

## Prerequisites

Before installing GitHub Copilot CLI, ensure you have:

1. **GitHub Account**: You need an active GitHub account
2. **GitHub Copilot Subscription**: Either:
   - GitHub Copilot Individual subscription
   - GitHub Copilot Business (through your organization)
   - GitHub Copilot access as part of GitHub Education or Open Source programs
3. **Node.js**: Version 16 or higher (recommended: v18 or v20)
4. **npm**: Usually comes with Node.js

## Installation Methods

### Method 1: Using npm (Recommended)

This is the easiest and most common method:

```bash
# Install GitHub Copilot CLI globally
npm install -g @githubnext/github-copilot-cli
```

After installation, you need to authenticate:

```bash
# Authenticate with GitHub
github-copilot-cli auth
```

This will:
1. Open your web browser
2. Prompt you to authorize the application
3. Complete the authentication process

### Method 2: Using Homebrew (macOS/Linux)

If you're on macOS or Linux with Homebrew installed:

```bash
# Tap the GitHub CLI extensions
brew tap github/gh

# Install GitHub Copilot CLI extension
gh extension install github/gh-copilot
```

### Method 3: Manual Installation

1. Clone the repository:
```bash
git clone https://github.com/github/gh-copilot
cd gh-copilot
```

2. Install dependencies and link:
```bash
npm install
npm link
```

## Verification

After installation, verify it's working:

```bash
# Check version
github-copilot-cli --version

# Or if using gh extension
gh copilot --version
```

## Setting Up Aliases (Optional but Recommended)

GitHub Copilot CLI works best with shell aliases. Add these to your shell configuration file:

### For Bash (~/.bashrc or ~/.bash_profile):

```bash
# GitHub Copilot CLI aliases
eval "$(github-copilot-cli alias -- "$0")"
```

### For Zsh (~/.zshrc):

```bash
# GitHub Copilot CLI aliases
eval "$(github-copilot-cli alias -- "$0")"
```

### For Fish (~/.config/fish/config.fish):

```bash
# GitHub Copilot CLI aliases
github-copilot-cli alias -- fish | source
```

### For PowerShell (Microsoft.PowerShell_profile.ps1):

```powershell
# GitHub Copilot CLI aliases
Invoke-Expression (& github-copilot-cli alias -- pwsh | Out-String)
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
github-copilot-cli

# Or using gh extension
gh copilot
```

## Troubleshooting

### Issue: "command not found: github-copilot-cli"

**Solution**: 
- Ensure npm's global bin directory is in your PATH
- Find the directory: `npm config get prefix`
- Add to PATH: `export PATH="$(npm config get prefix)/bin:$PATH"`
- Or reinstall with sudo: `sudo npm install -g @githubnext/github-copilot-cli`

### Issue: Authentication fails

**Solution**:
1. Check your GitHub Copilot subscription status at https://github.com/settings/copilot
2. Ensure you're logged in to the correct GitHub account
3. Try re-authenticating: `github-copilot-cli auth --reset`
4. Clear credentials and re-authenticate: `github-copilot-cli auth logout && github-copilot-cli auth`

### Issue: "permission denied" during installation

**Solution**:
```bash
# Option 1: Use npx (doesn't require global install)
npx @githubnext/github-copilot-cli

# Option 2: Configure npm to install globally without sudo
mkdir ~/.npm-global
npm config set prefix '~/.npm-global'
echo 'export PATH=~/.npm-global/bin:$PATH' >> ~/.bashrc
source ~/.bashrc

# Then install normally
npm install -g @githubnext/github-copilot-cli
```

### Issue: Node.js version too old

**Solution**:
Update Node.js to version 16 or higher:

```bash
# Using nvm (recommended)
nvm install 18
nvm use 18

# Or download from nodejs.org
# https://nodejs.org/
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
# If installed via npm
npm update -g @githubnext/github-copilot-cli

# If installed via gh extension
gh extension upgrade gh-copilot

# Or via Homebrew
brew upgrade gh
```

## Uninstalling

If you need to uninstall:

```bash
# If installed via npm
npm uninstall -g @githubnext/github-copilot-cli

# If installed via gh extension
gh extension remove gh-copilot

# If installed via Homebrew
brew uninstall gh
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
