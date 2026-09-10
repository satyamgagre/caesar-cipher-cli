import sys
from pathlib import Path


def read_input(text: str | None, input_file: Path | str | None) -> str:
    """Reads input from text argument, file, or stdin."""
    if text is not None:
        return text

    if input_file:
        path = Path(input_file)
        return path.read_text(encoding="utf-8")

    if not sys.stdin.isatty():
        return sys.stdin.read()

    raise ValueError("No input provided. Use TEXT argument, --input-file, or pipe to stdin.")


def write_output(content: str, output_file: Path | None, quiet: bool = False) -> None:
    """Writes output to file or stdout with proper quiet handling."""
    if output_file:
        output_file.write_text(content, encoding="utf-8")
        if not quiet:
            print(f"Output written to {output_file}")
    else:
        if not quiet:
            print(content)


def validate_key(key: int) -> None:
    """Validates that key is within 0-25."""
    if not 0 <= key <= 25:
        raise ValueError(f"Key must be between 0 and 25, got {key}.")