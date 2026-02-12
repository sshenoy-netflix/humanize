"""
Tests for heuristic analyzer.
"""

import pytest
from humanize.analyzers import heuristic


def test_sentence_length_variance():
    # Uniform sentences (AI-like)
    uniform_text = "This is a sentence. This is another one. Here is one more."
    score, details = heuristic.score_sentence_length_variance(uniform_text)
    assert score > 5, "Uniform sentences should score high (AI-like)"

    # Varied sentences (human-like)
    varied_text = "Short. This is a much longer sentence with many more words in it. Medium length here."
    score, details = heuristic.score_sentence_length_variance(varied_text)
    assert score < 6, "Varied sentences should score low (human-like)"


def test_ai_vocabulary():
    # Text with AI words
    ai_text = "We must leverage our robust capabilities to facilitate this multifaceted approach."
    score, details = heuristic.score_ai_vocabulary(ai_text)
    assert score > 5, "AI vocabulary should score high"
    assert len(details["ai_words_found"]) > 0

    # Clean text
    clean_text = "We should use our strong skills to help with this complex approach."
    score, details = heuristic.score_ai_vocabulary(clean_text)
    assert score <= 3.5, "Clean text should score low"


def test_contraction_rate():
    # No contractions (AI-like)
    no_contractions = "I am going to the store. I will not be long. It is not far."
    score, details = heuristic.score_contraction_rate(no_contractions)
    assert score > 7, "No contractions should score high (AI-like)"

    # With contractions (human-like)
    with_contractions = "I'm going to the store. I won't be long. It's not far."
    score, details = heuristic.score_contraction_rate(with_contractions)
    assert score < 3, "Contractions should score low (human-like)"


def test_hedging_phrases():
    # Text with hedging
    hedging_text = "It's important to note that in today's world, it goes without saying that we must consider all options."
    score, details = heuristic.score_hedging_phrases(hedging_text)
    assert score > 5, "Hedging phrases should score high"
    assert len(details["hedges_found"]) > 0

    # Clean text
    clean_text = "We should consider all options carefully."
    score, details = heuristic.score_hedging_phrases(clean_text)
    assert score <= 1, "Clean text should score low"


def test_analyze_with_fixtures():
    """Test full analysis with fixture files."""
    import os

    # Test AI-generated fixture
    fixture_path = os.path.join(os.path.dirname(__file__), 'fixtures', 'ai_generated.txt')
    if os.path.exists(fixture_path):
        with open(fixture_path) as f:
            ai_text = f.read()

        result = heuristic.analyze(ai_text)
        assert result.overall_score > 5, "AI-generated text should score high"
        assert len(result.specific_issues) > 0, "Should identify specific issues"

    # Test human-written fixture
    fixture_path = os.path.join(os.path.dirname(__file__), 'fixtures', 'human_written.txt')
    if os.path.exists(fixture_path):
        with open(fixture_path) as f:
            human_text = f.read()

        result = heuristic.analyze(human_text)
        assert result.overall_score < 5, "Human-written text should score low"
