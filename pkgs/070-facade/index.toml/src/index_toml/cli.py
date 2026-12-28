"""Console entry point forwarded from the CLI layer."""

import sys
from importlib.metadata import version
from inspect import signature

from index_toml_cli import main as _main


def main(argv: list[str] | None = None) -> int:
    if "prog" in signature(_main).parameters:
        return _main(argv, prog="index-toml")

    # index.toml-cli 0.4.0 already uses the facade name but lacks --version.
    if (sys.argv[1:] if argv is None else argv) == ["--version"]:
        print(f"index-toml {version('index.toml')}")
        raise SystemExit(0)
    return _main(argv)


__all__ = ["main"]
