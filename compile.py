"""Build article.pdf from the Markdown manuscript and References.md."""

import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
KEY = r"[A-Za-z0-9_.:+-]+"


def markdown(filename):
    source = (ROOT / filename).read_text(encoding="utf-8").replace("\u200b", "")
    result = subprocess.run(
        ["pandoc", "-f", "markdown", "-t", "json"],
        input=source, text=True, capture_output=True, check=True,
    )
    return json.loads(result.stdout)


def bibliography():
    entries = {}
    heading = None
    for block in markdown("References.md")["blocks"]:
        if block["t"] == "Header":
            level, _, title = block["c"]
            if heading:
                raise ValueError(f"Missing BibTeX entry for {heading}")
            if level == 2:
                if len(title) != 1 or title[0]["t"] != "Str":
                    raise ValueError("Expected a citation key after ## in References.md")
                heading = title[0]["c"]
        elif block["t"] == "CodeBlock":
            attrs, entry = block["c"]
            if "bibtex" not in attrs[1]:
                continue
            keys = re.findall(rf"(?m)^\s*@\w+\s*{{\s*({KEY})\s*,", entry)
            if not heading or keys != [heading]:
                raise ValueError(f"References.md heading {heading!r} does not match {keys}")
            if heading in entries:
                raise ValueError(f"Duplicate citation key {heading}")
            entries[heading] = entry
            heading = None
    if heading or not entries:
        raise ValueError(f"Missing BibTeX entry in References.md for {heading or 'bibliography'}")
    return entries


def convert_links(nodes, entries):
    """Walk Pandoc inline lists, leaving code, math and ordinary links intact."""
    if isinstance(nodes, dict):
        convert_links(nodes.get("c"), entries)
    elif isinstance(nodes, list):
        for i, node in enumerate(nodes):
            if not isinstance(node, dict) or node.get("t") != "Link":
                convert_links(node, entries)
                continue
            target = node["c"][2][0]
            if not target.startswith("References.md#"):
                if target.startswith("@") or target.lower().startswith("references.md#"):
                    raise ValueError(f"Use References.md#key for citation {target}")
                continue
            key = target.split("#", 1)[1]
            if key not in entries:
                raise ValueError(f"Unknown citation key {key}")
            command = "citet"
            if 0 < i < len(nodes) - 1:
                left, right = nodes[i - 1], nodes[i + 1]
                if (left["t"] == right["t"] == "Str"
                        and left["c"].endswith("(") and right["c"].startswith(")")):
                    left["c"] = left["c"][:-1]
                    right["c"] = right["c"][1:]
                    command = "citep"
                    # Keep the number on the same line as the preceding word.
                    if not left["c"] and i >= 2 and nodes[i - 2]["t"] == "Space":
                        nodes[i - 2] = {"t": "RawInline", "c": ["latex", "~"]}
            nodes[i] = {"t": "RawInline", "c": ["latex", rf"\{command}{{{key}}}"]}


def attach_equations(blocks):
    """Let LaTeX keep a displayed equation with its introductory sentence."""
    result = []
    for block in blocks:
        if block["t"] == "Para" and len(block["c"]) == 1:
            inline = block["c"][0]
            if (inline["t"] == "Math" and inline["c"][0]["t"] == "DisplayMath"
                    and result and result[-1]["t"] == "Para"):
                result[-1]["c"].append(inline)
                continue
        result.append(block)
    return result


def main():
    metadata = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    released = metadata["tool"]["manuscript"]["release-date"]
    dateline = f"{released:%B} {released.day}, {released.year}"
    BUILD.mkdir(exist_ok=True)
    entries = bibliography()
    doc = markdown("index.md")
    doc["meta"]["abstract"] = {"t": "MetaBlocks", "c": markdown("abstract.md")["blocks"]}
    convert_links(doc["blocks"], entries)
    doc["blocks"] = attach_equations(doc["blocks"])
    convert_links(doc["meta"]["abstract"], entries)
    (BUILD / "references.bib").write_text("\n\n".join(entries.values()) + "\n", encoding="utf-8")
    subprocess.run([
        "pandoc", "-f", "json", "-t", "latex", "-s", "--natbib",
        "--bibliography=references.bib", "-V", "biblio-style=unsrtnat",
        "-V", "natbiboptions=numbers,square", "-V", "title=Learning Dynamics",
        "-V", "author=Eric Hermosis", "-V", f"date={dateline}",
        "-V", "fontsize=12pt", "-V", "papersize=a4", "-V", "geometry:margin=3.5cm",
        "--include-in-header", str(ROOT / "layout.tex"),
        "--shift-heading-level-by=-1", "-o", "article.tex",
    ], cwd=BUILD, input=json.dumps(doc), text=True, check=True)

    latex = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "article.tex"]
    for command in (latex, ["bibtex", "article"]):
        subprocess.run(command, cwd=BUILD, stdout=subprocess.PIPE, check=True)
    for _ in range(4):
        subprocess.run(latex, cwd=BUILD, stdout=subprocess.PIPE, check=True)
        log = (BUILD / "article.log").read_text(errors="replace")
        if "Rerun to get" not in log and "undefined citations" not in log:
            break
    else:
        raise ValueError("Cross-references did not stabilize. See build/article.log")
    for line in log.splitlines():
        if "undefined" in line or "Overfull" in line:
            print(line, file=sys.stderr)
    if "undefined citations" in log or "undefined references" in log:
        raise ValueError("Unresolved references in build/article.log")
    shutil.copyfile(BUILD / "article.pdf", ROOT / "article.pdf")
    print("Built article.pdf")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        output = error.stderr or error.stdout or ""
        if isinstance(output, bytes):
            output = output.decode(errors="replace")
        sys.exit(f"{error.cmd[0]} failed\n{output[-2000:]}")
    except (OSError, ValueError) as error:
        sys.exit(str(error))
