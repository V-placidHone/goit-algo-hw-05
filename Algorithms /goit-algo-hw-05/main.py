"""Benchmark substring search algorithms on two text files.

Before running, place the two article files here:
    data/article_1.txt
    data/article_2.txt

Run:
    python main.py

The script prints a table and creates results.md with conclusions.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from timeit import Timer
from typing import Callable

from search_algorithms import (
    boyer_moore_search,
    kmp_search,
    rabin_karp_search,
)


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
RESULTS_FILE = ROOT / "results.md"

ALGORITHMS: dict[str, Callable[[str, str], int]] = {
    "Boyer-Moore": boyer_moore_search,
    "KMP": kmp_search,
    "Rabin-Karp": rabin_karp_search,
}

ARTICLE_FILES = {
    "Стаття 1": DATA_DIR / "article_1.txt",
    "Стаття 2": DATA_DIR / "article_2.txt",
}


@dataclass
class BenchmarkResult:
    article: str
    pattern_type: str
    pattern: str
    algorithm: str
    result_index: int
    average_time: float
    best_time: float


def read_text_file(path: Path) -> str:
    """Read text file using several common encodings."""
    encodings = ("utf-8", "utf-8-sig", "cp1251", "windows-1251", "latin-1")

    for encoding in encodings:
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue

    raise UnicodeDecodeError(
        "unknown",
        b"",
        0,
        1,
        f"Cannot decode {path}. Tried: {', '.join(encodings)}",
    )


def choose_existing_pattern(text: str, target_length: int = 35) -> str:
    """Choose a real substring from the middle of the text."""
    clean_text = " ".join(text.split())
    if len(clean_text) < target_length:
        return clean_text

    start = max(0, len(clean_text) // 2 - target_length // 2)
    pattern = clean_text[start:start + target_length]

    # Avoid starting/ending with a chopped word when possible.
    first_space = pattern.find(" ")
    last_space = pattern.rfind(" ")
    if first_space != -1 and last_space != -1 and last_space > first_space:
        pattern = pattern[first_space + 1:last_space]

    return pattern.strip()


def choose_fake_pattern(article_name: str) -> str:
    """Return a deliberately absent substring."""
    return f"вигаданий_підрядок_якого_немає_{article_name.replace(' ', '_')}_XYZ_2026"


def benchmark_algorithm(
    func: Callable[[str, str], int],
    text: str,
    pattern: str,
    number: int = 100,
    repeat: int = 5,
) -> tuple[int, float, float]:
    """Measure execution time with timeit and return index, average time, best time."""
    index = func(text, pattern)

    timer = Timer(lambda: func(text, pattern))
    measurements = timer.repeat(repeat=repeat, number=number)

    average_time = sum(measurements) / len(measurements) / number
    best_time = min(measurements) / number

    return index, average_time, best_time


def run_benchmarks() -> list[BenchmarkResult]:
    results: list[BenchmarkResult] = []

    for article_name, article_path in ARTICLE_FILES.items():
        if not article_path.exists():
            raise FileNotFoundError(
                f"Missing file: {article_path}\n"
                "Download the article files and save them as:\n"
                "  data/article_1.txt\n"
                "  data/article_2.txt"
            )

        text = read_text_file(article_path)
        existing_pattern = choose_existing_pattern(text)
        fake_pattern = choose_fake_pattern(article_name)

        patterns = {
            "існуючий": existing_pattern,
            "вигаданий": fake_pattern,
        }

        for pattern_type, pattern in patterns.items():
            for algorithm_name, algorithm_func in ALGORITHMS.items():
                index, avg_time, best_time = benchmark_algorithm(
                    algorithm_func, text, pattern
                )
                results.append(
                    BenchmarkResult(
                        article=article_name,
                        pattern_type=pattern_type,
                        pattern=pattern,
                        algorithm=algorithm_name,
                        result_index=index,
                        average_time=avg_time,
                        best_time=best_time,
                    )
                )

    return results


def find_fastest(results: list[BenchmarkResult], article: str | None = None) -> BenchmarkResult:
    filtered = results if article is None else [r for r in results if r.article == article]
    return min(filtered, key=lambda r: r.average_time)


def build_markdown_report(results: list[BenchmarkResult]) -> str:
    lines: list[str] = []
    lines.append("# Порівняння алгоритмів пошуку підрядка")
    lines.append("")
    lines.append("## Мета")
    lines.append(
        "Порівняти ефективність алгоритмів Боєра-Мура, Кнута-Морріса-Пратта "
        "та Рабіна-Карпа для двох текстових файлів. Для кожного тексту перевірено "
        "два типи підрядків: існуючий у тексті та вигаданий, якого в тексті немає."
    )
    lines.append("")
    lines.append("## Методика")
    lines.append(
        "Вимірювання виконано за допомогою модуля `timeit`. Для кожної комбінації "
        "тексту, типу підрядка та алгоритму виконано 5 повторів по 100 запусків. "
        "У таблиці наведено середній час одного запуску та найкращий час одного запуску."
    )
    lines.append("")

    for article in ARTICLE_FILES:
        lines.append(f"## {article}")
        article_results = [r for r in results if r.article == article]

        existing = next(r.pattern for r in article_results if r.pattern_type == "існуючий")
        fake = next(r.pattern for r in article_results if r.pattern_type == "вигаданий")
        lines.append("")
        lines.append(f"**Існуючий підрядок:** `{existing}`")
        lines.append(f"**Вигаданий підрядок:** `{fake}`")
        lines.append("")
        lines.append("| Тип підрядка | Алгоритм | Індекс результату | Середній час, с | Найкращий час, с |")
        lines.append("|---|---:|---:|---:|---:|")

        for r in article_results:
            lines.append(
                f"| {r.pattern_type} | {r.algorithm} | {r.result_index} | "
                f"{r.average_time:.8f} | {r.best_time:.8f} |"
            )

        fastest_article = find_fastest(results, article)
        lines.append("")
        lines.append(
            f"**Найшвидший результат для {article}:** `{fastest_article.algorithm}` "
            f"для типу підрядка `{fastest_article.pattern_type}` "
            f"із середнім часом `{fastest_article.average_time:.8f}` с."
        )
        lines.append("")

    overall_fastest = find_fastest(results)
    lines.append("## Загальний висновок")
    lines.append(
        f"У загальному порівнянні найшвидший окремий результат показав алгоритм "
        f"`{overall_fastest.algorithm}` на тексті `{overall_fastest.article}` "
        f"для підрядка типу `{overall_fastest.pattern_type}`."
    )
    lines.append(
        "Фактична швидкість залежить від довжини тексту, довжини підрядка, позиції "
        "знайденого збігу та того, чи підрядок взагалі присутній у тексті. "
        "Алгоритм Боєра-Мура часто працює швидко на довших текстах завдяки зсувам, "
        "KMP стабільний завдяки таблиці префіксів, а Рабін-Карп зручний для хешування, "
        "але має додаткові витрати на обчислення rolling hash."
    )
    lines.append("")
    lines.append("## Висновки по критеріях")
    lines.append("- Програмно реалізовано три алгоритми: Боєра-Мура, Кнута-Морріса-Пратта та Рабіна-Карпа.")
    lines.append("- Для кожного з двох текстів визначено найшвидший алгоритм за результатами `timeit`.")
    lines.append("- Для кожного тексту протестовано існуючий та вигаданий підрядок.")
    lines.append("- Висновки оформлено у markdown-файлі `results.md`.")

    return "\n".join(lines)


def print_console_table(results: list[BenchmarkResult]) -> None:
    print("\nBenchmark results\n")
    print(f"{'Article':<10} {'Pattern':<10} {'Algorithm':<14} {'Index':>8} {'Avg time':>14} {'Best time':>14}")
    print("-" * 78)
    for r in results:
        print(
            f"{r.article:<10} {r.pattern_type:<10} {r.algorithm:<14} "
            f"{r.result_index:>8} {r.average_time:>14.8f} {r.best_time:>14.8f}"
        )


def main() -> None:
    results = run_benchmarks()
    print_console_table(results)

    report = build_markdown_report(results)
    RESULTS_FILE.write_text(report, encoding="utf-8")
    print(f"\nReport saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    main()
