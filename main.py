import asyncio
import questionary
from rich.console import Console
from rich.panel import Panel

from database import init_db, SessionLocal
from engine import InvestigationEngine
from models import Domain, IPAddress, Username

console = Console()

def display_ethical_banner():
    """Displays a non-skippable ethical banner."""
    banner_text = """
[bold yellow]ETHICAL USE WARNING[/bold yellow]

This tool is designed for authorized security assessments and OSINT investigations.
By using this software, you agree to the following terms:

1.  You will only use this tool on systems and networks for which you have
    explicit, written permission from the owner.
2.  Your actions may be "noisy" and are likely to be logged by the target.
    You are solely responsible for the consequences of your actions.
3.  The developers of this tool are not responsible for any misuse or damage
    caused by this software.

[bold red]Unauthorized scanning is illegal. Think before you type.[/bold red]
    """
    console.print(Panel.fit(banner_text, title="Disclaimer", border_style="red"))
    # This is a "non-skippable" banner in the sense that the program
    # waits for user confirmation before proceeding.
    agreed = questionary.confirm("Do you agree to these terms and wish to proceed?", default=False).ask()
    if not agreed:
        console.print("[bold red]You must agree to the terms to use this tool. Exiting.[/bold red]")
        exit(0)

def get_initial_entity():
    """Prompts the user to select and enter the initial entity."""
    entity_type = questionary.select(
        "Select the type of the initial entity:",
        choices=["Domain", "IPAddress", "Username"],
    ).ask()

    if not entity_type:
        exit(0) # User cancelled

    entity_value = questionary.text(f"Enter the {entity_type} to investigate:").ask()

    if not entity_value:
        exit(0)

    if entity_type == "Domain":
        return Domain(value=entity_value)
    elif entity_type == "IPAddress":
        return IPAddress(value=entity_value)
    elif entity_type == "Username":
        return Username(value=entity_value)

    return None

async def main():
    """Main entry point for the application."""
    display_ethical_banner()

    initial_entity = get_initial_entity()
    if not initial_entity:
        console.print("[red]Invalid entity provided. Exiting.[/red]")
        return

    # Initialize the database
    init_db()

    # Start the engine
    engine = InvestigationEngine(SessionLocal)
    await engine.run_investigation(initial_entity)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[bold yellow]Investigation interrupted by user. Exiting.[/bold yellow]")
