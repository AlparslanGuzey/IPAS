"""Command-line interface for IPAS multi-agent system."""

import asyncio
import argparse
import logging
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.core.message_bus import MessageBus
from src.core.agent_base import AgentConfig, Message
from src.agents.coordinator import CoordinatorAgent
from src.agents.weather import WeatherAgent
from src.agents.rag import RAGAgent
from src.agents.database import DatabaseAgent


console = Console()


def setup_logging(level: str = "INFO") -> None:
    """Setup logging configuration.

    Args:
        level: Logging level
    """
    logging.basicConfig(
        level=getattr(logging, level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


async def run_system(duration: Optional[int] = None) -> None:
    """Run the IPAS multi-agent system.

    Args:
        duration: Optional duration in seconds to run system
    """
    console.print(Panel.fit(
        "[bold blue]IPAS Multi-Agent System[/bold blue]\n"
        "Intelligent Pilot Advisory System",
        border_style="blue"
    ))

    # Create message bus
    bus = MessageBus()

    # Create agents
    console.print("\n[yellow]Initializing agents...[/yellow]")

    coordinator = CoordinatorAgent()
    weather = WeatherAgent()
    rag = RAGAgent()
    database = DatabaseAgent()

    # Register agents
    bus.register_agent(coordinator)
    bus.register_agent(weather)
    bus.register_agent(rag)
    bus.register_agent(database)

    console.print("[green]✓ All agents registered[/green]")

    # Start system
    console.print("\n[yellow]Starting message bus...[/yellow]")
    await bus.start()

    console.print("[green]✓ System running[/green]\n")

    # Display agent table
    table = Table(title="Active Agents")
    table.add_column("Agent Name", style="cyan")
    table.add_column("Type", style="magenta")
    table.add_column("Status", style="green")

    for agent_name, agent in bus.agents.items():
        table.add_row(agent_name, agent.agent_type, "Running")

    console.print(table)

    # Run for specified duration or until interrupted
    try:
        if duration:
            console.print(f"\n[yellow]Running for {duration} seconds...[/yellow]")
            await asyncio.sleep(duration)
        else:
            console.print("\n[yellow]Press Ctrl+C to stop[/yellow]")
            # Run indefinitely
            while True:
                await asyncio.sleep(1)

    except KeyboardInterrupt:
        console.print("\n[yellow]Shutting down...[/yellow]")

    # Stop system
    await bus.stop()

    # Display statistics
    stats = bus.get_stats()
    console.print("\n[bold]System Statistics:[/bold]")
    console.print(f"  Messages Sent: {stats['messages_sent']}")
    console.print(f"  Messages Delivered: {stats['messages_delivered']}")
    console.print(f"  Messages Failed: {stats['messages_failed']}")

    console.print("\n[green]✓ System shutdown complete[/green]")


async def test_weather(metar: str) -> None:
    """Test weather agent with METAR data.

    Args:
        metar: METAR string to parse
    """
    console.print(Panel.fit(
        "[bold blue]Weather Agent Test[/bold blue]",
        border_style="blue"
    ))

    # Create weather agent
    weather = WeatherAgent()
    await weather.initialize()

    # Create test message
    message = Message(
        sender="cli",
        receiver="weather_agent",
        content={
            "action": "parse_metar",
            "metar": metar
        },
        message_id="cli_test_001"
    )

    console.print(f"\n[yellow]Parsing METAR:[/yellow] {metar}\n")

    # Process
    response = await weather.process_message(message)

    # Display results
    if response and response.content.get("status") == "success":
        data = response.content["data"]

        console.print("[green]✓ Successfully parsed METAR[/green]\n")

        # Create results table
        table = Table(title="Weather Data")
        table.add_column("Parameter", style="cyan")
        table.add_column("Value", style="yellow")

        table.add_row("Station", data.get("station", "N/A"))

        temp = data.get("temperature", {})
        if temp.get("value") is not None:
            table.add_row("Temperature", f"{temp['value']}°C")

        wind = data.get("wind", {})
        if wind.get("speed") is not None:
            wind_str = f"{wind['speed']} kt"
            if wind.get("direction"):
                wind_str = f"{wind['direction']}° at {wind_str}"
            table.add_row("Wind", wind_str)

        vis = data.get("visibility", {})
        if vis.get("value") is not None:
            table.add_row("Visibility", f"{vis['value']} m")

        console.print(table)
    else:
        error = response.content.get("error", "Unknown error") if response else "No response"
        console.print(f"[red]✗ Error: {error}[/red]")

    await weather.shutdown()


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="IPAS Multi-Agent System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Run command
    run_parser = subparsers.add_parser("run", help="Run the multi-agent system")
    run_parser.add_argument(
        "--duration",
        type=int,
        help="Duration to run in seconds (default: run until interrupted)"
    )
    run_parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level"
    )

    # Test weather command
    weather_parser = subparsers.add_parser("test-weather", help="Test weather agent")
    weather_parser.add_argument(
        "metar",
        help="METAR string to parse"
    )
    weather_parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level"
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Setup logging
    setup_logging(args.log_level if hasattr(args, "log_level") else "INFO")

    # Execute command
    if args.command == "run":
        asyncio.run(run_system(duration=args.duration))
    elif args.command == "test-weather":
        asyncio.run(test_weather(args.metar))


if __name__ == "__main__":
    main()
