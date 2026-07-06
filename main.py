import os
import sys
import logging
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.markdown import Markdown

# Silence noisy loggers for the CLI interface
logging.getLogger("httpx").setLevel(logging.WARNING)

from agent import SalesAgent

def main():
    # Load environment variables
    load_dotenv()
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY environment variable is missing. Please set it in a .env file.")
        sys.exit(1)

    console = Console()
    console.print(Panel.fit("[bold blue]Welcome to the MedBridge Vehicle Sales Agent[/bold blue]\n[dim]Type 'exit' or 'quit' to end the session.[/dim]"))

    # Initialize the agent
    with console.status("[bold green]Initializing MedBridge Agent...[/bold green]"):
        try:
            agent = SalesAgent()
        except Exception as e:
            console.print(f"[bold red]Failed to initialize agent:[/bold red] {e}")
            sys.exit(1)

    console.print("[italic green]Agent is ready![/italic green]\n")

    # Main conversational loop
    while True:
        try:
            user_input = Prompt.ask("\n[bold cyan]You[/bold cyan]")
            
            if user_input.strip().lower() in ["exit", "quit"]:
                console.print("\n[bold blue]MedBridge Agent:[/bold blue] Thank you for choosing MedBridge. Have a great day!")
                break
            
            if not user_input.strip():
                continue

            with console.status("[bold magenta]Agent is thinking...[/bold magenta]"):
                response = agent.chat(user_input)

            console.print(f"\n[bold blue]MedBridge Agent:[/bold blue]")
            console.print(Markdown(response))

        except KeyboardInterrupt:
            console.print("\n[bold blue]MedBridge Agent:[/bold blue] Session terminated. Goodbye!")
            break
        except Exception as e:
            console.print(f"\n[bold red]An unexpected error occurred:[/bold red] {e}")

if __name__ == "__main__":
    main()
