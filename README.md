# nonb-dna: Non-B DNA Motif Detection

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A Python package for detecting non-B DNA forming motifs in genomic sequences. This package refactors and extends the original C-based [non-B_gfa tool](https://nonb-abcc.ncifcrf.gov/apps/site/default) developed at NCI-Frederick/Frederick National Lab.

## 📚 Quick Links

- **Getting started?** → See [QUICK_RUN.md](QUICK_RUN.md)
- **Having errors?** → See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- **Building from source?** → See [docs/BUILD_QUICK_START.md](docs/BUILD_QUICK_START.md)

## Overview

Non-B DNA structures are alternative DNA conformations that differ from the standard B-form double helix. These structures play important roles in genomic instability, mutagenesis, and gene regulation. This package identifies seven types of non-B DNA motifs:

| Motif Type | Description | Biological Significance |
|------------|-------------|------------------------|
| **Inverted Repeats (IR)** | Palindromic sequences | Can form cruciform structures |
| **Mirror Repeats (MR)** | Symmetric sequences | Can form triplex DNA (H-DNA) |
| **Direct Repeats (DR)** | Tandem repeats | Can form slipped-strand DNA |
| **G-Quadruplexes (GQ)** | G-rich sequences | Four-stranded structures, regulatory elements |
| **Z-DNA** | Alternating purines/pyrimidines | Left-handed double helix |
| **Short Tandem Repeats (STR)** | Microsatellites | Genomic instability hotspots |
| **A-Phased Repeats (APR)** | Periodic A-tracts | Can form bent DNA |

## Installation

### From Source

```bash
# Clone the repository
git clone https://github.com/your-org/nonb-dna.git
cd nonb-dna

# Install the Python package
pip install -e .

# Build C extensions for full functionality (requires GCC)
python nonb_dna/_c_extensions/build_c.py
```

**Note**: The package works without C extensions, but motif detection requires them. See [BUILD_QUICK_START.md](docs/BUILD_QUICK_START.md) for GCC installation instructions.

### Using pip (when published)

```bash
pip install nonb-dna
```

## Quick Start

### Try it Now!

An example FASTA file and run scripts are included in the repository:

```bash
# On Windows - double-click run_example.bat or run:
run_example.bat

# On Linux/Mac:
bash run_example.sh
```

Or manually:

```bash
# Run with the included example file
nonb-dna -seq example_sequence.fasta -out example_results --summary
```

### Command-Line Usage

**Note:** Replace `your_sequence.fasta` with your actual FASTA file path.

```bash
# Basic usage
nonb-dna -seq your_sequence.fasta -out results

# Skip specific motif types
nonb-dna -seq your_sequence.fasta -out results --skipGQ --skipSTR

# Customize parameters
nonb-dna -seq your_sequence.fasta -out results \
    --minGQrep 4 \
    --maxGQspacer 10 \
    --minIRrep 8 \
    --summary
```

### Python API Usage

```python
from nonb_dna import (
    MotifParameters,
    detect_all_motifs,
    filter_overlaps,
    classify_subset_motifs,
)
from nonb_dna.io import read_fasta
from nonb_dna.output import write_gff, write_tsv, print_motif_table

# Read FASTA sequence
sequence = read_fasta("my_sequence.fasta")

# Configure detection parameters
params = MotifParameters(
    min_gq_rep=3,
    max_gq_spacer=7,
    min_ir_rep=6,
    skip_str=True,  # Skip short tandem repeats
)

# Detect all motifs
motifs = detect_all_motifs(sequence.sequence, params)

# Filter overlapping motifs
motifs = filter_overlaps(motifs, method="centered")

# Classify special subsets (Cruciform, Triplex, Slipped)
motifs = classify_subset_motifs(motifs)

# Display results
print_motif_table(motifs)

# Write output files
write_gff(motifs, "output.gff", seqid=sequence.id)
write_tsv(motifs, "output.tsv", seqid=sequence.id)
```

## Features

### Core Functionality

- **7 Motif Detection Algorithms**: Implements all detection methods from the original C tool
- **Flexible Configuration**: Customizable thresholds and parameters for each motif type
- **Multiple Output Formats**: GFF2 and TSV output compatible with genomic analysis tools
- **Overlap Filtering**: Two methods for handling overlapping motifs (centered vs. included)
- **Subset Classification**: Identifies special subsets (Cruciform, Triplex, Slipped DNA)
- **Both Strands**: Analyzes both forward and reverse complement strands

### Python Advantages

- **Easy Integration**: Use as a library in your Python bioinformatics pipelines
- **BioPython Compatible**: Seamless integration with BioPython for sequence handling
- **Modern Packaging**: Standard Python package with pip installation
- **Comprehensive Testing**: Unit and integration tests for all components
- **Type Hints**: Full type annotations for better IDE support
- **Extensible**: Easy to extend with custom motif detection algorithms

## Command-Line Options

### Required Arguments

- `-seq, --sequence`: Input FASTA sequence file
- `-out, --output`: Output prefix for result files

### G-Quadruplex Parameters

- `--minGQrep`: Minimum G-run length (default: 3)
- `--maxGQspacer`: Maximum spacer between G-runs (default: 7)
- `--maxGQbulge`: Maximum bulge size (default: 1)
- `--skipGQ`: Skip G-quadruplex detection

### Mirror Repeat Parameters

- `--minMRrep`: Minimum mirror repeat length (default: 10)
- `--maxMRspacer`: Maximum spacer (default: 100)
- `--minMRpercent`: Minimum percent match (default: 75.0)
- `--skipMR`: Skip mirror repeat detection

### Inverted Repeat Parameters

- `--minIRrep`: Minimum inverted repeat length (default: 6)
- `--maxIRspacer`: Maximum spacer (default: 100)
- `--minIRpercent`: Minimum percent match (default: 75.0)
- `--skipIR`: Skip inverted repeat detection

### Direct Repeat Parameters

- `--minDRrep`: Minimum direct repeat length (default: 10)
- `--maxDRspacer`: Maximum spacer (default: 100)
- `--minDRpercent`: Minimum percent match (default: 75.0)
- `--skipDR`: Skip direct repeat detection

### Short Tandem Repeat Parameters

- `--minSTRlen`: Minimum STR unit length (default: 6)
- `--minSTRnum`: Minimum number of repeats (default: 3)
- `--skipSTR`: Skip STR detection

### Z-DNA Parameters

- `--minZlen`: Minimum Z-DNA length (default: 4)
- `--minZKV`: Minimum KV score (default: 10.1)
- `--skipZ`: Skip Z-DNA detection

### A-Phased Repeat Parameters

- `--minAPRlen`: Minimum A-tract length (default: 3)
- `--maxAPRspacer`: Maximum spacer (default: 11)
- `--minAPRnum`: Minimum number of A-tracts (default: 3)
- `--skipAPR`: Skip A-phased repeat detection

### Output Options

- `--no-gff`: Do not write GFF output file
- `--no-tsv`: Do not write TSV output file
- `--summary`: Print summary statistics

## Output Formats

### GFF2 Format

Standard GFF2 format compatible with genome browsers and analysis tools:

```
##gff-version 2
##source nonb_dna
##date 2026-04-02
##sequence-region chr1
chr1    nonb_dna    Inverted_Repeat    100    200    .    +    .    Loop=10;Repeats=2
chr1    nonb_dna    G_Quadruplex       500    550    .    +    .    Loop=5;Repeats=4
```

### TSV Format

Tab-separated values for easy import into spreadsheets:

```
SeqID   MotifType          Start  End    Length  Strand  Loop/Spacer  NumRepeats  Score  Special
chr1    Inverted_Repeat    100    200    100     +       10           2           0      0
chr1    G_Quadruplex       500    550    50      +       5            4           0      0
```

## Examples

### Example 1: Detect G-Quadruplexes Only

```python
from nonb_dna import MotifParameters, find_g_quadruplexes
from nonb_dna.io import read_fasta

seq = read_fasta("sequence.fasta")
params = MotifParameters(
    min_gq_rep=4,
    max_gq_spacer=10,
)

gq_motifs = find_g_quadruplexes(seq.sequence, params)
print(f"Found {len(gq_motifs)} G-quadruplexes")
```

### Example 2: Filter by Motif Type

```python
from nonb_dna import detect_all_motifs, MOTIF_IR, MOTIF_MR
from nonb_dna.filtering import filter_by_type

# Detect all motifs
all_motifs = detect_all_motifs(sequence, params)

# Keep only IR and MR
filtered = filter_by_type(all_motifs, {MOTIF_IR, MOTIF_MR})
```

### Example 3: Custom Analysis Pipeline

```python
from nonb_dna import *
from nonb_dna.io import read_multiple_fasta

# Process multiple sequences
for seq in read_multiple_fasta("sequences.fasta"):
    print(f"\nAnalyzing {seq.id}...")
    
    # Detect motifs
    motifs = detect_all_motifs(seq.sequence, params)
    
    # Filter by length
    from nonb_dna.filtering import filter_by_length
    long_motifs = filter_by_length(motifs, min_length=100)
    
    # Write results
    write_gff(long_motifs, f"{seq.id}_results.gff", seqid=seq.id)
```

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=nonb_dna --cov-report=html

# Run specific test file
pytest tests/test_sequence.py

# Run with verbose output
pytest -v
```

## Documentation

- **User Guide**: See `docs/user_guide.md` for detailed usage instructions
- **API Reference**: See `docs/api_reference.md` for complete API documentation
- **Examples**: See `docs/examples.md` for more usage examples

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes with tests
4. Run the test suite (`pytest`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## Citation

If you use this tool in your research, please cite:

```
Non-B DNA Motif Detection Tool
NCI-Frederick/Frederick National Lab
https://nonb-abcc.ncifcrf.gov/apps/site/default
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Original C implementation by NCI-Frederick/Frederick National Lab
- Based on research in non-B DNA structures and genomic instability
- Python refactoring and packaging by GitHub Copilot

## Links

- **Original Tool**: https://nonb-abcc.ncifcrf.gov/apps/site/default
- **Repository**: https://github.com/your-org/nonb-dna
- **Documentation**: https://nonb-dna.readthedocs.io
- **Issue Tracker**: https://github.com/your-org/nonb-dna/issues

## Support

For questions, bug reports, or feature requests:

- Open an issue on GitHub
- Email: support@your-org.com
- Documentation: See `docs/` directory

---

**Version**: 1.0.0  
**Last Updated**: April 2026  
**Status**: Beta Release
