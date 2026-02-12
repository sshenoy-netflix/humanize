#!/usr/bin/env python3
"""
Skill-optimized CLI for humanize tool.
Focuses on analysis with optional prompt generation for rewriting.
"""

import sys
import click
from typing import Optional
from .analyzers import heuristic
from .display import display_analyze_only, display_compare
from . import rewriter_simple


@click.command()
@click.argument('input_file', type=click.Path(exists=True), required=False)
@click.option('--prompt', '-p', is_flag=True, help='Generate rewrite prompt based on analysis')
@click.option('--compare', '-c', 'compare_file', type=click.Path(exists=True), help='Compare with rewritten file')
@click.option('--tone', type=click.Choice(['formal', 'casual', 'conversational', 'academic', 'professional', 'auto']), default='auto')
@click.option('--intensity', type=click.Choice(['light', 'medium', 'heavy']), default='medium')
def main(input_file, prompt, compare_file, tone, intensity):
    """
    Humanize AI-generated text.

    By default, analyzes text and shows AI detection scores.
    Use --prompt to get a rewriting prompt you can use with Claude.

    Examples:
        humanize input.txt                      # Analyze text
        humanize input.txt --prompt             # Get rewrite prompt
        humanize input.txt -c rewritten.txt     # Compare before/after
        cat file.txt | humanize --prompt        # From stdin with prompt
    """
    # Read input
    if not input_file and sys.stdin.isatty():
        click.echo(main.get_help(click.Context(main)))
        return

    if input_file:
        with open(input_file, 'r') as f:
            input_text = f.read()
    else:
        input_text = sys.stdin.read()

    if not input_text.strip():
        click.echo("Error: Input text is empty", err=True)
        sys.exit(1)

    # Analyze the text
    analysis = heuristic.analyze(input_text)

    # Compare mode
    if compare_file:
        with open(compare_file, 'r') as f:
            rewritten_text = f.read()

        rewritten_analysis = heuristic.analyze(rewritten_text)
        display_compare(input_text, rewritten_text, analysis, rewritten_analysis)
        return

    # Show analysis
    display_analyze_only(analysis)

    # If prompt mode, generate and show rewrite prompt
    if prompt:
        click.echo("\n" + "="*60)
        click.echo("REWRITE PROMPT")
        click.echo("="*60 + "\n")

        # Build feedback from analysis
        feedback = {
            "issues": analysis.specific_issues,
            "flagged_sentences": analysis.flagged_sentences,
            "worst_dimensions": analysis.top_3_worst,
            "specific_issues": analysis.specific_issues,
        }

        rewrite_prompt = rewriter_simple.build_rewrite_prompt(
            input_text,
            tone,
            intensity,
            feedback
        )

        click.echo(rewrite_prompt)
        click.echo("\n" + "="*60)
        click.echo("Copy the above prompt and ask Claude to rewrite your text.")
        click.echo("="*60)


if __name__ == '__main__':
    main()
