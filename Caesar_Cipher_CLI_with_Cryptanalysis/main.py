from pathlib import Path
from typing import Annotated
import typer
from rich.console import Console
from rich.table import Table

from analyzer import FrequencyAnalyzer
from cipher import CaesarCipher
from utils import read_input, write_output, validate_key

APP_NAME = "Caesar CLI"
VERSION = "1.0.0"
AUTHOR = "Satyam Gagare"

app = typer.Typer(
    name="caesar",
    help=f"""
    {APP_NAME} v{VERSION}

Author: {AUTHOR}
Caesar Cipher CLI

Encrypt, decrypt and crack Caesar Cipher messages.

Examples:

  caesar encrypt -t "Hello" -k 3
  caesar decrypt -t "Khoor" -k 3
  caesar crack -t "Khoor"

""",
    no_args_is_help=True,
)
console = Console()

def version_callback(value: bool) -> None:
    """Display the application version and exit."""
    if value:
        console.print(f"{APP_NAME} v{VERSION}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            help="Show application version.",
            callback=version_callback,
            is_eager=True,
        ),
    ] = False,
):
    """CLI entry point."""
    pass

@app.command()
def encrypt(
    text: Annotated[
    str | None,
    typer.Option("--text", "-t", help="Text to encrypt")
    ] = None,

    key: Annotated[
    int,
    typer.Option("--key", "-k", help="Shift key (0-25)")
    ] = 3,
    input_file: Annotated[
    Path | None,
    typer.Option(
        "--input-file",
        "-i",
        help="Read plaintext from file.",
    ),
] = None,
    output_file: Annotated[
    Path | None,
    typer.Option(
        "--output-file",
        "-o",
        help="Write encrypted text to file.",
    ),
] = None,
    quiet: Annotated[
    bool,
    typer.Option(
        "--quiet",
        "-q",
        help="Print only the output.",
    ),
] = False,
) -> None:
    try:
        validate_key(key)
        plaintext = read_input(text, input_file)

        cipher = CaesarCipher(key)

        encrypted = cipher.encrypt(plaintext)

        if output_file:
            write_output(encrypted, output_file, quiet)

        elif quiet:
            console.print(encrypted)

        else:
            console.print("[bold green]Encryption Successful[/bold green]")
            console.print(f"[cyan]Key:[/] {key}")
            console.print(f"[cyan]Output:[/] {encrypted}")

    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled.[/yellow]")
        raise typer.Exit(code=130)

    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")
        raise typer.Exit(code=1)

def confidence(score: float) -> str:
    if score < 50:
        return "High"
    elif score < 150:
        return "Medium"
    return "Low"


@app.command()
def decrypt(
    text: Annotated[
        str | None,
        typer.Option("--text", "-t", help="Text to decrypt."),
    ] = None,
    key: Annotated[
        int,
        typer.Option("--key", "-k", help="Shift key (0-25)."),
    ] = 3,
    input_file: Annotated[
        Path | None,
        typer.Option(
            "--input-file",
            "-i",
            help="Read ciphertext from file.",
        ),
    ] = None,
    output_file: Annotated[
        Path | None,
        typer.Option(
            "--output-file",
            "-o",
            help="Write decrypted text to file.",
        ),
    ] = None,
    quiet: Annotated[
        bool,
        typer.Option(
            "--quiet",
            "-q",
            help="Print only the output.",
        ),
    ] = False,
) -> None:
    try:
        validate_key(key)
        ciphertext = read_input(text, input_file)

        cipher = CaesarCipher(key)
        decrypted = cipher.decrypt(ciphertext)

        if output_file:
            write_output(decrypted, output_file, quiet)

        elif quiet:
            console.print(decrypted)

        else:
            console.print("[bold green]Decryption Successful[/bold green]")
            console.print(f"[cyan]Key:[/] {key}")
            console.print(f"[cyan]Output:[/] {decrypted}")

    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled.[/yellow]")
        raise typer.Exit(code=130)

    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")
        raise typer.Exit(code=1)

@app.command()
def crack(
    text: Annotated[
        str | None,
        typer.Option(
            "--text",
            "-t",
            help="Ciphertext to crack.",
        ),
    ] = None,
    input_file: Annotated[
        Path | None,
        typer.Option(
            "--input-file",
            "-i",
            help="Read ciphertext from file.",
        ),
    ] = None,
    top: Annotated[
        int,
        typer.Option(
            "--top",
            "-n",
            help="Number of best matches.",
        ),
    ] = 5,
    show_all: Annotated[
        bool,
        typer.Option(
            "--all",
            help="Show every possible shift.",
        ),
    ] = False,
) -> None:
    try:
        ciphertext = read_input(text, input_file)
        candidates = CaesarCipher.crack(ciphertext)
        ranked = FrequencyAnalyzer().rank_candidates(candidates)

        if not ranked:
            console.print("[yellow]No candidates to evaluate.[/yellow]")
            return

        table = Table(title="Caesar Cipher Analysis")
        table.add_column("Rank", style="cyan", justify="right")
        table.add_column("Shift", style="magenta", justify="right")
        table.add_column("Chi²", style="yellow", justify="right")
        table.add_column("Confidence", style="bold")
        table.add_column("Preview", style="green")

        count = len(ranked) if show_all else min(top, len(ranked))
        for r, (shift, res_text, score) in enumerate(ranked[:count], start=1):
            table.add_row(
                str(r),
                str(shift),
                f"{score:.2f}",
                confidence(score),
                res_text[:80],
            )

        console.print(table)
        best_shift, best_text, best_score = ranked[0]

        console.print("\n[bold green]Best Candidate[/bold green]")
        console.print(f"[cyan]Shift:[/] {best_shift}")
        console.print(f"[cyan]Chi²:[/] {best_score:.2f}")
        console.print(f"[cyan]Confidence:[/] {confidence(best_score)}")
        console.print(f"[cyan]Text:[/] {best_text}")

    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled.[/yellow]")
        raise typer.Exit(code=130)

    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")
        raise typer.Exit(code=1)

if __name__ == "__main__":
    app()