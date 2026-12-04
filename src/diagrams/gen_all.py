#!/usr/bin/env python3
"""이 폴더의 모든 그림을 다시 만든다. blogs/diagrams/에서 실행한다."""
import subprocess
import sys
from pathlib import Path

here = Path(__file__).parent
for script in sorted(here.glob("gen_*.py")):
    if script.name == "gen_all.py":
        continue
    print(f"== {script.name}")
    subprocess.run([sys.executable, script.name], cwd=here, check=True)
print("done")
