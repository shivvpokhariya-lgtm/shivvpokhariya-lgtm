#!/usr/bin/env python3
"""Regenerate all red squares panels into assets-r5/ (CI + local)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_panels as g

OUT = os.path.join(g.ROOT, "assets-r5")
os.makedirs(OUT, exist_ok=True)
for theme_name, t in g.THEMES.items():
    suffix = "" if theme_name == "dark" else "-light"
    for name, fn in g.PANELS:
        if name == "projects":
            continue
        open(os.path.join(OUT, f"{name}{suffix}.svg"), "w").write(fn(t))
    open(os.path.join(OUT, f"projects-header{suffix}.svg"), "w").write(g.projects_header(t))
    for i, (name, *_r) in enumerate(g.PROJECTS):
        open(os.path.join(OUT, f"project-{name}{suffix}.svg"), "w").write(g.project_card(t, i))
print("panels regenerated ->", OUT)
