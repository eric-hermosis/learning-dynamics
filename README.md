# Learning Dynamics

<a href="https://doi.org/10.5281/zenodo.18071680">
  <img src="https://zenodo.org/badge/1123506997.svg" alt="DOI">
</a>

This work presents a fundamental theory of artificial learning that provides a unifying framework for understanding and designing optimization algorithms. It interprets learning as a thermodynamic process in which models evolve according to the information they receive. Using geometric and Hamiltonian formalisms, we derive evolution equations that describe this process and offer a physically grounded perspective on learning dynamics.

## Building the PDF

Run `python3 compile.py` from the project directory. The script requires Python 3.11 or later, Pandoc, pdfLaTeX and BibTeX with natbib, unsrtnat, titlesec and Latin Modern installed. It uses only the Python standard library. PDF typography and spacing are defined in [layout.tex](layout.tex). The title page uses the manuscript release date from `pyproject.toml`. Keep the date and project version in sync with `CITATION.cff` and `CHANGELOG.md` for each release.

The script combines `abstract.md` and `index.md`, extracts the BibTeX entries from [References.md](References.md) into `build/references.bib`, and writes [article.pdf](article.pdf). Intermediate files and logs stay in `build/`.

Follow [AGENTS.md](AGENTS.md) when adding citations. GitHub displays the author and year from the link text. The PDF numbers references in order of first citation. A bare link produces a narrative citation such as `Callen [1]` and a link enclosed in parentheses produces `[1]`.

## Versions

This project is maintained as a **versioned research work**. Major updates such as new theoretical developments, corrections, or experimental validation are released as new versions and archived on Zenodo.

All versions share the same **concept DOI**:

https://doi.org/10.5281/zenodo.18071680

The concept DOI always resolves to the **latest version** of the work. Individual releases archived on Zenodo receive their own version-specific DOIs to ensure reproducibility.

## Citation

To cite the **work in general, including all versions**, use the concept DOI:

https://doi.org/10.5281/zenodo.18071680

```bibtex
@misc{hermosis2025learning,
  author       = {Eric Hermosis},
  title        = {Learning Dynamics},
  year         = {2025},
  doi          = {10.5281/zenodo.18071680},
  publisher    = {Zenodo}
}
```
