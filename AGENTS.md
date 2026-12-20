# Markdown flavor

## Citations & Bibliography

### In-text citations

Link to the bibliography file using the citation key as the URL fragment. The placement of parentheses distinguishes the two citation styles.

**Narrative citations** make the author part of the sentence.

```md
As shown by [Callen, 2006](References.md#callen2006thermodynamics), entropy reaches a maximum at equilibrium.
```

**Parenthetical citations** enclose the entire link in parentheses.

```md
The fundamental relation contains all thermodynamic information about a system ([Callen, 2006](References.md#callen2006thermodynamics)).
```

### Bibliography format

Store entries in `References.md`. Give each entry a level-two heading that exactly matches the key in the fenced BibTeX block below it.

````md
## callen2006thermodynamics

```bibtex
@book{callen2006thermodynamics,
  title={Thermodynamics \& an Introduction to Thermostatistics},
  author={Callen, Herbert B},
  year={2006},
  publisher={John Wiley \& Sons}
}
```
````

### How it works

- **Navigation.** Follow a citation link to jump to its heading in the bibliography. Editors that support Markdown heading completion can suggest keys after you type `#`.
- **Compilation.** The compiler converts citation links into LaTeX citation commands and collects the fenced BibTeX entries into a `.bib` file.
