import urllib.request
import sys
import os
from pathlib import Path

urls = [
    ("shiboken6-6.12.0-cp310-abi3-win_amd64.whl", "https://files.pythonhosted.org/packages/2a/b6/bee97e7a2edeab72aafabb46ee5adc939790a638d107860b4cad7a20e407/shiboken6-6.12.0-cp310-abi3-win_amd64.whl"),
    ("pyside6_essentials-6.12.0-cp310-abi3-win_amd64.whl", "https://files.pythonhosted.org/packages/03/61/9a7e32a37b224f68506785bfb0f288d516098ec71681782d72b695a6c95d/pyside6_essentials-6.12.0-cp310-abi3-win_amd64.whl")
]

dest_dir = Path("wheels")
dest_dir.mkdir(exist_ok=True)

headers = {"User-Agent": "Mozilla/5.0"}

for filename, url in urls:
    filepath = dest_dir / filename
    if filepath.exists() and filepath.stat().st_size > 1000000:
        print(f"Already downloaded: {filename} ({filepath.stat().st_size} bytes)")
        continue

    print(f"Downloading {filename}...")
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp, open(filepath, "wb") as out:
        total = int(resp.headers.get("Content-Length", 0))
        downloaded = 0
        chunk_size = 1024 * 512  # 512 KB
        while True:
            chunk = resp.read(chunk_size)
            if not chunk:
                break
            out.write(chunk)
            downloaded += len(chunk)
            mb = downloaded / (1024 * 1024)
            tot_mb = total / (1024 * 1024)
            pct = (downloaded / total) * 100 if total else 0
            print(f"\r  {mb:.1f}MB / {tot_mb:.1f}MB ({pct:.1f}%)", end="", flush=True)
    print("\nDone.")
