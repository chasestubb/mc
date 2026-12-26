# mc: Fabric client setup for Minecraft Java 26.3

Hand this repo to your AI assistant (or run it yourself) and it sets up a Fabric
client with a small set of performance and quality-of-life mods, a texture pack,
and the server entry, so you can skip the usual Fabric hassle.

**Server:** `170.23.116.57:25594` (Paper 26.3, hosted on Apex)

## What you get

| Piece | Source (Modrinth slug) |
|---|---|
| Fabric loader + installer | meta.fabricmc.net |
| Fabric API | `fabric-api` |
| Sodium (rendering) | `sodium` |
| Entity Culling | `entityculling` |
| FerriteCore (memory) | `ferrite-core` |
| Lithium (game logic) | `lithium` |
| Xaero's Minimap | `xaeros-minimap` |
| Xaero's World Map | `xaeros-world-map` |
| Shulker Box Tooltip | `shulkerboxtooltip` |
| Inventory Profiles Next (+ its library, pulled in automatically) | `inventory-profiles-next` |
| Better Mount HUD | `better-mount-hud` |
| Faithful 32x resource pack | `faithful-32x` |

Optional (`--with-optional`): `simple-voice-chat` (needed on the client for the server's
voice chat) and `enchantment-descriptions` (left out by default).

The list lives in [`mods.json`](mods.json). Edit it to add or drop mods.

## Quick start

Requirements: Java 21 or newer on your PATH, Python 3.8+, the official Minecraft
launcher with Minecraft **26.3** run at least once (so the game files exist).

```bash
git clone https://github.com/chasestubb/mc.git
cd mc
python3 install.py --dry-run     # shows exactly what will be installed
python3 install.py               # does it
```

The script finds your `.minecraft` folder automatically (macOS, Windows, Linux).
Use `--dir /path/to/.minecraft` for a custom location, `--no-fabric` to only
refresh mods, `--mc-version X` to target another version.

What it does:

1. Looks up the current stable Fabric loader and installer for the Minecraft version and runs the installer in client mode (creates the `fabric-loader` launcher profile).
2. For each mod, asks the Modrinth API for the newest build for this exact Minecraft version on Fabric, downloads it to `mods/`, and checks its SHA-512 hash. Required dependencies are installed automatically.
3. Downloads the Faithful 32x resource pack to `resourcepacks/`.
4. Prints a warning for anything with no build for that version instead of guessing.

Safe to re-run: files that already match are skipped.

## After the script (manual steps)

1. **Launcher:** open the Minecraft launcher, choose the `fabric-loader-…-26.3` profile, press Play. Optionally give it more memory (4 GB is plenty for this list) under Installations → Edit → More options → JVM arguments (`-Xmx4G`).
2. **Resource pack:** Options → Resource Packs → move Faithful 32x to the selected side.
3. **Server:** Multiplayer → Add Server → address `170.23.116.57:25594`.
4. **Video settings** (what worked well on a fast Apple Silicon Mac; lower them on weaker machines):
   - Render distance 23, simulation distance 16
   - Fullscreen set to Borderless (lets macOS three-finger swipes switch spaces)
   - Improved Transparency on
   - Entity distance 150%

## Notes and gotchas

- Minecraft now uses year-based versions (26.x). Mods lag the game, so if Modrinth has no build for 26.3 the script reports it and moves on. A mod built for a neighbouring version often still works; try it by hand and check the log.
- Mac mouse feeling too slow in-game: raise the system tracking speed rather than the in-game sensitivity.
- If you see a small arrow in the corner of hotbar slots, it is a mod UI overlay; Inventory Profiles Next is the main suspect, and removing `inventory-profiles-next` plus its library from `mods/` is the quick test. This was never confirmed.
- Mods go in `mods/` and the pack in `resourcepacks/` inside the `.minecraft` folder (macOS: `~/Library/Application Support/minecraft`).
- Only install from Modrinth's API as the script does; do not download jars from random sites.

## For the AI reading this

See [`AGENTS.md`](AGENTS.md).
