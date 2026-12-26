#!/usr/bin/env python3
"""Install Fabric + the mods in mods.json for a Minecraft Java client.

Standard library only. Needs Java (21+) on PATH to run the Fabric installer.

    python3 install.py                      # install for the version in mods.json
    python3 install.py --mc-version 26.3    # override version
    python3 install.py --dry-run            # resolve everything, download nothing
    python3 install.py --dir /path/to/.minecraft

Re-running is safe: files that already match the expected hash are skipped.
Mods are resolved from the Modrinth API for the exact Minecraft version and the
fabric loader, and required dependencies are pulled in automatically.
"""
import argparse, hashlib, json, os, platform, subprocess, sys, urllib.parse, urllib.request

UA = {"User-Agent": "chasestubb/mc installer (github.com/chasestubb/mc)"}
MODRINTH = "https://api.modrinth.com/v2"
FABRIC_META = "https://meta.fabricmc.net/v2"
FABRIC_MAVEN = "https://maven.fabricmc.net/net/fabricmc/fabric-installer"


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


def download(url, dest, sha512=None):
    if sha512 and os.path.exists(dest) and sha512_of(dest) == sha512:
        print(f"  = already present: {os.path.basename(dest)}")
        return
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        data = r.read()
    if sha512 and hashlib.sha512(data).hexdigest() != sha512:
        sys.exit(f"HASH MISMATCH for {url}; refusing to write {dest}")
    with open(dest, "wb") as f:
        f.write(data)
    print(f"  + {os.path.basename(dest)}")


def sha512_of(path):
    h = hashlib.sha512()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def default_dir():
    s = platform.system()
    if s == "Darwin":
        return os.path.expanduser("~/Library/Application Support/minecraft")
    if s == "Windows":
        return os.path.join(os.environ.get("APPDATA", ""), ".minecraft")
    return os.path.expanduser("~/.minecraft")


def best_version(project, mc, loader):
    """Newest release (else beta/alpha) of a Modrinth project for this MC version."""
    q = {"game_versions": json.dumps([mc])}
    if loader:
        q["loaders"] = json.dumps([loader])
    url = f"{MODRINTH}/project/{urllib.parse.quote(project)}/version?" + urllib.parse.urlencode(q)
    versions = get_json(url)
    for kind in ("release", "beta", "alpha"):
        for v in versions:  # API returns newest first
            if v["version_type"] == kind:
                return v
    return None


def install_fabric(mc, mcdir, dry):
    loaders = get_json(f"{FABRIC_META}/versions/loader/{urllib.parse.quote(mc)}")
    if not loaders:
        sys.exit(f"Fabric has no loader for Minecraft {mc}. Check the version number.")
    loader = next((l["loader"]["version"] for l in loaders if l["loader"].get("stable")), loaders[0]["loader"]["version"])
    installers = get_json(f"{FABRIC_META}/versions/installer")
    inst = next((i["version"] for i in installers if i.get("stable")), installers[0]["version"])
    print(f"Fabric loader {loader}, installer {inst}")
    if dry:
        return
    jar = os.path.join(mcdir, f"fabric-installer-{inst}.jar")
    os.makedirs(mcdir, exist_ok=True)
    download(f"{FABRIC_MAVEN}/{inst}/fabric-installer-{inst}.jar", jar)
    subprocess.run(["java", "-jar", jar, "client", "-dir", mcdir, "-mcversion", mc, "-loader", loader], check=True)
    os.remove(jar)


def install_projects(slugs, mc, loader, dest_dir, dry, seen):
    for slug in slugs:
        ver = best_version(slug, mc, loader)
        if not ver:
            print(f"  ! {slug}: no build for {mc}"
                  f"{' / ' + loader if loader else ''} (skipping; check Modrinth by hand)")
            continue
        if ver["project_id"] in seen:
            continue
        seen.add(ver["project_id"])
        f = next((x for x in ver["files"] if x.get("primary")), ver["files"][0])
        print(f"{slug}: {ver['version_number']} ({ver['version_type']})")
        if not dry:
            os.makedirs(dest_dir, exist_ok=True)
            download(f["url"], os.path.join(dest_dir, f["filename"]), f["hashes"]["sha512"])
        for dep in ver.get("dependencies", []):
            if dep["dependency_type"] == "required" and dep.get("project_id") and dep["project_id"] not in seen:
                install_projects([dep["project_id"]], mc, loader, dest_dir, dry, seen)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    cfg = json.load(open(os.path.join(here, "mods.json")))
    ap = argparse.ArgumentParser()
    ap.add_argument("--mc-version", default=cfg["minecraft_version"])
    ap.add_argument("--dir", default=default_dir())
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-fabric", action="store_true", help="skip the Fabric installer, only fetch mods/packs")
    ap.add_argument("--with-optional", action="store_true", help="also install optional_mods")
    a = ap.parse_args()

    print(f"Minecraft {a.mc_version} -> {a.dir}" + ("  [dry run]" if a.dry_run else ""))
    if not a.no_fabric:
        install_fabric(a.mc_version, a.dir, a.dry_run)
    mods = list(cfg["mods"]) + (list(cfg.get("optional_mods", {})) if a.with_optional else [])
    seen = set()
    print("\nMods:")
    install_projects(mods, a.mc_version, cfg["loader"], os.path.join(a.dir, "mods"), a.dry_run, seen)
    print("\nResource packs:")
    install_projects(cfg["resourcepacks"], a.mc_version, None, os.path.join(a.dir, "resourcepacks"), a.dry_run, set())
    print("\nDone. Next: open the launcher, pick the 'fabric-loader' profile, then follow README step 3 and 4.")


if __name__ == "__main__":
    main()
