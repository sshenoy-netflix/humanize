"""
Self-critique analyzer - Uses Claude to analyze text for AI patterns.
"""

import os
import json
from typing import Optional
from anthropic import Anthropic
from . import AnalysisResult


ANALYSIS_SYSTEM_PROMPT = """You are an expert at detecting AI-generated text patterns. Analyze the given text and score it on multiple dimensions to determine how AI-like it appears.

Score each dimension from 1-10 where:
- 1-2 = Very human-like
- 3-5 = Somewhat human-like
- 6-8 = Somewhat AI-like
- 9-10 = Very AI-like

DIMENSIONS TO SCORE:

1. sentence_length_variance: Are sentence lengths varied (human) or uniform (AI)?
2. burstiness: Is vocabulary diverse and unpredictable (human) or repetitive (AI)?
3. ai_vocabulary: Presence of AI-tell words like "leverage", "delve", "tapestry", "landscape", "multifaceted", "robust", "furthermore", "comprehensive", "paradigm"
4. structural_predictability: Do paragraphs follow predictable topic-sentence-first patterns?
5. hedging_balance: Excessive use of hedging phrases like "it's important to note", "in today's world", "it goes without saying"?
6. contraction_rate: Natural use of contractions (human) vs. no contractions (AI)?
7. opening_closing: Cliche openings ("In today's...") or neat summary closings?
8. transitional_overuse: Overuse of "Furthermore", "Moreover", "Additionally"?

Also identify:
- Top 3 worst scoring dimensions
- Specific issues (concrete examples from the text)
- Flagged sentences (sentences that are particularly AI-like)

Return your analysis as JSON in this exact format:
{
  "dimension_scores": {
    "sentence_length_variance": 7.0,
    "burstiness": 6.0,
    "ai_vocabulary": 9.0,
    "structural_predictability": 7.0,
    "hedging_balance": 8.0,
    "contraction_rate": 8.0,
    "opening_closing": 9.0,
    "transitional_overuse": 4.0
  },
  "top_3_worst": ["opening_closing", "ai_vocabulary", "hedging_balance"],
  "specific_issues": [
    "Opens with cliche 'In today's rapidly evolving...'",
    "Heavy use of AI vocabulary: 'leverage', 'multifaceted', 'robust'",
    "No contractions used throughout"
  ],
  "flagged_sentences": [
    "In today's rapidly evolving digital landscape, it's important to note...",
    "This multifaceted approach leverages the robust capabilities..."
  ]
}

Output ONLY valid JSON, nothing else."""


def analyze(text: str, model: str = "claude-haiku-4-20250514", api_key: Optional[str] = None) -> AnalysisResult:
    """
    Analyze text using Claude's self-critique.

    Args:
        text: Text to analyze
        model: Anthropic model to use (default: Haiku for speed/cost)
        api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)

    Returns:
        AnalysisResult
    """
    # Get API key
    if api_key is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")

    # Initialize client
    client = Anthropic(api_key=api_key)

    # Call API
    message = client.messages.create(
        model=model,
        max_tokens=4096,
        system=ANALYSIS_SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": f"Analyze this text:\n\n{text}"}
        ]
    )

    # Parse JSON response
    response_text = message.content[0].text.strip()

    # Handle potential markdown code blocks
    if response_text.startswith("```"):
        # Extract JSON from markdown code block
        lines = response_text.split("\n")
        response_text = "\n".join(lines[1:-1])  # Remove first and last lines

    try:
        analysis_data = json.loads(response_text)
    except json.JSONDecodeError as e:
        # Fallback: return neutral scores
        return AnalysisResult(
            overall_score=5.0,
            dimension_scores={
                "sentence_length_variance": 5.0,
                "burstiness": 5.0,
                "ai_vocabulary": 5.0,
                "structural_predictability": 5.0,
                "hedging_balance": 5.0,
                "contraction_rate": 5.0,
                "opening_closing": 5.0,
                "transitional_overuse": 5.0,
            },
            specific_issues=[f"Error parsing analysis: {str(e)}"],
            flagged_sentences=[],
            top_3_worst=["ai_vocabulary", "contraction_rate", "hedging_balance"],
            details={"error": str(e), "raw_response": response_text}
        )

    # Extract data
    dimension_scores = analysis_data.get("dimension_scores", {})
    top_3_worst = analysis_data.get("top_3_worst", [])
    specific_issues = analysis_data.get("specific_issues", [])
    flagged_sentences = analysis_data.get("flagged_sentences", [])

    # Calculate weighted overall score
    weights = {
        "sentence_length_variance": 0.15,
        "burstiness": 0.10,
        "ai_vocabulary": 0.20,
        "structural_predictability": 0.10,
        "hedging_balance": 0.15,
        "contraction_rate": 0.15,
        "opening_closing": 0.10,
        "transitional_overuse": 0.05,
    }

    overall_score = sum(dimension_scores.get(dim, 5.0) * weights[dim] for dim in weights)

    return AnalysisResult(
        overall_score=round(overall_score, 1),
        dimension_scores=dimension_scores,
        specific_issues=specific_issues,
        flagged_sentences=flagged_sentences,
        top_3_worst=top_3_worst,
        details={"model": model, "raw_analysis": analysis_data}
    )
