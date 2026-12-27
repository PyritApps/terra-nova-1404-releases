"""Setzt die Download-Links im README auf das neuste Release (inkl. Pre-Releases).

Liest die Antwort der GitHub-API (/releases) von stdin.
"""
import json
import pathlib
import re
import sys

INSTALLERS = [
    ("macOS", "-osx-Setup.pkg"),
    ("Windows", "-win-Setup.exe"),
    ("Linux", ".AppImage"),
]

releases = [r for r in json.load(sys.stdin) if not r["draft"]]
releases.sort(key=lambda r: r["published_at"], reverse=True)

rows = ["| System | Installer | Version |", "| --- | --- | --- |"]
for system, suffix in INSTALLERS:
    release, asset = next(
        ((r, a) for r in releases for a in r["assets"] if a["name"].endswith(suffix)),
        (None, None),
    )
    if asset is None:
        sys.exit(f"Kein Installer für {system} gefunden, README bleibt unverändert.")
    size = f"{asset['size'] / 1e9:.1f} GB"
    version = (release["name"] or release["tag_name"]).split(" • ")[-1].replace("|", "\\|")
    rows.append(
        f"| **{system}** | [Herunterladen]({asset['browser_download_url']}) ({size}) | {version} |"
    )

readme = pathlib.Path("README.md")
text, count = re.subn(
    r"(<!-- downloads:start -->\n).*?(<!-- downloads:end -->)",
    lambda m: m[1] + "\n".join(rows) + "\n" + m[2],
    readme.read_text(encoding="utf-8"),
    flags=re.S,
)
if count != 1:
    sys.exit("Download-Markierungen im README fehlen.")
readme.write_text(text, encoding="utf-8")
