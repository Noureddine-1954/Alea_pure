"""Course PDF ingestion: dedupe Beamer overlays and render kept slides to PNG."""

import os
import re
from dataclasses import dataclass
from pathlib import Path

import pymupdf

from alea import ROOT

FOOTER = re.compile(r"(\d+)\s*/\s*(\d+)\s*$")
EXPECTED = {1: 62, 2: 41, 3: 22, 4: 46, 5: 35, 6: 71}


def course_dir() -> Path:
    return Path(os.environ.get("ALEA_COURSE_DIR") or ROOT / "course_material")


@dataclass
class Slide:
    chapter: int
    number: int  # k in the "k / N" footer
    page: int  # 0-based page index of the last overlay build

    @property
    def id(self) -> str:
        return f"ch{self.chapter}-s{self.number}"


def dedupe(pdf: Path, chapter: int) -> list[Slide]:
    """Keep the last build of each slide number (footer "k / N").

    A page with no footer (title page) counts as slide 1 if it comes first,
    otherwise as another build of the previous slide.
    """
    last: dict[int, int] = {}
    k = 0
    with pymupdf.open(pdf) as doc:
        for i, page in enumerate(doc):
            m = FOOTER.search(page.get_text().strip())
            k = int(m.group(1)) if m else max(k, 1)
            last[k] = i
    return [Slide(chapter, k, p) for k, p in sorted(last.items())]


def render(pdf: Path, slides: list[Slide], out: Path, zoom: float = 2.0) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    with pymupdf.open(pdf) as doc:
        for s in slides:
            p = out / f"{s.id}.png"
            doc[s.page].get_pixmap(matrix=pymupdf.Matrix(zoom, zoom)).save(p)
            paths.append(p)
    return paths


def all_chapters() -> dict[int, list[Slide]]:
    return {c: dedupe(course_dir() / f"Chapitre{c}.pdf", c) for c in EXPECTED}
