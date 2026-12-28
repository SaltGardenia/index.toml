"""Console entry point forwarded from the CLI layer."""

from index_toml_cli import main as _main


def main(argv: list[str] | None = None) -> int:
    return _main(argv, prog="index-toml")


__all__ = ["main"]
