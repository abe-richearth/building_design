"""Regenerate every output for every scheme.

    pip install -r requirements.txt
    python build.py

Each scheme's outputs land in output/<scheme>/.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "model"))

import export  # noqa: E402
import scheme_a  # noqa: E402
import scheme_b  # noqa: E402

SCHEMES = {"scheme-a": scheme_a, "scheme-b": scheme_b}


def preset_buttons(presets):
    return "\n".join(
        f'            <button class="btn{" on" if i == 0 else ""}" data-cut="{cut}">{label}</button>'
        for i, (label, cut) in enumerate(presets))


def build(name, sc):
    out = ROOT / "output" / name
    out.mkdir(parents=True, exist_ok=True)
    els = sc.build()

    export.write_3dm(els, sc.LAYERS, out / "building.3dm")
    export.write_meshes(els, sc.LAYERS, out)

    plans = {}
    for lvl in sc.LEVELS:
        args = (els, sc.ROOMS, sc.LEVELS, sc.LABEL_AT, lvl, sc.LENGTH, sc.DEPTH)
        kw = {"vertical": sc.LABEL_VERTICAL, "extra_north": getattr(sc, "PLAN_EXTRA_NORTH", 0.0)}
        (out / f"plan-{lvl}.svg").write_text(export.plan_svg(*args, **kw))
        plans[lvl] = export.plan_svg(*args, inline=True, **kw)

    data = export.viewer_data(els, sc.LAYERS, sc.ROOMS, sc.LEVELS, sc.LABEL_AT, sc.summary())
    data["view"] = sc.VIEW
    page = ((ROOT / "viewer" / "template.html").read_text()
            .replace("__TITLE__", sc.TITLE)
            .replace("__SUBTITLE__", sc.SUBTITLE)
            .replace("__PRESETS__", preset_buttons(sc.VIEW["presets"]))
            .replace("__IN_LABEL__", sc.VIEW["inLabel"])
            .replace("__PLAN_GROUND__", f"<style>{export.PLAN_CSS}</style>" + plans["ground"])
            .replace("__PLAN_UPPER__", plans["upper"])
            .replace("__BRIEF__", sc.brief())
            .replace("__DATA__", json.dumps(data, separators=(",", ":"))))
    # artifact body (the host adds <html>/<head>) and a standalone copy for local use
    (out / "viewer-artifact.html").write_text(page)
    (out / "viewer.html").write_text(
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<style>body{margin:0}[hidden]{display:none!important}</style></head><body>\n'
        + page + "\n</body></html>\n")

    print(f"{name}: {len(els)} elements")
    for p in sorted(out.iterdir()):
        print(f"  {p.name:22s} {p.stat().st_size / 1024:8.1f} KB")


def main():
    only = sys.argv[1:] or list(SCHEMES)
    for name in only:
        build(name, SCHEMES[name])


if __name__ == "__main__":
    main()
