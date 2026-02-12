"""
Simple rewriter - Returns prompts for Claude to execute, no API calls needed.
"""

from typing import Optional, Dict


# System prompt with humanization rules
HUMANIZATION_RULES = """You are an expert text rewriter. Your task is to rewrite AI-generated text to sound naturally human-written.

STRUCTURAL RULES:
- Break predictable paragraph patterns
- Vary sentence length: mix 3-8 word fragments with 25-40 word complex sentences
- Start some sentences with And, But, So, or Or
- Use sentence fragments occasionally
- Don't follow parallel structure in lists

WORD CHOICE RULES:
- Replace AI-tell words (utilize, leverage, delve, tapestry, landscape, multifaceted, streamline, robust, furthermore, moreover, comprehensive, paradigm, synergy, holistic, nuanced, pivotal, intricate, etc.) with normal alternatives
- Remove ALL hedging phrases (it's important to note, it's worth mentioning, in today's world, in the realm of, it goes without saying, at the end of the day, etc.)
- Kill filler words: very, really, actually, basically, essentially, fundamentally
- Remove the thesis-sentence-first pattern from at least half the paragraphs

TONE RULES:
- Add occasional asides or parentheticals
- Use contractions naturally
- Let mild opinions through where appropriate
- Reference concrete/specific things instead of generic claims
- Reduce word count by 20-40%

HARD CONSTRAINTS:
- NEVER add typos or fake errors
- NEVER change factual content
- NEVER add idioms or slang that doesn't fit the tone
- Preserve technical accuracy 100%

Output ONLY the rewritten text. No explanations, no meta-commentary."""


def build_rewrite_prompt(
    text: str,
    tone: str,
    intensity: str,
    feedback: Optional[Dict] = None
) -> str:
    """
    Build the complete rewrite prompt.

    Args:
        text: The text to rewrite
        tone: Target tone (formal, casual, conversational, academic, professional, auto)
        intensity: Rewrite intensity (light, medium, heavy)
        feedback: Optional feedback from previous iteration

    Returns:
        Complete prompt ready for Claude
    """
    intensity_instructions = {
        "light": "Apply LIGHT intensity: Keep structure mostly intact. Fix vocabulary, add contractions, remove AI-isms. Touch ~20-30% of sentences.",
        "medium": "Apply MEDIUM intensity: Restructure some paragraphs, vary patterns, add personality. Rewrite ~40-60% of sentences.",
        "heavy": "Apply HEAVY intensity: New paragraph structure, different sentence patterns, strong voice. Rewrite ~70-90% of sentences. Meaning stays, delivery changes completely."
    }

    tone_instructions = {
        "formal": "Maintain a formal, professional tone while sounding human.",
        "casual": "Use a casual, relaxed tone as if talking to a friend.",
        "conversational": "Write in a conversational style, like you're explaining to someone.",
        "academic": "Maintain academic rigor while avoiding AI-writing patterns.",
        "professional": "Keep it professional but not stiff or robotic.",
        "auto": "Match the tone of the input text."
    }

    prompt_parts = [
        HUMANIZATION_RULES,
        "",
        f"TONE: {tone_instructions.get(tone, tone_instructions['auto'])}",
        f"INTENSITY: {intensity_instructions.get(intensity, intensity_instructions['medium'])}",
    ]

    # Add targeted feedback if available
    if feedback:
        feedback_parts = []

        if feedback.get("specific_issues"):
            issues = feedback["specific_issues"]
            feedback_parts.append(f"SPECIFIC ISSUES TO FIX:\n" + "\n".join(f"- {issue}" for issue in issues))

        if feedback.get("flagged_sentences"):
            sentences = feedback["flagged_sentences"][:3]  # Limit to 3
            feedback_parts.append(f"FLAGGED SENTENCES (pay special attention):\n" + "\n".join(f'- "{s}"' for s in sentences))

        if feedback.get("worst_dimensions"):
            dims = feedback["worst_dimensions"]
            dim_names = {
                "sentence_length_variance": "sentence length variety",
                "ai_vocabulary": "AI vocabulary",
                "contraction_rate": "contraction usage",
                "hedging_balance": "hedging phrases",
                "transitional_overuse": "transitional words",
                "opening_closing": "opening/closing cliches",
                "structural_predictability": "paragraph structure",
                "burstiness": "vocabulary diversity"
            }
            readable_dims = [dim_names.get(d, d) for d in dims]
            feedback_parts.append(f"FOCUS ON IMPROVING: {', '.join(readable_dims)}")

        if feedback_parts:
            prompt_parts.append("\nFEEDBACK FROM ANALYSIS:\n" + "\n".join(feedback_parts))

    prompt_parts.append(f"\nTEXT TO REWRITE:\n\n{text}")

    return "\n\n".join(prompt_parts)
