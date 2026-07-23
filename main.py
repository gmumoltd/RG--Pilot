#!/usr/bin/env python3
"""
Entry point for the Red Giant event platform.

Usage:
    python main.py build

This is the only script meant to be run directly — everything else is a
module the orchestrator imports.
"""
import sys

from agents.orchestrator import Orchestrator


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] != "build":
        print("Usage: python main.py build")
        sys.exit(1)

    Orchestrator().build()


if __name__ == "__main__":
    main()
