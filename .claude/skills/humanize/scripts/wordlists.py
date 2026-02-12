"""
Word lists and patterns for detecting AI-generated text.
"""

AI_VOCABULARY = [
    "utilize", "facilitate", "leverage", "delve", "tapestry",
    "landscape", "multifaceted", "streamline", "robust", "furthermore",
    "moreover", "additionally", "comprehensive", "encompasses", "paradigm",
    "synergy", "holistic", "nuanced", "pivotal", "intricate",
    "aforementioned", "commendable", "noteworthy", "paramount",
    "indispensable", "underscores", "underpin", "realm",
    "beacon", "bustling", "testament", "embark", "foray",
    "spearhead", "cutting-edge", "game-changer",
]

HEDGING_PHRASES = [
    "it's important to note",
    "it's worth mentioning",
    "in today's world",
    "in today's rapidly",
    "in the realm of",
    "it is essential to",
    "one must consider",
    "it goes without saying",
    "needless to say",
    "at the end of the day",
    "when it comes to",
    "plays a crucial role",
    "serves as a",
    "it should be noted",
]

TRANSITIONAL_WORDS = [
    "furthermore",
    "moreover",
    "additionally",
    "in addition",
]

OPENING_PATTERNS = [
    r"^in today's\s",
    r"^in the\s+(\w+\s+)?era\s",
    r"^in an era\s",
    r"^in the realm of\s",
]

# Expandable phrases for contraction detection
EXPANDABLE_PATTERNS = [
    (r"\b(do not|does not|did not)\b", "don't|doesn't|didn't"),
    (r"\b(will not|would not|should not|could not)\b", "won't|wouldn't|shouldn't|couldn't"),
    (r"\b(is not|are not|was not|were not)\b", "isn't|aren't|wasn't|weren't"),
    (r"\b(has not|have not|had not)\b", "hasn't|haven't|hadn't"),
    (r"\b(can not|cannot)\b", "can't"),
    (r"\b(I am|you are|we are|they are|he is|she is|it is)\b", "I'm|you're|we're|they're|he's|she's|it's"),
    (r"\b(I will|you will|we will|they will|he will|she will|it will)\b", "I'll|you'll|we'll|they'll|he'll|she'll|it'll"),
    (r"\b(I would|you would|we would|they would|he would|she would|it would)\b", "I'd|you'd|we'd|they'd|he'd|she'd|it'd"),
]

CONTRACTION_PATTERNS = [
    r"\bdon't\b", r"\bdoesn't\b", r"\bdidn't\b",
    r"\bwon't\b", r"\bwouldn't\b", r"\bshouldn't\b", r"\bcouldn't\b",
    r"\bisn't\b", r"\baren't\b", r"\bwasn't\b", r"\bweren't\b",
    r"\bhasn't\b", r"\bhaven't\b", r"\bhadn't\b",
    r"\bcan't\b",
    r"\bI'm\b", r"\byou're\b", r"\bwe're\b", r"\bthey're\b", r"\bhe's\b", r"\bshe's\b", r"\bit's\b",
    r"\bI'll\b", r"\byou'll\b", r"\bwe'll\b", r"\bthey'll\b", r"\bhe'll\b", r"\bshe'll\b", r"\bit'll\b",
    r"\bI'd\b", r"\byou'd\b", r"\bwe'd\b", r"\bthey'd\b", r"\bhe'd\b", r"\bshe'd\b", r"\bit'd\b",
]
