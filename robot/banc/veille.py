"""List what moved outside: Python and npm packages, and the open source robots Nano builds on.

python3 banc/veille.py                              versions used, latest versions, upstream activity
python3 banc/veille.py --vu                         same, and remember the upstream commits as read
python3 banc/veille.py --essayer mujoco=4.2.0 --seul banc,salon
                                                    run checks on a copy with that version

--essayer never touches the project: a check that fails there shows what the upgrade changes.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SEEN = HERE / "veille.json"
PIN = re.compile(r'"([A-Za-z][\w.-]*)==([\w.]+)"')
SKIP = {"archives", "node_modules", "__pycache__", ".rapport", ".ruff_cache", "3d-builds"}


def sources():
    for path in ROOT.rglob("*.py"):
        if not SKIP & set(path.relative_to(ROOT).parts):
            yield path


def fetch(url):
    try:
        with urlopen(url, timeout=20) as r:
            return json.load(r)
    except (OSError, ValueError):
        return None


def pinned():
    found = {}
    for path in sources():
        for name, version in PIN.findall(path.read_text(encoding="utf-8")):
            found.setdefault(("pypi", name), {}).setdefault(version, []).append(path.name)
    for name, version in json.loads((HERE / "package.json").read_text())["dependencies"].items():
        found[("npm", name)] = {version: ["package.json"]}
    return found


def latest(item):
    kind, name = item
    data = fetch(f"https://pypi.org/pypi/{name}/json" if kind == "pypi" else f"https://registry.npmjs.org/{name}/latest")
    return data and (data["info"]["version"] if kind == "pypi" else data["version"])


def head(repo):
    data = fetch(f"https://api.github.com/repos/{repo}/commits?per_page=1")
    return data and dict(commit=data[0]["sha"][:10], date=data[0]["commit"]["committer"]["date"][:10],
                         message=data[0]["commit"]["message"].splitlines()[0][:90])


def survey(remember):
    pins, seen = pinned(), json.loads(SEEN.read_text(encoding="utf-8"))
    with ThreadPoolExecutor(8) as pool:
        news = dict(zip(pins, pool.map(latest, pins), strict=True))
        heads = dict(zip(seen, pool.map(head, seen), strict=True))
    for (_, name), versions in sorted(pins.items()):
        new = news[_, name]
        for version, files in versions.items():
            state = "INCONNU" if not new else "à jour" if version == new else (
                "MAJEURE" if version.split(".")[0] != new.split(".")[0] else "mineure")
            print(f"{state:9}{name:18}{version:11}→ {new or '?':11}{len(files)} fichiers")
        if len(versions) > 1:
            print(f"         {name} : {len(versions)} versions différentes dans le projet")
    print()
    for repo, old in seen.items():
        now = heads[repo]
        if not now:
            print(f"INCONNU  {repo}")
            continue
        moved = now["commit"] != old.get("commit")
        print(f"{'NOUVEAU' if moved else 'à jour':9}{repo}  {now['date']}  {now['message']}")
        if moved and old.get("commit"):
            print(f"         https://github.com/{repo}/compare/{old['commit']}...{now['commit']}")
        if remember:
            old.update(now)
    if remember:
        SEEN.write_text(json.dumps(seen, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return None in [*news.values(), *heads.values()]


def attempt(change, checks):
    name, _, version = change.partition("=")
    if not re.fullmatch(r"[\w.-]+", name) or not re.fullmatch(r"[\w.]+", version):
        sys.exit("Attendu : --essayer paquet=version")
    with tempfile.TemporaryDirectory(prefix="nano-veille-") as tmp:
        copy = Path(tmp) / "robot"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(*SKIP - {"node_modules"}, "node_modules", "*.zip"))
        (copy / "banc/node_modules").symlink_to(HERE / "node_modules")
        changed = 0
        for path in copy.rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            new = re.sub(rf'"{re.escape(name)}==[\w.]+"', f'"{name}=={version}"', text)
            if new != text:
                path.write_text(new, encoding="utf-8")
                changed += 1
        print(f"{name} {version} essayé dans {changed} fichiers d'une copie.", flush=True)
        if not changed:
            return 1
        return subprocess.run([sys.executable, "banc/controles.py", *(["--seul", checks] if checks else [])],
                              cwd=copy).returncode


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--essayer", metavar="PAQUET=VERSION")
    cli.add_argument("--seul", help="contrôles à lancer avec --essayer, séparés par des virgules")
    cli.add_argument("--vu", action="store_true")
    args = cli.parse_args()
    return attempt(args.essayer, args.seul) if args.essayer else survey(args.vu)


if __name__ == "__main__":
    sys.exit(main())
