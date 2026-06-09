# module2_chatbot/demo_questions.py
"""Non-interactive demo: runs 5 pre-defined Python questions through the chatbot."""

import sys
import time

DEMO_QUESTIONS: list[str] = [
    "What is the difference between a list and a tuple in Python? When should I use each?",
    "Explain Python's GIL and how it affects multithreading.",
    "How do Python decorators work? Show me a practical example with a timer decorator.",
    "What are dataclasses and how do they compare to named tuples?",
    "How does async/await work in Python? Give me an example of fetching multiple URLs concurrently.",
]

TYPING_DELAY: float = 0.03  # seconds per character for typewriter effect


def _print_separator(char: str = "─", width: int = 70) -> None:
    print(char * width)


def _typewrite(text: str, delay: float = TYPING_DELAY) -> None:
    """Print text character-by-character for a typewriter effect."""
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()


def run_demo(use_typewriter: bool = True) -> None:
    """Execute all demo questions sequentially and print the responses.

    Args:
        use_typewriter: If True, simulate typing when printing questions.
    """
    try:
        from module2_chatbot.chatbot import PythonChatbot
    except ImportError as exc:
        print(f"Import error: {exc}")
        sys.exit(1)

    print("\n" + "=" * 70)
    print("  PYTHON EXPERT CHATBOT — DEMO MODE")
    print("  Running 5 pre-defined questions...")
    print("=" * 70 + "\n")

    try:
        bot = PythonChatbot()
        _ = bot.chain  # Validate API key before starting
    except EnvironmentError as exc:
        print(f"\n[ERROR] {exc}")
        print("\n[DEMO FALLBACK] Showing questions without live API responses.\n")
        _run_without_api()
        return
    except ImportError as exc:
        print(f"\n[ERROR] Missing dependencies: {exc}")
        sys.exit(1)

    for idx, question in enumerate(DEMO_QUESTIONS, start=1):
        _print_separator()
        print(f"Question {idx}/{len(DEMO_QUESTIONS)}:")

        if use_typewriter:
            _typewrite(f"  {question}")
        else:
            print(f"  {question}")

        print()

        try:
            response = bot.chat(question)
            print("Python Expert:")
            print(response)
        except Exception as exc:  # noqa: BLE001
            print(f"  [Error getting response: {exc}]")

        print()
        time.sleep(0.5)

    _print_separator("=")
    print("Demo complete. The chatbot maintained context across all questions.")
    print(f"Total turns in conversation: {len(bot.history)}")


def _run_without_api() -> None:
    """Display questions with placeholder responses when no API key is available."""
    placeholders = [
        "Lists are mutable sequences; tuples are immutable. Use lists for ordered, changeable data and tuples for fixed records or as dict keys.",
        "The GIL (Global Interpreter Lock) allows only one thread to execute Python bytecode at a time. Use multiprocessing or asyncio to bypass it.",
        "Decorators are callables that wrap functions to extend behavior. A timer decorator measures execution time using time.perf_counter().",
        "Dataclasses auto-generate __init__, __repr__, and __eq__. NamedTuples are immutable and support indexing; dataclasses are more flexible.",
        "async/await enables cooperative multitasking. asyncio.gather() runs coroutines concurrently — perfect for I/O-bound tasks like HTTP requests.",
    ]
    for idx, (q, a) in enumerate(zip(DEMO_QUESTIONS, placeholders), start=1):
        _print_separator()
        print(f"Q{idx}: {q}")
        print(f"A{idx}: {a}")
        print()


if __name__ == "__main__":
    run_demo()
