"""demo.py: a demo person, with the boxes they set up, to try the Provider on
without your own files in it. Python 3.9+.

    python demo.py --to DIR [--person teodora]

Willow keeps a few made-up people, each one's life written by a script
(Willow's demo/PERSON/make_life.py): Teodora, a bookkeeper in Leeds, with her
bank exports, client invoices, school dates and her grandmother's recipes.
This writes that life into DIR/life, by a copy of the script run where it
can only write there, and then makes what a person would make for it:

- DIR/box, the box the Provider runs on, over all of the life;
- a box for each part of the life they work on, the way a person sets them
  up, some a project with parts (DIR/work/box, DIR/work/parts/clients/box);
- DIR/box.runtime/boxes.txt, the list of those boxes, as the person keeps
  it: one box a line.

Every box is made by the kernel's own init and sealed with one throwaway
key, DIR/demo.key: never a real one. Nothing outside DIR is written, and DIR
must be empty or not there yet. Then start the seal page on it:

    python seal_page.py --box DIR/box

Exit codes, the kernel's: 0 made; 2 refused.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import runtime

#: each person's boxes: where under DIR, and the folders of their life it
#: reads, as NAME=FOLDER for the kernel's init --from. A box under
#: PROJECT/parts/PART/ is a part of that project.
PEOPLE = {
    "teodora": {
        "work/box": ["work=work", "email=email"],
        "work/parts/clients/box": ["clients=work/clients"],
        "work/parts/invoices/box": ["invoices=work/invoices", "bank=bank"],
        "home/box": ["home=home", "car=car", "receipts=receipts"],
        "family/box": ["maisie=maisie", "chats=chats", "calendar=calendar"],
        "study/box": ["study=study"],
        "recipes/box": ["recipes=recipes"],
    },
}


def life_of(person: str, to: Path) -> Path:
    """The person's life, written by a copy of Willow's own script for it,
    run in a folder of its own so it writes only there; moved to DIR/life."""
    script = runtime.WILLOW / "demo" / person / "make_life.py"
    if not script.is_file():
        raise SystemExit(f"refused: Willow has no demo person {person!r}")
    with tempfile.TemporaryDirectory() as d:
        copy = Path(d) / "make_life.py"
        shutil.copy2(script, copy)
        run = subprocess.run([sys.executable, str(copy)], cwd=d, capture_output=True,
                             text=True, check=False)  # fmt: skip
        if run.returncode != 0 or not (Path(d) / "life").is_dir():
            raise SystemExit(f"refused: {person}'s life wasn't written: "
                             f"{(run.stderr or run.stdout).strip()[-300:]}")  # fmt: skip
        shutil.move(str(Path(d) / "life"), str(to / "life"))
    return to / "life"


def made(box: Path, key: Path, pile: Path | None, froms: list[str]) -> None:
    argv = ["kernel.py", "init", "--box", str(box), "--key", str(key)]
    if pile is not None:
        argv += ["--pile", str(pile)]
    for f in froms:
        argv += ["--from", f]
    box.parent.mkdir(parents=True, exist_ok=True)
    run = runtime.willow(*argv)
    if run.returncode != 0:
        raise SystemExit(f"refused: {box}: {(run.stderr or run.stdout).strip()[-300:]}")


def demo(to: Path, person: str) -> list[Path]:
    """Make the person and their boxes in `to`. The boxes listed."""
    if person not in PEOPLE:
        raise SystemExit(
            f"refused: no demo person {person!r} (try: {', '.join(PEOPLE)})"
        )
    if to.exists() and any(to.iterdir()):
        raise SystemExit(f"refused: {to} isn't empty")
    to.mkdir(parents=True, exist_ok=True)
    life = life_of(person, to)
    key = to / "demo.key"
    made(to / "box", key, life, [])
    listed = []
    for where, froms in PEOPLE[person].items():
        froms = [f"{n}={life / f}" for n, f in (x.split("=", 1) for x in froms)]
        made(to / where, key, None, froms)
        listed.append(to / where)
    (runtime.state(to / "box") / "boxes.txt").write_text(
        f"# {person}'s boxes, one a line: the ones she set up to work from\n"
        + "".join(f"{b}\n" for b in listed)
    )
    return listed


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--to", required=True, type=Path)
    ap.add_argument("--person", default="teodora")
    args = ap.parse_args(argv)
    to = args.to.expanduser().resolve()
    listed = demo(to, args.person)
    print(f"{args.person}: her life in {to / 'life'}, {len(listed)} boxes of hers")
    print(f"  python seal_page.py --box {to / 'box'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
