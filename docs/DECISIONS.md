# Decisions and deviations from the plan

- 2026-12-11 · Course PDFs stay in `course_material/` (user instruction) instead of `corpus/raw/`; path configurable with `ALEA_COURSE_DIR`.
- 2026-12-11 · Spec lives in `plan/ALEA-build-plan.md` (not `docs/`). The concept paper is absent; nothing depends on it.
- 2026-12-11 · The `.venv` stays inside the repo, which is itself on /goinfre; uv cache, Python installs, HF cache and models go to /goinfre/$USER/.cache and /goinfre/$USER/models.
- 2026-12-11 · Slides without a frame title (most of ch4, some of ch5/ch6) get the current section name from the chapter plan as heading title.
