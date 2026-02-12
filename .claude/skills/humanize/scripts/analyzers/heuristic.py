"""
Heuristic analyzer - Local statistical analysis for AI detection.
No external APIs required.
"""

import re
import statistics
from typing import List, Tuple
from ..wordlists import (
    AI_VOCABULARY,
    HEDGING_PHRASES,
    TRANSITIONAL_WORDS,
    OPENING_PATTERNS,
    EXPANDABLE_PATTERNS,
    CONTRACTION_PATTERNS,
)
from . import AnalysisResult


def split_sentences(text: str) -> List[str]:
    """Split text into sentences."""
    # Simple sentence splitting - can be improved with nltk if needed
    sentences = re.split(r'[.!?]+\s+', text)
    return [s.strip() for s in sentences if s.strip()]


def split_paragraphs(text: str) -> List[str]:
    """Split text into paragraphs."""
    paragraphs = re.split(r'\n\s*\n', text)
    return [p.strip() for p in paragraphs if p.strip()]


def count_words(text: str) -> int:
    """Count words in text."""
    return len(re.findall(r'\b\w+\b', text))


def score_sentence_length_variance(text: str) -> Tuple[float, dict]:
    """
    Calculate std dev of sentence lengths (in words).
    Score: std_dev < 3 → 9-10, std_dev 3-5 → 6-8, std_dev 5-8 → 3-5, std_dev > 8 → 1-2

    Returns: (score, details)
    """
    sentences = split_sentences(text)
    if len(sentences) < 2:
        return 5.0, {"std_dev": 0, "sentence_count": len(sentences)}

    lengths = [count_words(s) for s in sentences]
    std_dev = statistics.stdev(lengths)
    mean_length = statistics.mean(lengths)

    # Calculate score
    if std_dev < 3:
        score = 9.5
    elif std_dev < 5:
        score = 7.0
    elif std_dev < 8:
        score = 4.0
    else:
        score = 1.5

    return score, {
        "std_dev": round(std_dev, 2),
        "mean_length": round(mean_length, 2),
        "sentence_count": len(sentences),
        "lengths": lengths,
    }


def score_ai_vocabulary(text: str) -> Tuple[float, dict]:
    """
    Count AI-tell words per 100 words.
    Score: 0 hits → 1, 1-2 → 3-4, 3-5 → 5-7, 6+ → 8-10

    Returns: (score, details)
    """
    text_lower = text.lower()
    total_words = count_words(text)

    if total_words == 0:
        return 1.0, {"ai_words_found": {}, "count": 0, "per_100": 0}

    ai_words_found = {}
    for word in AI_VOCABULARY:
        count = len(re.findall(rf'\b{word}\b', text_lower))
        if count > 0:
            ai_words_found[word] = count

    total_ai_words = sum(ai_words_found.values())
    per_100 = (total_ai_words / total_words) * 100

    # Calculate score
    if total_ai_words == 0:
        score = 1.0
    elif total_ai_words <= 2:
        score = 3.5
    elif total_ai_words <= 5:
        score = 6.0
    else:
        score = 9.0

    return score, {
        "ai_words_found": ai_words_found,
        "count": total_ai_words,
        "per_100": round(per_100, 2),
    }


def score_contraction_rate(text: str) -> Tuple[float, dict]:
    """
    Find expandable phrases (do not, will not, is not, etc.) and contractions.
    Rate = contractions / (contractions + expandable)
    Score: rate > 0.7 → 1-2, 0.4-0.7 → 3-5, 0.1-0.4 → 6-8, < 0.1 → 9-10

    Returns: (score, details)
    """
    # Count contractions
    contraction_count = 0
    for pattern in CONTRACTION_PATTERNS:
        contraction_count += len(re.findall(pattern, text, re.IGNORECASE))

    # Count expandable phrases
    expandable_count = 0
    for pattern, _ in EXPANDABLE_PATTERNS:
        expandable_count += len(re.findall(pattern, text, re.IGNORECASE))

    total = contraction_count + expandable_count
    if total == 0:
        return 5.0, {
            "contractions": contraction_count,
            "expandable": expandable_count,
            "rate": 0,
        }

    rate = contraction_count / total

    # Calculate score
    if rate > 0.7:
        score = 1.5
    elif rate >= 0.4:
        score = 4.0
    elif rate >= 0.1:
        score = 7.0
    else:
        score = 9.5

    return score, {
        "contractions": contraction_count,
        "expandable": expandable_count,
        "rate": round(rate, 2),
    }


def score_hedging_phrases(text: str) -> Tuple[float, dict]:
    """
    Count hedging phrase occurrences per 100 words.
    Score: 0 → 1, 1 → 3-4, 2-3 → 5-7, 4+ → 8-10

    Returns: (score, details)
    """
    text_lower = text.lower()
    total_words = count_words(text)

    if total_words == 0:
        return 1.0, {"hedges_found": {}, "count": 0, "per_100": 0}

    hedges_found = {}
    for phrase in HEDGING_PHRASES:
        count = len(re.findall(re.escape(phrase), text_lower))
        if count > 0:
            hedges_found[phrase] = count

    total_hedges = sum(hedges_found.values())
    per_100 = (total_hedges / total_words) * 100

    # Calculate score
    if total_hedges == 0:
        score = 1.0
    elif total_hedges == 1:
        score = 3.5
    elif total_hedges <= 3:
        score = 6.0
    else:
        score = 9.0

    return score, {
        "hedges_found": hedges_found,
        "count": total_hedges,
        "per_100": round(per_100, 2),
    }


def score_transitional_overuse(text: str) -> Tuple[float, dict]:
    """
    Count "Furthermore"/"Moreover"/"Additionally"/"In addition" per paragraph.
    Score: 0 → 1, avg < 0.5 → 3-4, avg 0.5-1 → 5-7, avg > 1 → 8-10

    Returns: (score, details)
    """
    paragraphs = split_paragraphs(text)
    if len(paragraphs) == 0:
        return 1.0, {"count": 0, "avg_per_paragraph": 0, "paragraph_count": 0}

    text_lower = text.lower()
    total_count = 0

    for word in TRANSITIONAL_WORDS:
        total_count += len(re.findall(rf'\b{word}\b', text_lower))

    avg_per_para = total_count / len(paragraphs)

    # Calculate score
    if total_count == 0:
        score = 1.0
    elif avg_per_para < 0.5:
        score = 3.5
    elif avg_per_para <= 1.0:
        score = 6.0
    else:
        score = 9.0

    return score, {
        "count": total_count,
        "avg_per_paragraph": round(avg_per_para, 2),
        "paragraph_count": len(paragraphs),
    }


def score_opening_closing(text: str) -> Tuple[float, dict]:
    """
    Check if text starts with "In today's" / "In the" / "In an era" patterns.
    Check if last paragraph restates first paragraph's thesis.

    Returns: (score, details)
    """
    score = 1.0
    issues = []

    # Check opening patterns
    text_start = text[:100].lower()
    for pattern in OPENING_PATTERNS:
        if re.search(pattern, text_start, re.IGNORECASE):
            score += 4.0
            issues.append("cliche_opening")
            break

    # Check for neat summary closing (simplified heuristic)
    paragraphs = split_paragraphs(text)
    if len(paragraphs) >= 2:
        last_para = paragraphs[-1].lower()
        # Check for summary words in last paragraph
        summary_words = ["in conclusion", "in summary", "to summarize", "overall", "ultimately"]
        if any(word in last_para for word in summary_words):
            score += 3.0
            issues.append("summary_closing")

    # Cap at 10
    score = min(score, 10.0)

    return score, {
        "issues": issues,
        "has_cliche_opening": "cliche_opening" in issues,
        "has_summary_closing": "summary_closing" in issues,
    }


def score_structural_predictability(text: str) -> Tuple[float, dict]:
    """
    Analyze if paragraphs follow predictable topic-sentence-first structure.
    This is a simplified heuristic.

    Returns: (score, details)
    """
    paragraphs = split_paragraphs(text)
    if len(paragraphs) < 2:
        return 5.0, {"paragraph_count": len(paragraphs)}

    # Count paragraphs that start with declarative/topic-sentence patterns
    predictable_count = 0

    for para in paragraphs:
        sentences = split_sentences(para)
        if len(sentences) == 0:
            continue

        first_sentence = sentences[0]
        # Simple heuristic: check if first sentence is significantly longer than others
        # (topic sentences tend to be more substantial)
        first_len = count_words(first_sentence)
        if len(sentences) > 1:
            avg_rest = statistics.mean([count_words(s) for s in sentences[1:]])
            if first_len > avg_rest * 1.2:
                predictable_count += 1

    ratio = predictable_count / len(paragraphs)

    # Score based on ratio
    if ratio < 0.3:
        score = 2.0
    elif ratio < 0.6:
        score = 5.0
    else:
        score = 8.0

    return score, {
        "predictable_count": predictable_count,
        "total_paragraphs": len(paragraphs),
        "ratio": round(ratio, 2),
    }


def score_burstiness(text: str) -> Tuple[float, dict]:
    """
    Measure vocabulary diversity and predictability.
    Higher diversity = more human (lower score).

    Returns: (score, details)
    """
    words = re.findall(r'\b\w+\b', text.lower())
    if len(words) < 10:
        return 5.0, {"unique_words": 0, "total_words": len(words), "diversity": 0}

    unique_words = len(set(words))
    diversity = unique_words / len(words)

    # Higher diversity = more human
    if diversity > 0.7:
        score = 2.0
    elif diversity > 0.5:
        score = 4.0
    elif diversity > 0.3:
        score = 6.0
    else:
        score = 8.0

    return score, {
        "unique_words": unique_words,
        "total_words": len(words),
        "diversity": round(diversity, 2),
    }


def analyze(text: str) -> AnalysisResult:
    """
    Run all heuristic analyses and return comprehensive result.
    """
    # Run all scoring functions
    sentence_var_score, sentence_var_details = score_sentence_length_variance(text)
    burstiness_score, burstiness_details = score_burstiness(text)
    ai_vocab_score, ai_vocab_details = score_ai_vocabulary(text)
    structural_score, structural_details = score_structural_predictability(text)
    hedging_score, hedging_details = score_hedging_phrases(text)
    contraction_score, contraction_details = score_contraction_rate(text)
    opening_score, opening_details = score_opening_closing(text)
    transitional_score, transitional_details = score_transitional_overuse(text)

    # Build dimension scores
    dimension_scores = {
        "sentence_length_variance": sentence_var_score,
        "burstiness": burstiness_score,
        "ai_vocabulary": ai_vocab_score,
        "structural_predictability": structural_score,
        "hedging_balance": hedging_score,
        "contraction_rate": contraction_score,
        "opening_closing": opening_score,
        "transitional_overuse": transitional_score,
    }

    # Calculate weighted overall score
    # Weights based on importance (can be tuned)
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

    overall_score = sum(dimension_scores[dim] * weights[dim] for dim in dimension_scores)

    # Find top 3 worst dimensions
    sorted_dims = sorted(dimension_scores.items(), key=lambda x: x[1], reverse=True)
    top_3_worst = [dim[0] for dim in sorted_dims[:3]]

    # Generate specific issues
    specific_issues = []

    if ai_vocab_score >= 6:
        ai_words = ai_vocab_details["ai_words_found"]
        if ai_words:
            word_list = ", ".join([f'"{w}" ({c}x)' for w, c in list(ai_words.items())[:3]])
            specific_issues.append(f"High AI vocabulary usage: {word_list}")

    if hedging_score >= 6:
        hedges = hedging_details["hedges_found"]
        if hedges:
            hedge_list = ", ".join([f'"{h}"' for h in list(hedges.keys())[:2]])
            specific_issues.append(f"Excessive hedging phrases: {hedge_list}")

    if contraction_score >= 7:
        rate = contraction_details["rate"]
        specific_issues.append(f"Low contraction rate ({rate:.0%}), sounds too formal")

    if sentence_var_score >= 7:
        std_dev = sentence_var_details["std_dev"]
        specific_issues.append(f"Uniform sentence lengths (std dev: {std_dev:.1f})")

    if transitional_score >= 6:
        count = transitional_details["count"]
        specific_issues.append(f"Overuse of transitional words ({count} instances)")

    # Flag sentences with issues
    flagged_sentences = []
    sentences = split_sentences(text)

    for sentence in sentences:
        sentence_lower = sentence.lower()
        # Flag if sentence contains AI vocabulary
        if any(re.search(rf'\b{word}\b', sentence_lower) for word in AI_VOCABULARY):
            flagged_sentences.append(sentence)
        # Flag if sentence contains hedging
        elif any(phrase in sentence_lower for phrase in HEDGING_PHRASES):
            flagged_sentences.append(sentence)

    # Limit flagged sentences to top 5
    flagged_sentences = flagged_sentences[:5]

    return AnalysisResult(
        overall_score=round(overall_score, 1),
        dimension_scores=dimension_scores,
        specific_issues=specific_issues,
        flagged_sentences=flagged_sentences,
        top_3_worst=top_3_worst,
        details={
            "sentence_variance": sentence_var_details,
            "burstiness": burstiness_details,
            "ai_vocabulary": ai_vocab_details,
            "structural": structural_details,
            "hedging": hedging_details,
            "contractions": contraction_details,
            "opening_closing": opening_details,
            "transitional": transitional_details,
        }
    )
