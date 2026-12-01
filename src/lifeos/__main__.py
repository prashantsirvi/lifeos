from __future__ import annotations

import argparse
import logging
import sys

from lifeos.config import load_settings
from lifeos.logging_setup import setup_logging

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="lifeos", description="LifeOS personal environment")
    parser.add_argument(
        "--core-only",
        action="store_true",
        help="Run the local HTTP core without the desktop window.",
    )
    return parser


def run_core_only() -> int:
    settings = load_settings()
    setup_logging(settings.log_level, settings.log_path)
    from lifeos.api.app import create_fastapi_app
    from lifeos.core.app import bootstrap

    context = bootstrap(settings)
    app = create_fastapi_app(context)
    import uvicorn

    uvicorn.run(app, host=settings.host, port=settings.port, log_level=settings.log_level.lower())
    return 0


def run_desktop() -> int:
    settings = load_settings()
    setup_logging(settings.log_level, settings.log_path)
    try:
        from lifeos.desktop.shell import run_desktop as launch
    except ImportError:
        logger.exception("PySide6 is required for the desktop shell")
        print("PySide6 is missing. Install with: pip install -e \".[dev]\"", file=sys.stderr)
        print("Or run the core only: python -m lifeos --core-only", file=sys.stderr)
        return 1
    print("LifeOS is running. This terminal is busy until you close the LifeOS window.")
    print("Open a new PowerShell tab if you need to type other commands.")
    return launch(settings)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.core_only:
        return run_core_only()
    return run_desktop()


if __name__ == "__main__":
    raise SystemExit(main())
