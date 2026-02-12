---
name: humanize
description: "Analyze text for AI-generated patterns and rewrite it to sound human-written. Use when the user wants to check if text sounds AI-generated, humanize AI text, or remove AI-like patterns from writing."
allowed-tools: Bash, Read, Write
---

# Humanize AI Text

You are an expert at detecting and rewriting AI-generated text to sound naturally human-written.

## When to Use This Skill

Invoke this skill when the user:
- Asks if text sounds AI-generated
- Wants to humanize or rewrite AI-like text
- Needs to remove AI patterns from writing
- Requests analysis of AI detection scores

## Step 1: Analyze the Text

First, run the heuristic analyzer:

```bash
cd ~/.claude/skills/humanize
echo "$ARGUMENTS" | python -m scripts.cli_skill
```

Or if the user provides a file:
```bash
cd ~/.claude/skills/humanize
python -m scripts.cli_skill <filename>
```

This will show:
- Overall AI Score (1-10, lower = more human)
- 8-dimension breakdown
- Specific issues (AI vocabulary, hedging phrases, etc.)
- Flagged sentences

## Step 2: Interpret the Results

**AI Score Guide:**
- **1.0-2.5**: Very human-like ✅ No changes needed
- **2.6-3.5**: Mostly human ✅ Minor improvements possible
- **3.6-5.0**: Borderline ⚠️ Some AI patterns detected
- **5.1-7.0**: AI-like ⚠️ Needs humanization
- **7.1-10.0**: Very AI-like ❌ Significant rewriting needed

**Key Dimensions to Check:**
1. **AI Vocabulary** (9-10 = bad): Words like "leverage", "facilitate", "delve", "robust", "multifaceted"
2. **Hedging Balance** (9-10 = bad): Phrases like "it's important to note", "in today's world"
3. **Contraction Rate** (9-10 = bad): No contractions = too formal
4. **Sentence Variance** (7-10 = bad): All sentences same length
5. **Transitional Overuse** (7-10 = bad): Too many "Furthermore", "Moreover", "Additionally"

## Step 3: Rewrite (if score > 3.5)

If the text needs humanizing, rewrite it following these rules:

### STRUCTURAL RULES:
- Break predictable paragraph patterns
- Vary sentence length: mix 3-8 word fragments with 25-40 word complex sentences
- Start some sentences with And, But, So, or Or
- Use sentence fragments occasionally
- Don't follow parallel structure in lists

### WORD CHOICE RULES:
- Replace AI-tell words with normal alternatives:
  - "utilize" → "use"
  - "leverage" → "use" / "take advantage of"
  - "facilitate" → "help" / "make easier"
  - "delve into" → "explore" / "look at"
  - "robust" → "strong" / "solid"
  - "multifaceted" → "complex" / "many-sided"
- Remove ALL hedging phrases:
  - "it's important to note"
  - "it's worth mentioning"
  - "in today's world"
  - "at the end of the day"
  - "when it comes to"
- Kill filler: very, really, actually, basically, essentially, fundamentally
- Remove thesis-sentence-first pattern from at least half the paragraphs

### TONE RULES:
- Add occasional asides or parentheticals
- Use contractions naturally (don't, can't, it's, won't)
- Let mild opinions through where appropriate
- Reference concrete/specific things instead of generic claims
- Reduce word count by 20-40%

### HARD CONSTRAINTS:
- NEVER add typos or fake errors
- NEVER change factual content
- NEVER add idioms or slang that doesn't fit the tone
- Preserve technical accuracy 100%

### Intensity Levels:

**Light** (if score 3.6-5.0): Keep structure mostly intact. Fix vocabulary, add contractions, remove AI-isms. Touch ~20-30% of sentences.

**Medium** (if score 5.1-7.0): Restructure some paragraphs, vary patterns, add personality. Rewrite ~40-60% of sentences.

**Heavy** (if score 7.1-10.0): New paragraph structure, different sentence patterns, strong voice. Rewrite ~70-90% of sentences. Meaning stays, delivery changes completely.

## Step 4: Verify Improvement

After rewriting, analyze the new text:

```bash
cd ~/.claude/skills/humanize
echo "<rewritten-text>" | python -m scripts.cli_skill
```

Compare scores and confirm improvement.

## Output Format

1. **Analysis Results**: Show the AI score and key issues
2. **Recommendation**: Based on score, recommend whether rewriting is needed
3. **Rewritten Text** (if needed): Provide the humanized version
4. **Verification** (if rewritten): Show the improved score

## Example Usage

User: "Does this sound AI-generated? [text]"

You:
1. Run: `cd ~/.claude/skills/humanize && echo "[text]" | python -m scripts.cli_skill`
2. Show results: "AI Score: 6.8/10 - AI-like patterns detected"
3. Identify issues: "High AI vocabulary (9/10), no contractions (9.5/10)"
4. Rewrite following the rules above
5. Verify: Run analyzer on rewritten text
6. Present final version with before/after scores
