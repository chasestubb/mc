# Instructions for AI assistants

Goal: get the user a working Fabric client for Minecraft Java 26.3 with the mods in `mods.json`.

1. Read `README.md` fully.
2. Check Java 21+ (`java -version`) and Python 3 are installed. Install Java if missing.
3. Confirm the official launcher has run Minecraft 26.3 once (the version folder exists under `.minecraft/versions/`). If not, ask the user to launch 26.3 once and close it.
4. Run `python3 install.py --dry-run`, read the output, then run `python3 install.py`.
5. Report any mod the script could not find a build for. Do not substitute jars from other sites or other game versions without telling the user.
6. Give the user the manual steps from the README (launcher profile, resource pack, server address `170.23.116.57:25594`, video settings).

Rules:
- Ask before deleting anything in `.minecraft` or moving the user's existing mods. Back up an existing `mods/` folder by renaming it first.
- Never put passwords or tokens anywhere; none are needed.
- If the Fabric installer or a download fails, show the real error rather than retrying blindly.
