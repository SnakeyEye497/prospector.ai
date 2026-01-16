"""
Command-Line Interface for Prospector.

Why Typer?
- Modern CLI framework (built by FastAPI creator)
- Automatic help generation
- Type hints = automatic validation
- Beautiful output with Rich
- Production-ready (used by major companies)
"""

from pathlib import Path
from typing import Optional
import sys

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint
from loguru import logger

from config import settings
from models import Company, IndustryType, CompanySize
from csv_processor import CSVProcessor
from scraper import get_scraper
from utils import validate_file_path, get_timestamp_filename
import logger_config  # Initialize logging


# Create Typer app
app = typer.Typer(
    name="prospector",
    help="🎯 Prospector - Professional Company Intelligence Tool",
    add_completion=False,
)

# Rich console for beautiful output
console = Console()


@app.command()
def validate(
    input_file: Path = typer.Argument(
        ...,
        help="CSV file to validate",
        exists=True,
        file_okay=True,
        dir_okay=False,
    ),
    output_file: Optional[Path] = typer.Option(
        None,
        "--output", "-o",
        help="Save validated companies to this file",
    ),
    show_errors: bool = typer.Option(
        True,
        "--show-errors/--hide-errors",
        help="Display validation errors",
    ),
):
    """
    📋 Validate CSV file and check data quality.
    
    This command:
    - Reads the CSV file
    - Validates each company record
    - Reports errors and statistics
    - Optionally saves valid records to new file
    
    Example:
        prospector validate companies.csv --output clean_companies.csv
    """
    console.print(f"\n[bold blue]🔍 Validating:[/bold blue] {input_file}\n")
    
    try:
        processor = CSVProcessor()
        result = processor.validate_and_clean(input_file, output_file)
        
        # Display results
        _display_processing_result(result, show_errors)
        
        if output_file and result.successful > 0:
            console.print(f"\n[green]✓ Saved {result.successful} valid companies to:[/green] {output_file}")
        
        # Exit with error code if validation failed
        if result.failed > 0:
            raise typer.Exit(code=1)
            
    except Exception as e:
        console.print(f"\n[red]❌ Error:[/red] {e}")
        raise typer.Exit(code=1)


@app.command()
def process(
    input_file: Path = typer.Argument(
        ...,
        help="CSV file to process",
        exists=True,
    ),
    output_dir: Optional[Path] = typer.Option(
        None,
        "--output-dir", "-d",
        help="Output directory (default: data/output)",
    ),
    auto_name: bool = typer.Option(
        True,
        "--auto-name/--no-auto-name",
        help="Automatically generate output filename with timestamp",
    ),
):
    """
    ⚙️  Process company data from CSV file.
    
    Reads, validates, and processes company data with full error handling.
    
    Example:
        prospector process companies.csv --output-dir ./processed
    """
    console.print(f"\n[bold blue]⚙️  Processing:[/bold blue] {input_file}\n")
    
    try:
        processor = CSVProcessor()
        result = processor.read_csv(input_file)
        
        _display_processing_result(result)
        
        if result.successful > 0:
            companies = processor.get_companies()
            
            # Generate output path
            output_dir = output_dir or settings.output_path
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            if auto_name:
                output_file = output_dir / get_timestamp_filename("processed_companies")
            else:
                output_file = output_dir / "processed_companies.csv"
            
            # Write output
            write_result = processor.write_csv(companies, output_file)
            
            if write_result.successful > 0:
                console.print(f"\n[green]✓ Saved to:[/green] {output_file}")
                _display_company_table(companies[:5])  # Show first 5
        
        if result.failed > 0:
            raise typer.Exit(code=1)
            
    except Exception as e:
        console.print(f"\n[red]❌ Error:[/red] {e}")
        raise typer.Exit(code=1)


@app.command()
def scrape(
    url: str = typer.Argument(..., help="Website URL to scrape"),
    scraper_type: str = typer.Option(
        "generic",
        "--type", "-t",
        help="Scraper type: generic, linkedin, database",
    ),
    save: bool = typer.Option(
        True,
        "--save/--no-save",
        help="Save scraped data to CSV",
    ),
):
    """
    🌐 Scrape company information from website.
    
    ⚠️  NOTE: This is a Phase 2 feature with basic implementation.
    Currently supports basic website scraping.
    
    Example:
        prospector scrape https://example.com --type generic
    """
    console.print(f"\n[yellow]⚠️  Web scraping is in BETA (Phase 2 feature)[/yellow]\n")
    console.print(f"[bold blue]🌐 Scraping:[/bold blue] {url}\n")
    
    try:
        scraper = get_scraper(scraper_type)
        company = scraper.scrape(url)
        
        if company:
            console.print("[green]✓ Successfully scraped company data[/green]\n")
            _display_company_table([company])
            
            if save:
                output_file = settings.output_path / get_timestamp_filename("scraped_company")
                processor = CSVProcessor()
                processor.write_csv([company], output_file)
                console.print(f"\n[green]✓ Saved to:[/green] {output_file}")
        else:
            console.print("[red]❌ Failed to scrape company data[/red]")
            raise typer.Exit(code=1)
            
    except Exception as e:
        console.print(f"\n[red]❌ Error:[/red] {e}")
        raise typer.Exit(code=1)
    finally:
        scraper.close()


@app.command()
def info():
    """
    ℹ️  Display application information and configuration.
    """
    panel = Panel.fit(
        f"""[bold cyan]Prospector - Company Intelligence Tool[/bold cyan]
        
[bold]Version:[/bold] {settings.app_version}
[bold]Environment:[/bold] {settings.environment}
[bold]Log Level:[/bold] {settings.log_level}

[bold]Data Directories:[/bold]
  Input:     {settings.input_path}
  Output:    {settings.output_path}
  Processed: {settings.processed_path}

[bold]Web Scraping Settings:[/bold]
  Delay:     {settings.scraper_delay}s
  Timeout:   {settings.scraper_timeout}s
  Retries:   {settings.max_retries}

[bold yellow]📊 Current Phase:[/bold yellow] CSV Processing (Phase 1)
[bold blue]🚀 Next Phase:[/bold blue] Web Scraping Integration (Phase 2)
        """,
        title="[bold]Application Info[/bold]",
        border_style="cyan",
    )
    console.print(panel)


@app.command()
def create_sample():
    """
    📝 Create a sample CSV file for testing.
    
    Generates a sample CSV with example company data.
    """
    sample_data = [
        Company(
            name="TechCorp Solutions",
            website="https://techcorp.example.com",
            email="contact@techcorp.example.com",
            phone="+1-555-0123",
            industry=IndustryType.TECHNOLOGY,
            company_size=CompanySize.MEDIUM,
            city="San Francisco",
            state="CA",
            country="USA",
            description="Leading technology solutions provider",
            founded_year=2015,
        ),
        Company(
            name="HealthPlus Medical",
            website="https://healthplus.example.com",
            email="info@healthplus.example.com",
            industry=IndustryType.HEALTHCARE,
            company_size=CompanySize.LARGE,
            city="Boston",
            state="MA",
            country="USA",
            description="Healthcare services and medical equipment",
            founded_year=2010,
        ),
        Company(
            name="Green Finance Group",
            website="https://greenfinance.example.com",
            email="hello@greenfinance.example.com",
            industry=IndustryType.FINANCE,
            company_size=CompanySize.ENTERPRISE,
            city="New York",
            state="NY",
            country="USA",
            description="Sustainable investment solutions",
            founded_year=2008,
        ),
    ]
    
    output_file = settings.input_path / "sample_companies.csv"
    processor = CSVProcessor()
    result = processor.write_csv(sample_data, output_file)
    
    if result.successful > 0:
        console.print(f"\n[green]✓ Created sample file:[/green] {output_file}")
        console.print(f"\n[cyan]Try it:[/cyan] prospector validate {output_file}\n")
    else:
        console.print("[red]❌ Failed to create sample file[/red]")
        raise typer.Exit(code=1)


# Helper functions

def _display_processing_result(result, show_errors: bool = True):
    """Display processing result in a formatted table."""
    table = Table(title="Processing Results", show_header=True, header_style="bold cyan")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="white")
    
    table.add_row("Total Records", str(result.total_records))
    table.add_row("Successful", f"[green]{result.successful}[/green]")
    table.add_row("Failed", f"[red]{result.failed}[/red]")
    table.add_row("Success Rate", f"{result.success_rate:.1f}%")
    
    console.print(table)
    
    if show_errors and result.errors:
        console.print(f"\n[bold red]Errors ({len(result.errors)}):[/bold red]")
        for error in result.errors[:10]:  # Show first 10 errors
            console.print(f"  [red]•[/red] {error}")
        if len(result.errors) > 10:
            console.print(f"  [dim]... and {len(result.errors) - 10} more[/dim]")


def _display_company_table(companies):
    """Display companies in a formatted table."""
    if not companies:
        return
    
    table = Table(title="Companies", show_header=True, header_style="bold magenta")
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Website", style="blue")
    table.add_column("Industry", style="green")
    table.add_column("Location", style="yellow")
    
    for company in companies:
        location = f"{company.city or ''}, {company.country or ''}".strip(', ')
        table.add_row(
            company.name,
            company.website or "-",
            company.industry or "-",
            location or "-"
        )
    
    console.print(table)


if __name__ == "__main__":
    app()
