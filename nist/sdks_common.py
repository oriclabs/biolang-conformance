"""What the runners of the SDK programs share."""
import os
import re
import shutil
import subprocess
from pathlib import Path

WINDOWS = os.name == "nt"
EXE = ".exe" if WINDOWS else ""


def found(program):
    """The full path. Dart looks for dart.EXE.exe when it is started as dart.EXE."""
    return re.sub(r"\.EXE$", ".exe", shutil.which(program) or program)


def sh(*command, cwd=None):
    done = subprocess.run([found(command[0]), *map(str, command[1:])], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        raise SystemExit(f"{' '.join(map(str, command))}\n{done.stdout[-3000:]}{done.stderr[-3000:]}")
    return done.stdout


def c_library():
    """The folder of biolang.h and the library file of the unpacked C library."""
    at = Path(os.environ["BIOLANG_C_DIR"])
    return at / "include", next(p for p in (at / "lib").iterdir() if p.name in ("biolang.dll", "libbiolang.so", "libbiolang.dylib"))
