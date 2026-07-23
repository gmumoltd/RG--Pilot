import json
import shutil
from pathlib import Path
from typing import Any

import yaml


def read_json(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def read_yaml(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def copy_image_if_present(images_dir: Path, filename: str, output_assets_dir: Path) -> bool:
    """
    Copy a real, locally-available image from images/ into output/assets/.
    Returns True if the file existed and was copied, False otherwise —
    never fabricates or substitutes a stand-in image.
    """
    src = images_dir / filename
    if not src.exists():
        return False
    output_assets_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, output_assets_dir / filename)
    return True


def clean_dir(path: Path, keep: tuple[str, ...] = ()) -> None:
    """Remove generated files from a previous build without touching `keep`."""
    if not path.exists():
        return
    for item in path.iterdir():
        if item.name in keep:
            continue
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()
