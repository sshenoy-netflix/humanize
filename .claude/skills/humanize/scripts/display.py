"""
Display module - Formatting output for different modes.
"""

from typing import Dict
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from .analyzers import AnalysisResult


console = Console()


def format_dimension_name(dim: str) -> str:
    """Convert dimension key to readable name."""
    names = {
        "sentence_length_variance": "Sentence Variance",
        "burstiness": "Burstiness",
        "ai_vocabulary": "AI Vocabulary",
        "structural_predictability": "Structural Predictability",
        "hedging_balance": "Hedging Balance",
        "contraction_rate": "Contraction Rate",
        "opening_closing": "Opening/Closing",
        "transitional_overuse": "Transitional Overuse"
    }
    return names.get(dim, dim)


def display_analyze_only(analysis: AnalysisResult) -> None:
    """Display analysis results in analyze-only mode."""
    # Header
    console.print(f"\n[bold]AI Score: {analysis.overall_score}/10[/bold]")

    # Dimension scores
    console.print("\n[bold]Dimension Scores:[/bold]")
    sorted_dims = sorted(
        analysis.dimension_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    for dim, score in sorted_dims:
        is_worst = dim in analysis.top_3_worst
        marker = " ← worst" if is_worst else ""
        color = "red" if score >= 7 else "yellow" if score >= 5 else "green"
        console.print(f"  {format_dimension_name(dim):30} [{color}]{score:.1f}/10[/{color}]{marker}")

    # Specific issues
    if analysis.specific_issues:
        console.print("\n[bold]Issues Found:[/bold]")
        for issue in analysis.specific_issues:
            console.print(f"  • {issue}")

    # Details from heuristic analysis
    if "ai_vocabulary" in analysis.details:
        ai_vocab_details = analysis.details["ai_vocabulary"]
        if ai_vocab_details.get("ai_words_found"):
            console.print("\n[bold]AI-tell words found:[/bold]")
            words = ai_vocab_details["ai_words_found"]
            word_list = [f'"{word}" ({count}x)' for word, count in words.items()]
            console.print(f"  {', '.join(word_list)}")

    if "hedging" in analysis.details:
        hedging_details = analysis.details["hedging"]
        if hedging_details.get("hedges_found"):
            console.print("\n[bold]Hedging phrases found:[/bold]")
            hedges = hedging_details["hedges_found"]
            hedge_list = [f'"{phrase}" ({count}x)' for phrase, count in hedges.items()]
            console.print(f"  {', '.join(hedge_list)}")

    if "contractions" in analysis.details:
        contraction_details = analysis.details["contractions"]
        console.print(f"\n[bold]Contractions:[/bold] {contraction_details['contractions']} found, {contraction_details['expandable']} opportunities")

    # Flagged sentences
    if analysis.flagged_sentences:
        console.print("\n[bold]Flagged Sentences:[/bold]")
        for i, sentence in enumerate(analysis.flagged_sentences, 1):
            # Truncate long sentences
            display_sentence = sentence if len(sentence) <= 100 else sentence[:97] + "..."
            console.print(f"  {i}. \"{display_sentence}\"")

    console.print()


def display_compare(
    original_text: str,
    final_text: str,
    original_analysis: AnalysisResult,
    final_analysis: AnalysisResult
) -> None:
    """Display before/after comparison."""
    # Scores
    console.print(f"\n[bold red]BEFORE (score: {original_analysis.overall_score})[/bold red]")
    preview = original_text[:200]
    if len(original_text) > 200:
        preview += "..."
    console.print(Panel(preview, border_style="red"))

    console.print(f"\n[bold green]AFTER (score: {final_analysis.overall_score})[/bold green]")
    preview = final_text[:200]
    if len(final_text) > 200:
        preview += "..."
    console.print(Panel(preview, border_style="green"))

    # Dimension comparison table
    console.print("\n[bold]Dimension Comparison:[/bold]")
    table = Table(show_header=True)
    table.add_column("Dimension", style="cyan")
    table.add_column("Before", justify="right")
    table.add_column("After", justify="right")
    table.add_column("Change", justify="right")

    all_dims = set(original_analysis.dimension_scores.keys()) | set(final_analysis.dimension_scores.keys())

    for dim in sorted(all_dims):
        before_score = original_analysis.dimension_scores.get(dim, 0)
        after_score = final_analysis.dimension_scores.get(dim, 0)
        change = after_score - before_score

        # Color coding
        before_color = "red" if before_score >= 7 else "yellow" if before_score >= 5 else "green"
        after_color = "red" if after_score >= 7 else "yellow" if after_score >= 5 else "green"
        change_color = "green" if change < 0 else "red" if change > 0 else "white"

        change_str = f"{change:+.1f}" if change != 0 else "—"

        table.add_row(
            format_dimension_name(dim),
            f"[{before_color}]{before_score:.1f}[/{before_color}]",
            f"[{after_color}]{after_score:.1f}[/{after_color}]",
            f"[{change_color}]{change_str}[/{change_color}]"
        )

    console.print(table)
    console.print()


def display_verbose_iteration(
    iteration: int,
    analysis: AnalysisResult,
    threshold: float
) -> None:
    """Display verbose iteration info."""
    console.print(f"\n[bold]=== Iteration {iteration} ===[/bold]")
    console.print(f"AI Score: {analysis.overall_score}/10")

    if analysis.top_3_worst:
        worst_parts = []
        for dim in analysis.top_3_worst:
            score = analysis.dimension_scores.get(dim, 0)
            worst_parts.append(f"{format_dimension_name(dim).lower()} ({score:.1f})")
        console.print(f"Worst: {', '.join(worst_parts)}")

    if analysis.flagged_sentences:
        console.print(f"Flagged: {len(analysis.flagged_sentences)} sentences")

    if analysis.overall_score <= threshold:
        console.print(f"[green]✓ Below threshold ({threshold})[/green]")
    else:
        console.print("Rewriting with targeted feedback...")


def display_final_summary(
    iterations: int,
    final_score: float,
    threshold: float,
    reached_threshold: bool
) -> None:
    """Display final summary."""
    if reached_threshold:
        console.print(f"\n[green]✓ Reached threshold ({threshold}) in {iterations} iteration(s)[/green]")
        console.print(f"[green]Final AI Score: {final_score}/10[/green]")
    else:
        console.print(f"\n[yellow]⚠ Did not reach threshold ({threshold}) after {iterations} iterations[/yellow]")
        console.print(f"[yellow]Final AI Score: {final_score}/10[/yellow]")
        console.print("[dim]Consider increasing max iterations or raising threshold[/dim]")
