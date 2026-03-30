"""S07: CLI accepts ScrapeQuery.raw_text. S26: Print ScrapeResult summary to terminal."""

from __future__ import annotations

import asyncio

import typer
from rich.console import Console
from rich.table import Table

from src.output import ScrapeResult
from src.extractor import TabularRecord
from src.pipeline import run_pipeline

app = typer.Typer(help="AI Web Scraper - LLM-powered web data extraction")
console = Console()


def print_result(result: ScrapeResult, records: list[TabularRecord], max_rows: int = 20) -> None:
    """S26: Format and print ScrapeResult and sample records to terminal."""
    console.print()
    console.print("[bold green]Scrape Complete![/bold green]")
    console.print()

    # Summary table
    summary = Table(title="Summary")
    summary.add_column("Metric", style="cyan")
    summary.add_column("Value", style="white")
    summary.add_row("Query ID", result.source_query_id)
    summary.add_row("Total Records", str(result.total_records))
    summary.add_row("Unique Records", str(result.deduplicated_count))
    summary.add_row("URLs Scraped", str(result.target_urls_scraped))
    summary.add_row("URLs Failed", str(result.target_urls_failed))
    summary.add_row("JSON File", result.json_file_path)
    summary.add_row("CSV File", result.csv_file_path)
    console.print(summary)

    # Data preview
    if records:
        # Get all column names
        columns: list[str] = []
        seen: set[str] = set()
        for r in records[:max_rows]:
            for k in r.fields:
                if k not in seen:
                    columns.append(k)
                    seen.add(k)

        data_table = Table(title=f"Data Preview (first {min(len(records), max_rows)} records)")
        for col in columns[:10]:  # Limit to 10 columns for readability
            data_table.add_column(col, overflow="fold")

        for r in records[:max_rows]:
            row = [r.fields.get(col, "") for col in columns[:10]]
            data_table.add_row(*row)

        console.print()
        console.print(data_table)

    console.print()


@app.command()
def scrape(
    query: str = typer.Argument(..., help="Natural language description of data to collect"),
) -> None:
    """Run a scraping query from the command line."""
    console.print(f"[bold]Starting scrape:[/bold] {query}")
    console.print()

    try:
        scrape_query, result, records = asyncio.run(run_pipeline(query))
        print_result(result, records)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(code=1)


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", help="Host to bind to"),
    port: int = typer.Option(8000, help="Port to bind to"),
) -> None:
    """Start the web interface."""
    import uvicorn
    from src.web import app as web_app

    console.print(f"[bold]Starting web server at[/bold] http://{host}:{port}")
    uvicorn.run(web_app, host=host, port=port)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
