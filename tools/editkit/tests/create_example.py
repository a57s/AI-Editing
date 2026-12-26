"""Small timing fixture. No song is embedded or generated."""

from pathlib import Path
import numpy as np
import sys, json

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from engine.audio import analyze, save, SR
from engine.timeline import template, build

x = np.zeros(SR * 8)
x[np.rint(np.arange(0.20, 8, 0.50) * SR).astype(int)] = 1
a = analyze(x)
save(a, root / "examples")
(root / "examples/timeline.json").write_text(
    json.dumps(build(a, template("eclipse")), indent=2), encoding="utf-8"
)
