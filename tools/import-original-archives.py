#!/usr/bin/env python3
"""Stage original BAU archives from a local folder; no live server access."""
import argparse, hashlib, pathlib, shutil, subprocess, zipfile

def git(root, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True)

def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=pathlib.Path, help="Folder containing original ZIP downloads")
    ap.add_argument("--repo", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[1])
    ap.add_argument("--apply", action="store_true", help="Copy approved ZIPs and stage them; no commit or push")
    args = ap.parse_args()
    source, root = args.source.resolve(), args.repo.resolve()
    if not source.is_dir() or not (root / ".git").exists():
        ap.error("Source folder and local Git checkout must exist")
    remote = subprocess.check_output(["git", "-C", str(root), "remote", "get-url", "origin"], text=True).strip().lower().rstrip("/")
    if remote not in ("https://github.com/itzdavingamingytgithub/liminalmc.git", "https://github.com/itzdavingamingytgithub/liminalmc", "git@github.com:itzdavingamingytgithub/liminalmc.git"):
        ap.error("Unexpected origin; refusing to stage files")
    dst = root / "original-builds"
    staged, skipped = [], []
    for p in sorted(source.rglob("*.zip")):
        if not p.name.lower().startswith(("bau_", "bau-", "bau ", "liminalmc_", "liminalmc-", "liminalmc ")):
            continue
        if p.is_symlink() or dst in p.resolve().parents:
            continue
        target = dst / p.name
        if target.exists():
            print(("IDENTICAL" if digest(p) == digest(target) else "CONFLICT; not overwritten"), p.name)
            continue
        if p.stat().st_size >= 100 * 1024 * 1024:
            skipped.append((p.name, "GitHub size limit; use Git LFS or releases"))
            continue
        try:
            with zipfile.ZipFile(p) as z:
                suspicious = [n for n in z.namelist() if any(s in n.lower().split("/")[-1] for s in (".env", "credential", "secret", "private_key", "server.properties", "ops.json", "whitelist.json"))]
                if suspicious or z.testzip() is not None:
                    skipped.append((p.name, "possible private configuration or bad CRC"))
                    continue
        except (OSError, zipfile.BadZipFile, RuntimeError):
            skipped.append((p.name, "cannot validate archive"))
            continue
        print("READY", p.name, digest(p))
        if args.apply:
            dst.mkdir(exist_ok=True)
            with target.open("xb") as out, p.open("rb") as inp:
                shutil.copyfileobj(inp, out)
            staged.append(str(target.relative_to(root)))
    if staged:
        git(root, "add", "--", *staged)
    for name, why in skipped:
        print("SKIPPED", name, why)
    print("Review archive contents for private data and redistribution rights before committing to this PUBLIC repository.")
    print("No commit or push performed.")

if __name__ == "__main__":
    main()
