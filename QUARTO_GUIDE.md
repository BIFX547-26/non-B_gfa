# Rendering the Quarto Document

This directory contains a Quarto document (`README.qmd`) that can be rendered into multiple formats.

## Prerequisites

Install Quarto from: https://quarto.org/docs/get-started/

```bash
# Verify installation
quarto --version
```

## Rendering Options

### Render to HTML (Recommended)

```bash
quarto render README.qmd --to html
```

This creates `README.html` with:
- Interactive table of contents
- Syntax-highlighted code blocks
- Responsive design
- Custom styling from `styles.css`

### Render to PDF

```bash
quarto render README.qmd --to pdf
```

**Requirements**: 
- LaTeX distribution (TinyTeX recommended)
- Install with: `quarto install tinytex`

### Render to Word Document

```bash
quarto render README.qmd --to docx
```

This creates `README.docx` compatible with Microsoft Word.

### Render to All Formats

```bash
quarto render README.qmd
```

This renders all formats specified in the YAML header.

## Preview in Browser

```bash
quarto preview README.qmd
```

This opens a live preview in your browser that auto-refreshes when you save changes.

## File Structure

```
non-B-gfa/
├── README.qmd           # Quarto source document
├── README.md            # Original markdown (unchanged)
├── styles.css           # Custom CSS styling
├── references.bib       # Bibliography file
└── QUARTO_GUIDE.md      # This file
```

## Customization

### Modify Themes

Edit the YAML header in `README.qmd`:

```yaml
format:
  html:
    theme: cosmo  # Options: cosmo, flatly, darkly, etc.
```

### Modify Styling

Edit `styles.css` to customize:
- Colors
- Fonts
- Table appearance
- Code block styling

### Add Citations

Add entries to `references.bib` and cite in the document:

```markdown
This is based on research [@nonb_structures].
```

## Output Files

After rendering, you'll have:

- `README.html` - Web page version
- `README.pdf` - PDF document
- `README.docx` - Word document

## Learn More

- Quarto Documentation: https://quarto.org/docs/guide/
- Quarto Gallery: https://quarto.org/docs/gallery/
