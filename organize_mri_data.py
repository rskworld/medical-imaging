"""
Organize Brain MRI Images
"""
import shutil
from pathlib import Path

source = Path("data/temp/mri")
target = Path("data/mri/images")
target.mkdir(parents=True, exist_ok=True)

# Find all image files
image_extensions = ['.png', '.jpg', '.jpeg', '.dcm']
count = 0

for ext in image_extensions:
    for img_file in source.rglob(f'*{ext}'):
        if img_file.is_file():
            dest = target / img_file.name
            if not dest.exists():
                shutil.copy2(img_file, dest)
                count += 1

print(f"Organized {count} MRI images")
