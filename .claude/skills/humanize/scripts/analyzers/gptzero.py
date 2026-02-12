"""
GPTZero analyzer - Uses GPTZero API for AI detection.
"""

import os
import requests
from typing import Optional
from . import AnalysisResult


def analyze(text: str, api_key: Optional[str] = None) -> AnalysisResult:
    """
    Analyze text using GPTZero API.

    Args:
        text: Text to analyze
        api_key: GPTZero API key (defaults to GPTZERO_API_KEY env var)

    Returns:
        AnalysisResult
    """
    # Get API key
    if api_key is None:
        api_key = os.environ.get("GPTZERO_API_KEY")
        if not api_key:
            raise ValueError("GPTZERO_API_KEY environment variable not set")

    # Call GPTZero API
    url = "https://api.gptzero.me/v2/predict/text"
    headers = {
        "x-api-key": api_key,
        "Content-Type": "application/json"
    }
    payload = {
        "document": text
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        # Return error result
        return AnalysisResult(
            overall_score=5.0,
            dimension_scores={},
            specific_issues=[f"GPTZero API error: {str(e)}"],
            flagged_sentences=[],
            top_3_worst=[],
            details={"error": str(e)}
        )

    # Extract scores
    # completely_generated_prob: probability text is completely AI-generated (0-1)
    # average_generated_prob: average probability across sentences (0-1)
    completely_generated_prob = data.get("documents", [{}])[0].get("completely_generated_prob", 0.5)
    average_generated_prob = data.get("documents", [{}])[0].get("average_generated_prob", 0.5)

    # Map to our 1-10 scale
    overall_score = completely_generated_prob * 10

    # Extract sentence-level data
    sentences = data.get("documents", [{}])[0].get("sentences", [])
    flagged_sentences = [
        s.get("sentence", "")
        for s in sentences
        if s.get("generated_prob", 0) > 0.7
    ][:5]  # Limit to 5

    # Generate specific issues
    specific_issues = []
    if completely_generated_prob > 0.7:
        specific_issues.append(f"High AI probability: {completely_generated_prob:.1%}")
    if len(flagged_sentences) > 0:
        specific_issues.append(f"{len(flagged_sentences)} sentences flagged as likely AI-generated")

    # Map to dimension scores (simplified)
    dimension_scores = {
        "sentence_length_variance": average_generated_prob * 10,
        "burstiness": average_generated_prob * 10,
        "ai_vocabulary": completely_generated_prob * 10,
        "structural_predictability": average_generated_prob * 10,
        "hedging_balance": average_generated_prob * 10,
        "contraction_rate": average_generated_prob * 10,
        "opening_closing": average_generated_prob * 10,
        "transitional_overuse": average_generated_prob * 10,
    }

    return AnalysisResult(
        overall_score=round(overall_score, 1),
        dimension_scores=dimension_scores,
        specific_issues=specific_issues,
        flagged_sentences=flagged_sentences,
        top_3_worst=["ai_vocabulary", "burstiness", "contraction_rate"],
        details={
            "completely_generated_prob": completely_generated_prob,
            "average_generated_prob": average_generated_prob,
            "raw_response": data
        }
    )
