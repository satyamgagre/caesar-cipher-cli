from constants import (
    ALPHABET_SIZE,
    LOWERCASE_LETTERS,
    UPPERCASE_LETTERS,
)


class CaesarCipher:
    """Caesar cipher implementation with configurable shift key."""

    def __init__(self, key: int) -> None:
        if not -25 <= key <= 26:
            raise ValueError(f"Key must be between -25 and 26, got {key}")
        self.key = key % ALPHABET_SIZE

    def _shift_char(self, char: str, shift: int) -> str:
        if char in UPPERCASE_LETTERS:
            idx = UPPERCASE_LETTERS.index(char)
            return UPPERCASE_LETTERS[(idx + shift) % ALPHABET_SIZE]
        if char in LOWERCASE_LETTERS:
            idx = LOWERCASE_LETTERS.index(char)
            return LOWERCASE_LETTERS[(idx + shift) % ALPHABET_SIZE]
        return char

    def encrypt(self, plaintext: str) -> str:
        return "".join(self._shift_char(c, self.key) for c in plaintext)

    def decrypt(self, ciphertext: str) -> str:
        return "".join(self._shift_char(c, -self.key) for c in ciphertext)

    @staticmethod
    def crack(ciphertext: str) -> list[tuple[int, str]]:
        return [
            (shift, CaesarCipher(key=shift).decrypt(ciphertext))
            for shift in range(ALPHABET_SIZE)
        ]