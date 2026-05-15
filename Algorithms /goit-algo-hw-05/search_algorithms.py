"""Substring search algorithms for benchmarking.

Implemented algorithms:
- Boyer-Moore with bad character heuristic
- Knuth-Morris-Pratt
- Rabin-Karp

Each function returns the index of the first match or -1 if the pattern is absent.
"""


def boyer_moore_search(text: str, pattern: str) -> int:
    """Search pattern in text using the Boyer-Moore bad character heuristic."""
    if pattern == "":
        return 0

    text_len = len(text)
    pattern_len = len(pattern)

    if pattern_len > text_len:
        return -1

    # Last occurrence table for each character in pattern
    bad_char = {char: index for index, char in enumerate(pattern)}

    shift = 0
    while shift <= text_len - pattern_len:
        j = pattern_len - 1

        while j >= 0 and pattern[j] == text[shift + j]:
            j -= 1

        if j < 0:
            return shift

        mismatched_char = text[shift + j]
        shift += max(1, j - bad_char.get(mismatched_char, -1))

    return -1


def _build_lps(pattern: str) -> list[int]:
    """Build longest prefix-suffix table for KMP."""
    lps = [0] * len(pattern)
    length = 0
    i = 1

    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1

    return lps


def kmp_search(text: str, pattern: str) -> int:
    """Search pattern in text using the Knuth-Morris-Pratt algorithm."""
    if pattern == "":
        return 0

    if len(pattern) > len(text):
        return -1

    lps = _build_lps(pattern)
    i = 0  # index for text
    j = 0  # index for pattern

    while i < len(text):
        if text[i] == pattern[j]:
            i += 1
            j += 1

        if j == len(pattern):
            return i - j

        if i < len(text) and text[i] != pattern[j]:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1

    return -1


def rabin_karp_search(text: str, pattern: str) -> int:
    """Search pattern in text using the Rabin-Karp rolling hash algorithm."""
    if pattern == "":
        return 0

    text_len = len(text)
    pattern_len = len(pattern)

    if pattern_len > text_len:
        return -1

    base = 256
    modulus = 1_000_000_007

    pattern_hash = 0
    window_hash = 0
    high_order = 1

    for _ in range(pattern_len - 1):
        high_order = (high_order * base) % modulus

    for i in range(pattern_len):
        pattern_hash = (base * pattern_hash + ord(pattern[i])) % modulus
        window_hash = (base * window_hash + ord(text[i])) % modulus

    for i in range(text_len - pattern_len + 1):
        if pattern_hash == window_hash:
            # Hash collision check
            if text[i:i + pattern_len] == pattern:
                return i

        if i < text_len - pattern_len:
            window_hash = (
                base * (window_hash - ord(text[i]) * high_order)
                + ord(text[i + pattern_len])
            ) % modulus

    return -1
