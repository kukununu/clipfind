"""Install publisher-pinned E5 search weights, without sending any transcript."""

from __future__ import annotations

import hashlib
import os
import shutil
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

from clip_search import _embed_dir

REPO = "intfloat/multilingual-e5-small"
REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
FILES = (
    (
        "onnx/model.onnx",
        "model.onnx",
        470268510,
        "ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665",
    ),
    (
        "tokenizer.json",
        "tokenizer.json",
        17082730,
        "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
    ),
)


def main():
    target = _embed_dir().expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="search-model-", dir=target) as scratch:
        for remote, name, nbytes, expected in FILES:
            actual = target / name
            if actual.exists():
                with actual.open("rb") as f:
                    if hashlib.file_digest(f, "sha256").hexdigest() != expected:
                        raise RuntimeError(
                            f"Сақталған {name} файлының бақылау сомасы сәйкес келмейді: {actual}"
                        )
                print(f"Файл тексерілді: {name}")
                continue
            if shutil.disk_usage(target).free < nbytes + 32 * 1024 * 1024:
                raise RuntimeError(
                    "Мағына бойынша іздеу моделіне дискіде орын жетпейді."
                )
            download = Path(scratch) / name
            url = f"https://huggingface.co/{REPO}/resolve/{REVISION}/{remote}?download=true"
            h = hashlib.sha256()
            total = 0
            with (
                urlopen(
                    Request(url, headers={"User-Agent": "ClipFind-Model-Setup/1.0"}),
                    timeout=75,
                ) as r,
                download.open("wb") as out,
            ):
                while block := r.read(1024 * 1024):
                    total += len(block)
                    if total > nbytes:
                        raise RuntimeError(f"Файл көлемі сәйкес келмейді: {name}")
                    h.update(block)
                    out.write(block)
            if total != nbytes or h.hexdigest() != expected:
                raise RuntimeError(
                    f"Файл көлемі немесе SHA-256 мәні сәйкес келмейді: {name}"
                )
            os.replace(download, actual)
            print(f"Файл орнатылып, тексерілді: {name}")


if __name__ == "__main__":
    main()
