"""Validate the public snapshot, build an allowlisted ZIP, test after extraction."""

import argparse
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

BASE = Path(__file__).resolve().parents[1]
PUBLIC = BASE / "output/github/batched-read-once-dnf"
ARCHIVE = BASE / "output/batched-read-once-dnf-github.zip"
FILES = {
    ".gitignore", "README.md", "README.en.md", "lean-toolchain",
    "demo.py", "verify.py", "docs/example.svg", "checks/axioms.txt",
    "checks/verification.txt",
    *("docs/" + title + ".md" for title in (
        "algorithms", "cost", "deadline", "extensions", "model",
        "references", "rounds", "verification")),
    *("checks/check_" + name + ".py" for name in (
        "batched_bellman", "near_serial", "observations",
        "residual_partition_dp", "stopped_transcripts", "two_round_sweep")),
    *("checks/" + name + "_results.txt" for name in (
        "batched_bellman", "near_serial", "residual_partition",
        "stopped_transcript", "two_round_frontier")),
    *("lean/BatchedReadOnceDNF" + name + ".lean" for name in (
        "", "Deadline", "Exchange", "Last", "ResidualExchange", "Windows")),
}


def audit():
    blocked = re.compile(
        r"/Users/|/private/|/var/folders/|/tmp/|/home/|CCF|投稿|征稿|匿名|"
        r"NEXT_TASK|AGENTS\.md|manuscript/|\.tex\b|SODA|FOCS|STOC\b|"
        r"\b(?:FIXME|TODO)\b", re.I)
    links = 0
    formulas = []
    for name in sorted(FILES):
        p = PUBLIC / name
        assert p.is_file() and not p.is_symlink() and p.resolve() == p, name
        content = p.read_text(encoding="utf-8")
        assert not blocked.search(content), (name, blocked.search(content))
        if name.startswith("lean/") or name == "lean-toolchain":
            assert content == (BASE / name).read_text(), name
        if not name.endswith(".md"):
            continue
        assert content.count("~~~") % 2 == 0
        for href in re.findall(r"\]\(([^)]+)\)", content):
            if href.startswith("https://"):
                continue
            target = (p.parent / href).resolve().relative_to(PUBLIC)
            assert target.as_posix() in FILES, (name, href)
            links += 1
        cols = 0
        display = False
        for line in content.splitlines():
            if line.startswith("|"):
                assert line.endswith("|") and cols in (0, line.count("|")), line
                cols = line.count("|")
            else:
                cols = 0
            if line == "$$":
                display = not display
            elif not display:
                assert line.count("$") % 2 == 0, line
        assert not display, name
        formulas += re.findall(r"\$\$[\s\S]*?\$\$|\$[^$\n]+\$", content)
    ElementTree.parse(PUBLIC / "docs/example.svg")
    print(f"{len(FILES)} approved files, {links} relative links, {len(formulas)} formulas.")
    return formulas


def check_tex(formulas, root):
    # Optional local syntax check. No TeX dependency in the exported project.
    body = "\n\n".join(r"\[" + s[2:-2] + r"\]" if s.startswith("$$")
                       else s for s in formulas)
    source = root / "expressions.tex"
    source.write_text(r"""\documentclass{article}
\usepackage{amsmath,amssymb}
\begin{document}
""" + body + "\n" + r"\end{document}")
    result = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                             "-draftmode", source.name], cwd=root,
                            text=True, stdout=subprocess.PIPE)
    if result.returncode:
        raise SystemExit(result.stdout[-2000:])
    print("Extracted TeX expressions parsed in draft mode.")


def main():
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", metavar="EXECUTABLE")
    parser.add_argument("--check-tex", action="store_true")
    args = parser.parse_args()
    formulas = audit()
    with TemporaryDirectory() as folder:
        root = Path(folder)
        if args.check_tex:
            check_tex(formulas, root)
        candidate = ARCHIVE.with_suffix(".zip.tmp")
        with ZipFile(candidate, "w") as out:
            for name in sorted(FILES):
                info = ZipInfo(PUBLIC.name + "/" + name)
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                out.writestr(info, (PUBLIC / name).read_bytes(), compress_type=ZIP_DEFLATED)
        with ZipFile(candidate) as package:
            assert package.testzip() is None
            package.extractall(root)
        checkout = root / PUBLIC.name
        for name in FILES:
            assert (checkout / name).read_bytes() == (PUBLIC / name).read_bytes()
        print("Testing the extracted ZIP.", flush=True)
        subprocess.run([sys.executable, "-E", "-B", "demo.py", "1", "3", "4"],
                       cwd=checkout, check=True)
        command = [sys.executable, "-E", "-B", "verify.py"]
        if args.lean:
            command += ["--lean", args.lean]
        subprocess.run(command, cwd=checkout, check=True)
        candidate.replace(ARCHIVE)
    print(sha256(ARCHIVE.read_bytes()).hexdigest(), ARCHIVE.name)


if __name__ == "__main__":
    main()
