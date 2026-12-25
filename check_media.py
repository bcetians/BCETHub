
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent
MEDIA_DIR = BASE_DIR / "media"

if not MEDIA_DIR.exists():
    raise SystemExit(f"Media folder not found: {MEDIA_DIR}")

files = [path for path in MEDIA_DIR.rglob("*") if path.is_file()]
extensions = Counter(path.suffix.lower() or "[no extension]" for path in files)

print(f"Media directory: {MEDIA_DIR}")
print(f"Total files: {len(files)}")
print(f"Total size: {sum(p.stat().st_size for p in files) / (1024 * 1024):.2f} MB")
print("\nFiles by extension:")

for extension, count in sorted(extensions.items()):
    print(f"{extension}: {count}")

print("\nFirst 20 relative paths:")
for path in files[:20]:
    print(path.relative_to(MEDIA_DIR).as_posix())
