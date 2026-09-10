from pathlib import Path
from typing import Annotated
import typer
from rich.console import Console
from rich.table import Table

from analyzer import FrequencyAnalyzer
from cipher import CaesarCipher

from constants import (
    ALPHABET_SIZE,
    LOWERCASE_LETTERS,
    UPPERCASE_LETTERS,
)

from constants import ENGLISH_LETTER_FREQUENCIES
from utils import read_input, write_output, validate_key

app = typer.Typer(
    name="Caesar Cipher CLI",
    help="A command-line tool for encrypting, decrypting, and analyzing Caesar ciphers.",
    no_args_is_help=True,
)
console = Console()

@app.command()
def encrypt(
    text: str | None = None,
    key: int = 3,
    input_file: Path | None = None,
    output_file: Path | None = None,
    quiet: bool = False,
) -> None:
    validate_key(key)
    plaintext = read_input(text, input_file)
    cipher = CaesarCipher(key=key)
    encrypted = cipher.encrypt(plaintext)
    if not quiet and not output_file:
        console.print(f"[green]Encrypted:[/green] {encrypted}")
    else:
        write_output(encrypted, output_file, quiet)

@app.command()
def crack(
    text: str | None = None,
    input_file: Path | None = None,
    top: int = 5,
    show_all: bool = False,
) -> None:
    ciphertext = read_input(text, input_file)
    candidates = CaesarCipher.crack(ciphertext)
    ranked = FrequencyAnalyzer().rank_candidates(candidates)

    if not ranked:
        console.print("[yellow]No candidates to evaluate.[/yellow]")
        return

    table = Table(title="Caesar Cipher Brute Force Results")
    table.add_column("Rank", style="cyan", justify="right")
    table.add_column("Shift", style="magenta", justify="right")
    table.add_column("Score", style="yellow", justify="right")
    table.add_column("Decrypted Text", style="green")

    count = len(ranked) if show_all else min(top, len(ranked))
    for r, (shift, res_text, score) in enumerate(ranked[:count], start=1):
        table.add_row(str(r), str(shift), f"{score:.2f}", res_text[:80])

    console.print(table)
    console.print(f"\n[bold]Best match (Shift {ranked[0][0]}):[/bold] {ranked[0][1][:80]}")

if __name__ == "__main__":
    app()