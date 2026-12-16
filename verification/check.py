"""Rebuild both sets of enclosures in isolation and compare them with the release."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def main():
    with TemporaryDirectory(prefix="repunit-check-") as temp:
        root = Path(temp)
        for script in ("stress.py", "window.py", "audit.py"):
            shutil.copyfile(HERE / script, root / script)
            subprocess.run([sys.executable, "-B", script], cwd=root, check=True)
        for name in ("previous.csv", "global.csv"):
            if (root / name).read_text(encoding="ascii") != (HERE / name).read_text(encoding="ascii"):
                raise RuntimeError(f"Published and recomputed tables differ: {name}")
    print("PASS: both tables reproduced; all 130 global enclosures lie inside the moving-window bounds.")


if __name__ == "__main__":
    main()
