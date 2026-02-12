#!/usr/bin/env python3
"""
CLI interface for humanize tool.
"""

import sys
import click
from typing import Optional
from .feedback import humanize_with_feedback, get_analyzer
from .display import (
    display_analyze_only,
    display_compare,
    display_verbose_iteration,
    display_final_summary
)


@click.command()
@click.argument('input_file', type=click.Path(exists=True), required=False)
@click.option(
    '--tone',
    type=click.Choice(['formal', 'casual', 'conversational', 'academic', 'professional', 'auto']),
    default='auto',
    help='Target tone for rewritten text'
)
@click.option(
    '--intensity',
    type=click.Choice(['light', 'medium', 'heavy']),
    default='medium',
    help='Rewrite intensity level'
)
@click.option(
    '--analyzer',
    type=click.Choice(['self-critique', 'heuristic', 'combined', 'gptzero']),
    default='combined',
    help='Analysis method to use'
)
@click.option(
    '--threshold',
    type=float,
    default=3.5,
    help='Target AI score (1-10 scale, lower = more human)'
)
@click.option(
    '--max-iterations',
    type=int,
    default=3,
    help='Maximum rewrite-analyze cycles'
)
@click.option(
    '--output',
    type=click.Path(),
    help='Output file path (default: stdout)'
)
@click.option(
    '--verbose',
    is_flag=True,
    help='Print scores and feedback at each iteration'
)
@click.option(
    '--analyze-only',
    is_flag=True,
    help='Just score the input, don\'t rewrite'
)
@click.option(
    '--compare',
    is_flag=True,
    help='Print before/after with scores side by side'
)
@click.option(
    '--model',
    default='claude-sonnet-4-20250514',
    help='Anthropic model for rewriting'
)
@click.option(
    '--gptzero-key',
    envvar='GPTZERO_API_KEY',
    help='GPTZero API key (or set GPTZERO_API_KEY env var)'
)
def main(
    input_file: Optional[str],
    tone: str,
    intensity: str,
    analyzer: str,
    threshold: float,
    max_iterations: int,
    output: Optional[str],
    verbose: bool,
    analyze_only: bool,
    compare: bool,
    model: str,
    gptzero_key: Optional[str]
):
    """
    Humanize AI-generated text using iterative rewriting and analysis.

    INPUT_FILE: Path to input text file (or read from stdin if not provided)
    """
    # Read input
    if input_file:
        with open(input_file, 'r') as f:
            input_text = f.read()
    else:
        # Read from stdin
        if sys.stdin.isatty():
            click.echo("Error: No input file provided and stdin is empty", err=True)
            click.echo("Usage: humanize <file> or cat <file> | humanize", err=True)
            sys.exit(1)
        input_text = sys.stdin.read()

    if not input_text.strip():
        click.echo("Error: Input text is empty", err=True)
        sys.exit(1)

    # Get analyzer function
    try:
        analyzer_func = get_analyzer(analyzer)
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    # Analyze-only mode
    if analyze_only:
        try:
            if analyzer == "gptzero":
                analysis = analyzer_func(input_text, api_key=gptzero_key)
            elif analyzer == "self-critique":
                analysis = analyzer_func(input_text)
            elif analyzer == "combined":
                analysis = analyzer_func(input_text)
            else:  # heuristic
                analysis = analyzer_func(input_text)

            display_analyze_only(analysis)
            sys.exit(0)
        except Exception as e:
            click.echo(f"Error during analysis: {e}", err=True)
            sys.exit(1)

    # Run humanization with feedback loop
    try:
        result = humanize_with_feedback(
            text=input_text,
            tone=tone,
            intensity=intensity,
            analyzer_method=analyzer,
            threshold=threshold,
            max_iterations=max_iterations,
            model=model,
            gptzero_api_key=gptzero_key,
            verbose=verbose
        )
    except Exception as e:
        click.echo(f"Error during humanization: {e}", err=True)
        import traceback
        if verbose:
            traceback.print_exc()
        sys.exit(1)

    # Compare mode
    if compare:
        # Run analysis on original
        if analyzer == "gptzero":
            original_analysis = analyzer_func(input_text, api_key=gptzero_key)
        elif analyzer == "self-critique":
            original_analysis = analyzer_func(input_text)
        elif analyzer == "combined":
            original_analysis = analyzer_func(input_text)
        else:  # heuristic
            original_analysis = analyzer_func(input_text)

        display_compare(
            input_text,
            result.final_text,
            original_analysis,
            result.final_analysis
        )

    # Display final summary if verbose
    if verbose and not compare:
        display_final_summary(
            result.iterations,
            result.final_analysis.overall_score,
            threshold,
            result.reached_threshold
        )

    # Output final text
    if output:
        with open(output, 'w') as f:
            f.write(result.final_text)
        if verbose:
            click.echo(f"\n✓ Output written to: {output}")
    else:
        # Only print text to stdout if not in verbose or compare mode
        # (those modes already print their own output)
        if not (verbose or compare):
            click.echo(result.final_text)
        else:
            # In verbose/compare mode, add a separator before the final text
            click.echo("\n" + "="*60)
            click.echo("FINAL TEXT:")
            click.echo("="*60 + "\n")
            click.echo(result.final_text)


if __name__ == '__main__':
    main()
