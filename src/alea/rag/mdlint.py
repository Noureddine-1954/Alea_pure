"""Structural lint of the transcribed course Markdown: headings and LaTeX formulas."""

import re

HEADING = re.compile(r"^## \[(ch(\d)-s(\d+))\] (.+)$", re.M)
DISPLAY = re.compile(r"\$\$(.+?)\$\$", re.S)
INLINE = re.compile(r"(?<![\\$])\$(?!\$)(.+?)(?<![\\$])\$")


def slide_ids(text: str) -> list[str]:
    return [m.group(1) for m in HEADING.finditer(text)]


def formulas(text: str) -> list[str]:
    """Display formulas, then inline formulas in what remains."""
    out = DISPLAY.findall(text)
    rest = DISPLAY.sub(" ", text).replace(r"\$", "")
    return out + INLINE.findall(rest)


def lint_formula(f: str) -> list[str]:
    errs = []
    depth = 0
    for ch in re.sub(r"\\[{}]", "", f):
        depth += {"{": 1, "}": -1}.get(ch, 0)
        if depth < 0:
            errs.append("unbalanced '}'")
            break
    if depth > 0:
        errs.append("unbalanced '{'")
    if len(re.findall(r"\\left\b", f)) != len(re.findall(r"\\right\b", f)):
        errs.append("\\left/\\right mismatch")
    if re.findall(r"\\begin\{(\w+)\}", f) != re.findall(r"\\end\{(\w+)\}", f):
        errs.append("\\begin/\\end mismatch")
    if "$" in f:
        errs.append("stray '$'")
    return errs


def lint(text: str) -> list[str]:
    errs = []
    body = DISPLAY.sub(" ", text).replace(r"\$", "")
    if body.count("$") % 2:
        errs.append("odd number of inline '$'")
    for f in formulas(text):
        errs += [f"{e}: {f[:60]}" for e in lint_formula(f)]
    return errs
