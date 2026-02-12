"""
Feedback loop orchestration - Iteratively improve text until threshold is met.
"""

from typing import Optional, Tuple, List, Callable
from dataclasses import dataclass
from .analyzers import AnalysisResult
from .analyzers import heuristic, self_critique, gptzero, combined
from . import rewriter


@dataclass
class HumanizationResult:
    """Result of the humanization process."""
    final_text: str
    iterations: int
    final_analysis: AnalysisResult
    iteration_history: List[dict]
    reached_threshold: bool


def get_analyzer(method: str) -> Callable:
    """Get analyzer function by method name."""
    analyzers = {
        "heuristic": heuristic.analyze,
        "self-critique": self_critique.analyze,
        "self_critique": self_critique.analyze,
        "gptzero": gptzero.analyze,
        "combined": combined.analyze,
    }

    if method not in analyzers:
        raise ValueError(f"Unknown analyzer method: {method}. Choose from: {list(analyzers.keys())}")

    return analyzers[method]


def humanize_with_feedback(
    text: str,
    tone: str = "auto",
    intensity: str = "medium",
    analyzer_method: str = "combined",
    threshold: float = 3.5,
    max_iterations: int = 3,
    model: str = "claude-sonnet-4-20250514",
    anthropic_api_key: Optional[str] = None,
    gptzero_api_key: Optional[str] = None,
    verbose: bool = False,
    on_iteration: Optional[Callable] = None
) -> HumanizationResult:
    """
    Humanize text with feedback loop.

    Args:
        text: Input text to humanize
        tone: Target tone (formal, casual, conversational, academic, professional, auto)
        intensity: Rewrite intensity (light, medium, heavy)
        analyzer_method: Analysis method (heuristic, self-critique, combined, gptzero)
        threshold: Target AI score (1-10 scale, lower = more human)
        max_iterations: Max rewrite-analyze cycles
        model: Anthropic model for rewriting
        anthropic_api_key: API key for Anthropic
        gptzero_api_key: API key for GPTZero
        verbose: Print progress
        on_iteration: Optional callback called after each iteration

    Returns:
        HumanizationResult
    """
    current_text = text
    iteration_history = []
    analyzer_func = get_analyzer(analyzer_method)

    for iteration in range(max_iterations):
        # Step 1: Analyze current text
        if verbose:
            print(f"\n=== Iteration {iteration + 1} ===")
            print("Analyzing text...")

        # Call analyzer with appropriate arguments
        if analyzer_method == "gptzero":
            analysis = analyzer_func(current_text, api_key=gptzero_api_key)
        elif analyzer_method in ["self-critique", "self_critique"]:
            analysis = analyzer_func(current_text, api_key=anthropic_api_key)
        elif analyzer_method == "combined":
            analysis = analyzer_func(current_text, anthropic_api_key=anthropic_api_key)
        else:  # heuristic
            analysis = analyzer_func(current_text)

        # Record iteration
        iteration_data = {
            "iteration": iteration + 1,
            "score": analysis.overall_score,
            "dimension_scores": analysis.dimension_scores,
            "specific_issues": analysis.specific_issues,
            "flagged_count": len(analysis.flagged_sentences),
            "text": current_text,
        }
        iteration_history.append(iteration_data)

        if verbose:
            print(f"AI Score: {analysis.overall_score}/10")
            if analysis.top_3_worst:
                worst_str = ", ".join([f"{dim} ({analysis.dimension_scores.get(dim, 0):.1f})" for dim in analysis.top_3_worst])
                print(f"Worst: {worst_str}")
            if analysis.flagged_sentences:
                print(f"Flagged: {len(analysis.flagged_sentences)} sentences")

        # Call iteration callback if provided
        if on_iteration:
            on_iteration(iteration + 1, analysis, current_text)

        # Check if we've reached threshold
        if analysis.overall_score <= threshold:
            if verbose:
                print(f"✓ Below threshold ({threshold})")
                print(f"Done in {iteration + 1} iteration(s).")

            return HumanizationResult(
                final_text=current_text,
                iterations=iteration + 1,
                final_analysis=analysis,
                iteration_history=iteration_history,
                reached_threshold=True
            )

        # Step 2: Build targeted feedback
        feedback = {
            "issues": analysis.specific_issues,
            "flagged_sentences": analysis.flagged_sentences,
            "worst_dimensions": analysis.top_3_worst,
            "specific_issues": analysis.specific_issues,
        }

        # Step 3: Rewrite with feedback context
        if verbose:
            print("Rewriting with targeted feedback...")

        current_text = rewriter.humanize_text(
            current_text,
            tone=tone,
            intensity=intensity,
            feedback=feedback,
            model=model,
            api_key=anthropic_api_key
        )

    # Hit max iterations - do one final analysis
    if verbose:
        print(f"\n=== Final Analysis ===")
        print("Analyzing final text...")

    # Final analysis
    if analyzer_method == "gptzero":
        final_analysis = analyzer_func(current_text, api_key=gptzero_api_key)
    elif analyzer_method in ["self-critique", "self_critique"]:
        final_analysis = analyzer_func(current_text, api_key=anthropic_api_key)
    elif analyzer_method == "combined":
        final_analysis = analyzer_func(current_text, anthropic_api_key=anthropic_api_key)
    else:  # heuristic
        final_analysis = analyzer_func(current_text)

    if verbose:
        print(f"AI Score: {final_analysis.overall_score}/10")
        if final_analysis.overall_score > threshold:
            print(f"⚠ Did not reach threshold ({threshold}) after {max_iterations} iterations")
        else:
            print(f"✓ Below threshold ({threshold})")
        print(f"Completed {max_iterations} iteration(s).")

    return HumanizationResult(
        final_text=current_text,
        iterations=max_iterations,
        final_analysis=final_analysis,
        iteration_history=iteration_history,
        reached_threshold=final_analysis.overall_score <= threshold
    )
