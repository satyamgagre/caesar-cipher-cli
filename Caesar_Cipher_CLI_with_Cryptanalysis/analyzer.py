from collections import Counter
from constants import ENGLISH_LETTER_FREQUENCIES

class FrequencyAnalyzer:
    def __init__(self) -> None:
        self.reference_frequencies = ENGLISH_LETTER_FREQUENCIES

    def calculate_chi_squared(self, text: str) -> float:
        text_upper = text.upper()
        letter_counts = Counter(char for char in text_upper if char.isalpha())
        total = sum(letter_counts.values())

        if total == 0:
            return float("inf")

        chi_squared = 0.0
        for letter, expected_pct in self.reference_frequencies.items():
            observed = letter_counts.get(letter, 0)
            expected = (expected_pct / 100.0) * total
            if expected > 0:
                chi_squared += ((observed - expected) ** 2) / expected
        return chi_squared

    def rank_candidates(self, candidates: list[tuple[int, str]]) -> list[tuple[int, str, float]]:
        scored = [(shift, text, self.calculate_chi_squared(text)) for shift, text in candidates]
        return sorted(scored, key=lambda x: x[2])