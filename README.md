# Humanize AI Text

A CLI tool and Claude Code skill that analyzes AI-generated text and helps you rewrite it to sound human-written.

This is a local, open-source alternative to paid services like WriteHuman and Rewritify ($12-36/month). Works perfectly as a Claude Code skill with no API keys needed, or as a standalone CLI tool.

## Features

- **Local Analysis**: Heuristic analyzer runs completely offline, no API needed
- **8-Dimension Scoring**: Analyzes sentence variance, AI vocabulary, contractions, hedging, and more
- **Claude Code Skill**: Generates targeted rewrite prompts for Claude to execute
- **Smart Targeting**: Identifies specific issues and flagged sentences
- **Compare Mode**: See before/after analysis side-by-side
- **Two Modes**:
  - **Skill Mode** (default): Analysis + prompt generation, no API key needed
  - **Full Mode**: Includes automated rewriting with Anthropic API

## Installation

### For Claude Code Users (Recommended)

```bash
# Clone the repository into your project
git clone https://github.com/yourusername/humanize.git

# Install the CLI tool
cd humanize
pip install -e .
```

The skill will be automatically discovered by Claude Code from `.claude/skills/humanize/SKILL.md`.

To verify it's installed:
- In Claude Code, the skill will activate automatically when you ask about AI-generated text
- Or manually invoke with `/skill humanize`

### For Standalone CLI Use

```bash
# Clone and install
git clone https://github.com/yourusername/humanize.git
cd humanize
pip install -e .
```

This installs two commands:
- `humanize` - Analysis + prompt generation (no API key needed)
- `humanize-full` - Full automated rewriting (requires ANTHROPIC_API_KEY)

## Quick Start

### As a Claude Code Skill (Recommended)

```bash
# Analyze text for AI patterns
humanize input.txt

# Get a rewrite prompt to use with Claude
humanize input.txt --prompt

# Get a targeted prompt based on analysis
humanize input.txt --prompt --tone casual --intensity medium

# Compare original vs rewritten
humanize compare original.txt rewritten.txt

# From stdin
cat draft.md | humanize
```

### As a Standalone CLI (with Anthropic API)

```bash
# Set your API key
export ANTHROPIC_API_KEY="your-key-here"

# Full automated rewriting
humanize-full input.txt --verbose

# With specific options
humanize-full input.txt --tone casual --analyzer combined

# Analyze only
humanize-full input.txt --analyze-only --analyzer heuristic
```

## Usage

### Skill Mode (humanize)

```
humanize [INPUT_FILE]

Options:
  -a, --analyze         Analyze text (default behavior)
  -p, --prompt          Generate rewrite prompt for Claude
  --tone [formal|casual|conversational|academic|professional|auto]
                        Target tone (default: auto)
  --intensity [light|medium|heavy]
                        Rewrite intensity (default: medium)

Commands:
  compare ORIGINAL REWRITTEN
                        Compare two files with before/after analysis
```

### Full Mode (humanize-full)

```
humanize-full [OPTIONS] [INPUT_FILE]

All skill mode options plus:
  --analyzer [self-critique|heuristic|combined|gptzero]
                Analysis method (default: combined)
  --threshold FLOAT
                Target AI score, 1-10 scale (default: 3.5)
  --max-iterations INT
                Max rewrite-analyze cycles (default: 3)
  --output PATH
                Output file (default: stdout)
  --verbose
                Print scores and feedback at each iteration
  --analyze-only
                Just score the input, don't rewrite
  --compare
                Show before/after with scores
  --model TEXT
                Anthropic model for rewriting
  --gptzero-key TEXT
                GPTZero API key
```

## How It Works

### Skill Mode Workflow

1. **Analyze**: Run `humanize input.txt` to get AI detection scores
2. **Review**: See which dimensions scored high (AI-like) and specific issues
3. **Generate Prompt**: Run with `--prompt` to get a targeted rewrite prompt
4. **Rewrite**: Copy the prompt and ask Claude to rewrite your text
5. **Verify**: Use `humanize compare original.txt rewritten.txt` to check improvement

### Analyzers (Full Mode)

#### Heuristic (Default in Skill Mode)
- **Pros**: Free, fast, deterministic, works offline
- **Cons**: Won't catch everything a real detector catches
- **Use when**: You want instant local analysis

#### Self-Critique (Full Mode)
- **Pros**: Good at catching nuanced patterns
- **Cons**: Requires API key, somewhat circular
- **Use when**: You want deeper analysis

#### Combined (Full Mode Default)
- **Pros**: Best balance - uses both heuristic and self-critique
- **Use when**: You want the most reliable analysis

#### GPTZero (Full Mode)
- **Pros**: Real-world detector used by institutions
- **Cons**: Requires GPTZero API key, cost
- **Use when**: You want to verify against an actual detector

## How It Works

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│  Input Text  │────▶│  Humanizer   │────▶│  Analyzer    │
│             │     │  (Claude)    │     │              │
└─────────────┘     └──────────────┘     └──────┬───────┘
                           ▲                     │
                           │   feedback loop     │
                           │  (flagged sentences,│
                           │   specific issues)  │
                           └─────────────────────┘
                                    │
                                    ▼ score < threshold OR max_iterations
                              ┌──────────┐
                              │  Output   │
                              └──────────┘
```

### Scoring Dimensions (1-10 scale)

The analyzer evaluates text on 8 dimensions:

1. **Sentence Length Variance** - Variety in sentence lengths
2. **Burstiness** - Vocabulary diversity and unpredictability
3. **AI Vocabulary** - Use of AI-tell words ("leverage", "delve", "robust", etc.)
4. **Structural Predictability** - Predictable paragraph patterns
5. **Hedging Balance** - Excessive hedging phrases
6. **Contraction Rate** - Natural use of contractions
7. **Opening/Closing** - Cliche openers and neat conclusions
8. **Transitional Overuse** - "Furthermore", "Moreover", etc.

**Overall AI Score** = weighted average of all dimensions

## Examples

### Analyze Only

```bash
humanize input.txt --analyze-only
```

Output:
```
AI Score: 7.2/10

Dimension Scores:
  Opening/Closing                9.0/10 ← worst
  AI Vocabulary                  9.0/10 ← worst
  Hedging Balance                8.0/10 ← worst
  Contraction Rate               8.0/10
  Sentence Variance              7.0/10
  Structural Predictability      7.0/10
  Burstiness                     6.0/10
  Transitional Overuse           4.0/10

Issues Found:
  • High AI vocabulary usage: "leverage" (2x), "utilize" (1x), "multifaceted" (1x)
  • Excessive hedging phrases: "it's important to note", "in today's rapidly"
  • Low contraction rate (0%), sounds too formal

AI-tell words found:
  "leverage" (2x), "utilize" (1x), "multifaceted" (1x), "robust" (1x)

Hedging phrases found:
  "it's important to note" (1x), "in today's rapidly" (1x)

Contractions: 0 found, 12 opportunities

Flagged Sentences:
  1. "In today's rapidly evolving digital landscape, it's important to note..."
  2. "This multifaceted approach leverages the robust capabilities..."
```

### Verbose Mode

```bash
humanize input.txt --verbose
```

Output:
```
=== Iteration 1 ===
Analyzing text...
AI Score: 7.2/10
Worst: opening/closing (9.0), ai vocabulary (9.0), hedging balance (8.0)
Flagged: 3 sentences
Rewriting with targeted feedback...

=== Iteration 2 ===
Analyzing text...
AI Score: 4.1/10
Worst: structural predictability (5.0), hedging balance (5.0), burstiness (4.0)
Flagged: 1 sentence
Rewriting with targeted feedback...

=== Iteration 3 ===
Analyzing text...
AI Score: 2.8/10
✓ Below threshold (3.5)

✓ Reached threshold (3.5) in 3 iteration(s)
Final AI Score: 2.8/10

============================================================
FINAL TEXT:
============================================================

[rewritten text here]
```

### Compare Mode

```bash
humanize input.txt --compare
```

Shows before/after side-by-side with dimension comparison table.

## Intensity Levels

- **Light**: Keep structure mostly intact. Fix vocabulary, add contractions, remove AI-isms. Touch ~20-30% of sentences.
- **Medium** (default): Restructure some paragraphs, vary patterns, add personality. Rewrite ~40-60% of sentences.
- **Heavy**: New paragraph structure, different sentence patterns, strong voice. Rewrite ~70-90% of sentences.

## Tone Options

- **auto** (default): Match the input text's tone
- **formal**: Professional and polished
- **casual**: Relaxed and friendly
- **conversational**: Like talking to someone
- **academic**: Rigorous but human
- **professional**: Business-appropriate

## Running Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run with coverage
pytest --cov=humanize
```

## Development

Project structure:

```
humanize/
├── humanize/
│   ├── __init__.py
│   ├── cli.py              # CLI entry point
│   ├── rewriter.py         # Anthropic API calls
│   ├── analyzers/
│   │   ├── heuristic.py    # Local scoring
│   │   ├── self_critique.py# Claude analysis
│   │   ├── gptzero.py      # GPTZero API
│   │   └── combined.py     # Multi-analyzer
│   ├── feedback.py         # Feedback loop
│   ├── wordlists.py        # AI vocabulary lists
│   └── display.py          # Output formatting
├── tests/
│   ├── test_heuristic.py
│   └── fixtures/
│       ├── ai_generated.txt
│       └── human_written.txt
├── pyproject.toml
└── README.md
```

## Environment Variables

- `ANTHROPIC_API_KEY` - Required for rewriting and self-critique analyzer
- `GPTZERO_API_KEY` - Required only if using GPTZero analyzer

## Tips

1. **Start with analyze-only** to see what needs fixing
2. **Use compare mode** to see improvements
3. **Try different intensities** - sometimes light is enough
4. **Adjust threshold** based on your needs:
   - Academic/strict: 2.5
   - General use: 3.5 (default)
   - Blog/casual: 4.5
5. **Max iterations**: Diminishing returns after 3-4 passes

## License

MIT

## Contributing

Issues and PRs welcome! This is a community tool for everyone frustrated with $12-36/month AI humanizer subscriptions.
