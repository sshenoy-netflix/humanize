# Installation Guide

## Installing the Humanize Skill for Claude Code

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/humanize.git
cd humanize
```

The skill is automatically discovered from `.claude/skills/humanize/SKILL.md` when you work in this directory!

### Step 2: Install Python Dependencies

```bash
cd .claude/skills/humanize
pip install -r requirements.txt
```

This installs the required Python packages (anthropic, click, rich, requests).

### Step 3: Verify Installation

1. **Test the analyzer:**
   ```bash
   cd .claude/skills/humanize
   echo "In today's rapidly evolving digital landscape, it's important to note that we must leverage our robust capabilities." | python -m scripts.cli_skill
   ```

   You should see AI detection scores.

2. **Test the skill in Claude Code:**
   - Ask Claude: "Does this sound AI-generated? [paste some text]"
   - The skill should automatically activate

### Alternative: Personal Installation (Available Everywhere)

To use this skill in all your projects, copy it to your personal skills directory:

```bash
# Copy entire skill directory
cp -r .claude/skills/humanize ~/.claude/skills/

# Install dependencies
cd ~/.claude/skills/humanize
pip install -r requirements.txt
```

Now the skill will be available in all your projects!

## Uninstalling

```bash
# Remove the skill
rm -rf ~/.claude/skills/humanize

# Optionally uninstall Python packages (only if not used elsewhere)
pip uninstall anthropic click rich requests
```

## Troubleshooting

**Skill not activating?**
- Verify the file is at `~/.claude/skills/humanize/SKILL.md`
- Restart Claude Code
- Try manually invoking with `/skill humanize`

**Script errors?**
- Make sure you ran `pip install -r requirements.txt` from `.claude/skills/humanize`
- Check that your Python environment is activated
- Verify Python 3.9+ is installed: `python --version`
