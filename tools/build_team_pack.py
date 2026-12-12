"""Build the teammate pack: dist/SteadyAgent_TeamPack.zip

    .venv\\Scripts\\python tools/build_team_pack.py

The pack holds the demo (code, compiled policies, airline + retail data only),
one-click launchers, the slides and the speaker scripts. It is built from an
explicit list of files, so .env (the API key) can never end up in it.
"""

from __future__ import annotations

import shutil
import stat
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAU2 = ROOT / "third_party" / "tau2-bench"
TEAM = ROOT / "docs" / "team_pack"          # launchers, README and scripts live here
DIST = ROOT / "dist"
NAME = "SteadyAgent_TeamPack"
SKIP = {"__pycache__", ".pytest_cache"}


def copy_tree(src: Path, dst: Path, skip_dirs: set[str] = frozenset()) -> None:
    for p in src.rglob("*"):
        rel = p.relative_to(src)
        if any(part in SKIP or part in skip_dirs for part in rel.parts) or p.is_dir():
            continue
        if p.suffix in {".pyc", ".log"}:
            continue
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, out)


def copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def build(deck: Path = ROOT / "docs" / "presentation" / "SteadyAgent_2026-12-07.pptx") -> Path:
    stage = Path(tempfile.mkdtemp(prefix="teampack_"))  # never touch a pack someone is running
    out = stage / NAME
    app = out / "app"

    # our code + lock file (uv sync --frozen reproduces the exact environment)
    for f in ("pyproject.toml", "uv.lock", "README.md"):
        copy(ROOT / f, app / f)
    copy_tree(ROOT / "src", app / "src")
    copy_tree(ROOT / "compiled", app / "compiled", skip_dirs={"archive"})
    for f in ("app.py", "sample_inputs.json"):
        copy(ROOT / "demo" / f, app / "demo" / f)
    copy_tree(ROOT / "demo" / "recordings" / "_demo", app / "demo" / "recordings" / "_demo")  # replay backup
    # tau2 imports audioop, which Python 3.13 removed: pin 3.12
    (app / ".python-version").write_text("3.12\n", encoding="utf-8")
    (app / ".streamlit").mkdir(parents=True)
    (app / ".streamlit" / "config.toml").write_text(
        "[browser]\ngatherUsageStats = false\n\n[server]\nheadless = true\nport = 8501\n", encoding="utf-8")

    # tau2-bench: source + the two domains the demo uses
    t = app / "third_party" / "tau2-bench"
    for f in ("pyproject.toml", "README.md", "LICENSE"):
        copy(TAU2 / f, t / f)
    copy_tree(TAU2 / "src", t / "src")
    for dom in ("airline", "retail"):
        for f in ("db.json", "policy.md", "tasks.json", "split_tasks.json"):
            copy(TAU2 / "data" / "tau2" / "domains" / dom / f, t / "data" / "tau2" / "domains" / dom / f)

    # slides, scripts, launchers
    copy(deck, out / "PPT" / "SteadyAgent_2026-12-07.pptx")
    copy_tree(TEAM, out)

    leaked = [p for p in out.rglob("*") if p.name == ".env" or p.name.endswith(".env")]
    assert not leaked, f"secret file in pack: {leaked}"

    DIST.mkdir(exist_ok=True)
    zip_path = DIST / f"{NAME}.zip"
    zip_path.unlink(missing_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(out.rglob("*")):
            if p.is_dir():
                continue
            info = zipfile.ZipInfo.from_file(p, f"{NAME}/{p.relative_to(out).as_posix()}")
            mode = 0o755 if p.suffix in {".command", ".sh"} else 0o644
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # unix, so macOS keeps the exec bit
            z.writestr(info, p.read_bytes(), compresslevel=9)
    shutil.rmtree(stage, ignore_errors=True)
    return zip_path


if __name__ == "__main__":
    import sys

    zp = build(Path(sys.argv[1])) if len(sys.argv) > 1 else build()
    print(f"{zp}  ({zp.stat().st_size / 1e6:.1f} MB)")
