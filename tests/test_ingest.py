import pytest

from alea.rag.ingest import EXPECTED, all_chapters, course_dir


@pytest.mark.skipif(not (course_dir() / "Chapitre1.pdf").exists(), reason="course PDFs absent")
def test_dedupe_counts():
    slides = all_chapters()
    assert {c: len(s) for c, s in slides.items()} == EXPECTED
    for c, ss in slides.items():
        assert [s.number for s in ss] == list(range(1, EXPECTED[c] + 1))
