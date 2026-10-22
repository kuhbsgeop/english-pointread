#!/usr/bin/env python3
"""Check embedded JS syntax without rendering or modifying the HTML."""
from pathlib import Path
import re
import subprocess
import tempfile

source=(Path(__file__).resolve().parents[1]/"index.html").read_text(encoding="utf-8")
scripts=re.findall(r"<script(?![^>]*\bsrc\s*=)[^>]*>([\s\S]*?)</script\s*>",source,re.I)
assert scripts, "No embedded scripts found"
for index, script in enumerate(scripts):
    if not script.strip(): continue
    with tempfile.NamedTemporaryFile("w",suffix=".js",encoding="utf-8") as file:
        file.write(script)
        file.flush()
        subprocess.run(["node","--check",file.name],check=True)
print("PASS JavaScript syntax:",len(scripts),"inline scripts")
