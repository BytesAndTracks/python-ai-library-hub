# module2_chatbot/cli.py
"""Interactive CLI for the Python Expert Chatbot."""

import sys

QUIT_COMMANDS = {"/sair", "/quit", "/exit", "/q"}
RESET_COMMAND = "/reset"
HELP_TEXT = """\
[bold cyan]Python Expert Chatbot[/bold cyan]
Commands:
  [yellow]/sair[/yellow] or [yellow]/quit[/yellow]  — end the session
  [yellow]/reset[/yellow]          — clear conversation history
  [yellow]/help[/yellow]           — show this message
"""


def _try_import_rich() -> tuple:
    """Return (Console, Markdown, Panel) or raise ImportError with guidance."""
    try:
        from rich.console import Console
        from rich.markdown import Markdown
        from rich.panel import Panel

        return Console(), Markdown, Panel
    except ImportError:
        return None, None, None


def run_cli() -> None:
    """Start the interactive CLI loop for the Python Expert Chatbot."""
    console, Markdown, Panel = _try_import_rich()
    use_rich = console is not None

    def print_msg(text: str, style: str = "") -> None:
        if use_rich:
            console.print(text, style=style)  # type: ignore[union-attr]
        else:
            print(text)

    def print_panel(content: str, title: str, border_style: str = "blue") -> None:
        if use_rich and Panel and Markdown:
            console.print(Panel(Markdown(content), title=title, border_style=border_style))  # type: ignore[union-attr]
        else:
            print(f"\n{'='*60}\n{title}\n{'='*60}\n{content}\n")

    try:
        from module2_chatbot.chatbot import PythonChatbot
    except ImportError as exc:
        print_msg(f"[red]Import error: {exc}[/red]" if use_rich else str(exc))
        sys.exit(1)

    print_msg(HELP_TEXT if use_rich else "Python Expert Chatbot — type /quit to exit")

    try:
        bot = PythonChatbot()
        # Trigger chain initialization early to catch missing API key
        _ = bot.chain
    except EnvironmentError as exc:
        print_msg(
            f"[bold red]Configuration error:[/bold red] {exc}" if use_rich else f"Error: {exc}"
        )
        sys.exit(1)
    except ImportError as exc:
        print_msg(
            f"[bold red]Missing dependencies:[/bold red] {exc}" if use_rich else str(exc)
        )
        sys.exit(1)

    while True:
        try:
            if use_rich:
                user_input = console.input("[bold green]You:[/bold green] ").strip()  # type: ignore[union-attr]
            else:
                user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print_msg("\n[yellow]Session ended.[/yellow]" if use_rich else "\nSession ended.")
            break

        if not user_input:
            continue

        if user_input.lower() in QUIT_COMMANDS:
            print_msg("[yellow]Goodbye! Keep coding in Python![/yellow]" if use_rich else "Goodbye!")
            break

        if user_input.lower() == RESET_COMMAND:
            bot.reset()
            print_msg("[cyan]Conversation history cleared.[/cyan]" if use_rich else "History cleared.")
            continue

        if user_input.lower() == "/help":
            print_msg(HELP_TEXT if use_rich else "Commands: /quit /reset /help")
            continue

        try:
            response = bot.chat(user_input)
            print_panel(response, title="🐍 Python Expert", border_style="green")
        except Exception as exc:  # noqa: BLE001
            print_msg(
                f"[bold red]Error:[/bold red] {exc}" if use_rich else f"Error: {exc}"
            )


if __name__ == "__main__":
    run_cli()
