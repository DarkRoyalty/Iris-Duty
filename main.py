from __future__ import annotations

import os
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UPSTREAM_TAG = "v1.3.2"
ARCHIVE_URL = f"https://codeload.github.com/dutydev/IDM/zip/refs/tags/{UPSTREAM_TAG}"


def prepare_upstream() -> None:
    """Download the pinned official IDM source on first start."""
    package_dir = ROOT / "idm"
    vkapi_dir = ROOT / "vkapi"
    database_file = ROOT / "database.json"

    if package_dir.exists() and vkapi_dir.exists():
        if not database_file.exists():
            example = ROOT / "database.json.example"
            if example.exists():
                shutil.copyfile(example, database_file)
        return

    print(f"Загружаю официальный IDM {UPSTREAM_TAG}...")
    with tempfile.TemporaryDirectory() as temp_dir:
        archive_path = Path(temp_dir) / "idm.zip"
        request = urllib.request.Request(
            ARCHIVE_URL,
            headers={"User-Agent": "DarkRoyalty-Iris-Duty/1.0"},
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            archive_path.write_bytes(response.read())

        with zipfile.ZipFile(archive_path) as archive:
            archive.extractall(temp_dir)

        extracted = next(
            (p for p in Path(temp_dir).iterdir() if p.is_dir() and p.name.startswith("IDM-")),
            None,
        )
        if extracted is None:
            raise RuntimeError("В архиве IDM не найдена папка проекта.")

        for name in ("idm", "vkapi"):
            source = extracted / name
            if not source.exists():
                raise RuntimeError(f"В официальном архиве отсутствует папка {name}.")
            target = ROOT / name
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(source, target)

        example = extracted / "database.json.example"
        if not database_file.exists() and example.exists():
            shutil.copyfile(example, database_file)

    print("Официальный исходный код IDM подготовлен.")


prepare_upstream()

from idm import app  # noqa: E402

# Health endpoint for hosting uptime checks.
@app.route("/health")
def health():
    return {"status": "ok", "service": "Iris Duty Manager"}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port, debug=False)
