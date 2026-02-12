"""Analyzers for detecting AI-generated text patterns."""

from dataclasses import dataclass
from typing import List, Dict


@dataclass
class AnalysisResult:
    """Result of analyzing text for AI patterns."""
    overall_score: float
    dimension_scores: Dict[str, float]
    specific_issues: List[str]
    flagged_sentences: List[str]
    top_3_worst: List[str]
    details: Dict[str, any]
