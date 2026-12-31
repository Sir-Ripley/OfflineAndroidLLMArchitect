#!/usr/bin/env python3
"""Smoke test: tier recommendations by RAM."""
import subprocess, sys, pathlib
script = pathlib.Path(__file__).parent.parent / "scripts" / "model_advisor.py"
out = subprocess.run([sys.executable, str(script), "--ram-gb", "8"], capture_output=True, text=True).stdout
assert "T3 medium" in out and "Never bundle" in out
out = subprocess.run([sys.executable, str(script), "--ram-gb", "4"], capture_output=True, text=True).stdout
assert "Recommendation: T1" in out
print("PASS offline-android-llm-architect")
