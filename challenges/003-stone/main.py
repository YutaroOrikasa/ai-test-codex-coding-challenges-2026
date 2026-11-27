from __future__ import annotations

import argparse
import sys
from pathlib import Path

from stone_lang import StoneError, run


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a Stone language program.")
    parser.add_argument("file", type=Path, help="path to a .stone source file")
    args = parser.parse_args()

    try:
        source = args.file.read_text(encoding="utf-8")
        run(source)
    except OSError as error:
        print(f"stone: {error}", file=sys.stderr)
        return 1
    except StoneError as error:
        print(f"stone: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
