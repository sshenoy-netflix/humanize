"""
Combined analyzer - Runs multiple analyzers and combines results.
"""

from typing import Optional
from . import AnalysisResult
from . import heuristic, self_critique


def analyze(
    text: str,
    anthropic_api_key: Optional[str] = None,
    model: str = "claude-haiku-4-20250514"
) -> AnalysisResult:
    """
    Run both heuristic and self-critique analyzers, combine results.

    Strategy:
    1. Run heuristic analyzer first (fast, deterministic)
    2. Run self-critique analyzer (slower, but catches nuances)
    3. Average the scores with slight weight towards heuristic (more reliable)

    Args:
        text: Text to analyze
        anthropic_api_key: API key for self-critique
        model: Model to use for self-critique

    Returns:
        Combined AnalysisResult
    """
    # Run both analyzers
    heuristic_result = heuristic.analyze(text)
    self_critique_result = self_critique.analyze(text, model=model, api_key=anthropic_api_key)

    # Combine dimension scores (60% heuristic, 40% self-critique)
    combined_scores = {}
    for dim in heuristic_result.dimension_scores:
        h_score = heuristic_result.dimension_scores.get(dim, 5.0)
        s_score = self_critique_result.dimension_scores.get(dim, 5.0)
        combined_scores[dim] = round(h_score * 0.6 + s_score * 0.4, 1)

    # Calculate overall score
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
    overall_score = sum(combined_scores[dim] * weights[dim] for dim in combined_scores)

    # Find top 3 worst dimensions
    sorted_dims = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
    top_3_worst = [dim[0] for dim in sorted_dims[:3]]

    # Combine specific issues (unique only)
    specific_issues = list(set(
        heuristic_result.specific_issues + self_critique_result.specific_issues
    ))

    # Combine flagged sentences (unique only, limit to 5)
    flagged_sentences = list(set(
        heuristic_result.flagged_sentences + self_critique_result.flagged_sentences
    ))[:5]

    return AnalysisResult(
        overall_score=round(overall_score, 1),
        dimension_scores=combined_scores,
        specific_issues=specific_issues,
        flagged_sentences=flagged_sentences,
        top_3_worst=top_3_worst,
        details={
            "heuristic": heuristic_result.details,
            "self_critique": self_critique_result.details,
            "method": "combined (60% heuristic, 40% self-critique)"
        }
    )
