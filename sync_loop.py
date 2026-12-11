r"""
sync_loop.py — ComfyUI loop folder -> "From Vincent, Dear Theo" website
------------------------------------------------------------------------
Reads Vincent's pictures (vincent_*.png) and Theo's letters (theo_*.txt)
from the ComfyUI output folder, converts the pictures to small .webp files
(this also strips the workflow metadata ComfyUI hides inside every PNG),
and writes loop/manifest.json, which the website reads.

Usage (Windows PowerShell, from this folder):
    pip install pillow
    python sync_loop.py                 # sync once
    python sync_loop.py --watch         # keep syncing while ComfyUI runs
    python sync_loop.py --watch --push  # ...and push to GitHub every few minutes

Options:
    --src      ComfyUI output folder (default: D:\AImotion\models_in_motion\ComfyUI\output\loop)
    --site     website folder that holds index.html (default: the folder this script is in)
    --skip     leave out the first N pictures and letters (e.g. old runs made with an earlier prompt)
    --max-size longest side of a picture in pixels (default 1600)
    --watch    check the folder every few seconds and add new letters as they appear
    --push     with --watch: git add / commit / push the loop folder when something changed
    --push-every  minutes between pushes (default 5)
"""

import argparse
import json
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    raise SystemExit("Pillow is missing. Run:  pip install pillow")

DEFAULT_SRC = r"D:\AImotion\models_in_motion\ComfyUI\output\loop"
NUM = re.compile(r"(\d+)(?!.*\d)")          # last number in a file name: vincent_00012_.png -> 12


def numbered(folder: Path, prefix: str, exts):
    out = []
    for f in folder.iterdir():
        if f.is_file() and f.name.lower().startswith(prefix) and f.suffix.lower() in exts:
            m = NUM.search(f.stem)
            if m:
                out.append((int(m.group(1)), f))
    return [f for _, f in sorted(out)]


def to_webp(src: Path, dst: Path, max_size: int):
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
        return
    with Image.open(src) as im:
        im = im.convert("RGB")
        if max_size:
            im.thumbnail((max_size, max_size))
        im.save(dst, "WEBP", quality=84)


def sync(args) -> bool:
    src, site = Path(args.src), Path(args.site)
    out = site / "loop"
    out.mkdir(parents=True, exist_ok=True)
    if not src.exists():
        print(f"[!] Can't find {src}")
        return False

    pics = numbered(src, "vincent", {".png", ".jpg", ".jpeg", ".webp"})[args.skip:]
    notes = numbered(src, "theo", {".txt"})[args.skip:]

    items = []
    for i in range(max(len(pics), len(notes))):
        n = i + 1
        if i < len(pics):
            name = f"vincent_{n:03d}.webp"
            to_webp(pics[i], out / name, args.max_size)
            items.append({"t": "img", "n": n, "src": f"loop/{name}"})
        if i < len(notes):
            text = notes[i].read_text(encoding="utf-8", errors="replace").strip()
            if text:
                items.append({"t": "text", "n": n, "text": text})

    # remove pictures left over from an earlier, longer sync
    keep = {Path(it["src"]).name for it in items if it["t"] == "img"}
    for f in out.glob("vincent_*.webp"):
        if f.name not in keep:
            f.unlink()

    manifest = out / "manifest.json"
    new = json.dumps({"items": items}, ensure_ascii=False, indent=1)
    old = manifest.read_text(encoding="utf-8") if manifest.exists() else ""
    if json.loads(old or '{"items":[]}').get("items") == items:
        return False
    manifest.write_text(new, encoding="utf-8")
    print(f"[{datetime.now():%H:%M:%S}] {sum(i['t']=='img' for i in items)} pictures, "
          f"{sum(i['t']=='text' for i in items)} letters -> {manifest}")
    return True


def push(site: Path):
    def git(*a):
        return subprocess.run(["git", *a], cwd=site, capture_output=True, text=True)
    git("add", "loop")
    if git("diff", "--cached", "--quiet").returncode == 0:
        return
    git("commit", "-m", f"New letters {datetime.now():%Y-%m-%d %H:%M}")
    r = git("push")
    print("[push] done" if r.returncode == 0 else f"[push] failed: {r.stderr.strip()}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--src", default=DEFAULT_SRC)
    p.add_argument("--site", default=str(Path(__file__).resolve().parent))
    p.add_argument("--skip", type=int, default=0)
    p.add_argument("--max-size", type=int, default=1600)
    p.add_argument("--watch", action="store_true")
    p.add_argument("--push", action="store_true")
    p.add_argument("--push-every", type=float, default=5)
    args = p.parse_args()

    changed = sync(args)
    if not args.watch:
        return
    print("Watching for new letters. Ctrl+C to stop.")
    last_push, dirty = 0.0, changed
    while True:
        time.sleep(4)
        try:
            dirty = sync(args) or dirty
        except (OSError, json.JSONDecodeError) as e:      # a file still being written; try again next round
            print(f"[wait] {e}")
            continue
        if args.push and dirty and time.time() - last_push > args.push_every * 60:
            push(Path(args.site))
            last_push, dirty = time.time(), False


if __name__ == "__main__":
    main()
