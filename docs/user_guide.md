# Non-B DNA Motif Detection - User Guide

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Getting Started](#getting-started)
4. [Understanding Non-B DNA Motifs](#understanding-non-b-dna-motifs)
5. [Command-Line Interface](#command-line-interface)
6. [Python API](#python-api)
7. [Output Interpretation](#output-interpretation)
8. [Advanced Usage](#advanced-usage)
9. [Best Practices](#best-practices)
10. [Troubleshooting](#troubleshooting)

## Introduction

Non-B DNA structures are alternative DNA conformations that play crucial roles in:

- **Genomic Instability**: Many non-B DNA structures are associated with mutations
- **Gene Regulation**: Can affect transcription and replication
- **Cancer Biology**: Enriched at breakpoint regions in cancer genomes
- **Evolution**: Sites of recombination and sequence variation

This tool helps identify potential non-B DNA forming sequences in your genomic data.

## Installation

### System Requirements

- Python 3.8 or higher
- 4 GB RAM minimum (8 GB recommended for large genomes)
- Operating Systems: Windows, macOS, Linux

### Installation Steps

```bash
# Install from source
git clone https://github.com/your-org/nonb-dna.git
cd nonb-dna
pip install -e .

# Or install from PyPI (when available)
pip install nonb-dna
```

### Verify Installation

```bash
# Check CLI is working
nonb-dna --help

# Check Python import
python -c "import nonb_dna; print(nonb_dna.__version__)"
```

## Getting Started

### Your First Analysis

1. **Prepare your sequence file** (FASTA format):
```
>chr1_segment
ACGTACGTACGTACGTACGTACGTACGTACGTACGTACGT
GGGGTTTTGGGGTTTTGGGGTTTTGGGGTTTT
```

2. **Run analysis**:
```bash
nonb-dna -seq my_sequence.fasta -out results
```

3. **View results**:
- `results.gff` - GFF2 format for genome browsers
- `results.tsv` - Tab-separated values for spreadsheets

## Understanding Non-B DNA Motifs

### 1. Inverted Repeats (IR) → Cruciforms

**Pattern**: Palindromic sequences (e.g., `ACGT...ACGT` where second is reverse complement)

**Structure**: Can form cruciform (four-way junction) structures

**Parameters**:
- `--minIRrep`: Minimum length of each repeat arm (default: 6)
- `--maxIRspacer`: Maximum loop size between repeats (default: 100)
- `--minIRpercent`: Minimum sequence similarity (default: 75%)

**Example**:
```
Forward:  ACGTACGT----ACGTACGT
          ||||||||    ||||||||
Reverse:  TGCATGCA----TGCATGCA
```

### 2. Mirror Repeats (MR) → Triplex DNA

**Pattern**: Symmetric sequences that can form H-DNA (triplex structures)

**Structure**: Triple-stranded DNA with Hoogsteen base pairing

**Parameters**:
- `--minMRrep`: Minimum repeat length (default: 10)
- `--maxMRspacer`: Maximum spacer (default: 100)
- `--minMRpercent`: Minimum similarity (default: 75%)

### 3. Direct Repeats (DR) → Slipped DNA

**Pattern**: Same sequence repeated in the same orientation

**Structure**: Can form slipped-strand structures during replication

**Parameters**:
- `--minDRrep`: Minimum repeat length (default: 10)
- `--maxDRspacer`: Maximum gap between repeats (default: 100)
- `--minDRpercent`: Minimum similarity (default: 75%)

### 4. G-Quadruplexes (GQ)

**Pattern**: G-rich sequences with pattern `GGG-spacer-GGG-spacer-GGG-spacer-GGG`

**Structure**: Four-stranded structure with G-quartets

**Parameters**:
- `--minGQrep`: Minimum consecutive Gs in each run (default: 3)
- `--maxGQspacer`: Maximum bases between G-runs (default: 7)

**Example**: `GGGTTTGGGTTTGGGTTTGGG`

**Biological Importance**: Found in telomeres, promoters, and regulatory regions

### 5. Z-DNA

**Pattern**: Alternating purines and pyrimidines (especially CG repeats)

**Structure**: Left-handed double helix (vs. right-handed B-DNA)

**Parameters**:
- `--minZlen`: Minimum Z-DNA length (default: 4)
- `--minZKV`: Minimum KV score for Z-forming potential (default: 10.1)

**Example**: `CGCGCGCGCG` or `ATATATATAT`

### 6. Short Tandem Repeats (STR)

**Pattern**: Microsatellites - short units repeated multiple times

**Structure**: Can form hairpins and slipped structures

**Parameters**:
- `--minSTRlen`: Minimum repeat unit length (default: 6)
- `--minSTRnum`: Minimum number of repeats (default: 3)

**Examples**:
- Dinucleotide: `(CA)n` → `CACACACACACA`
- Trinucleotide: `(CAG)n` → `CAGCAGCAGCAG`

### 7. A-Phased Repeats (APR) → Bent DNA

**Pattern**: Periodic A-tracts (runs of As) spaced ~10-11 bp apart

**Structure**: Can induce DNA bending

**Parameters**:
- `--minAPRlen`: Minimum A-tract length (default: 3)
- `--maxAPRspacer`: Maximum spacing between A-tracts (default: 11)
- `--minAPRnum`: Minimum number of A-tracts (default: 3)

**Example**: `AAAACGTACGTAAAACGTACGTAAAA`

## Command-Line Interface

### Basic Usage Pattern

```bash
nonb-dna -seq INPUT.fasta -out OUTPUT_PREFIX [OPTIONS]
```

### Common Workflows

#### 1. Standard Analysis (All Motifs)
```bash
nonb-dna -seq genome.fasta -out results --summary
```

#### 2. Focus on Specific Motifs
```bash
# Only G-quadruplexes and Z-DNA
nonb-dna -seq sequence.fasta -out results \
    --skipIR --skipMR --skipDR --skipSTR --skipAPR
```

#### 3. Sensitive Detection (Lower Thresholds)
```bash
nonb-dna -seq sequence.fasta -out results \
    --minGQrep 2 \
    --minIRrep 4 \
    --minMRrep 8
```

#### 4. Stringent Detection (Higher Thresholds)
```bash
nonb-dna -seq sequence.fasta -out results \
    --minGQrep 5 \
    --minIRrep 10 \
    --minMRpercent 90.0
```

## Python API

### Basic Workflow

```python
from nonb_dna import (
    MotifParameters,
    detect_all_motifs,
    filter_overlaps,
)
from nonb_dna.io import read_fasta
from nonb_dna.output import write_gff, write_tsv

# 1. Load sequence
seq = read_fasta("sequence.fasta")

# 2. Configure parameters
params = MotifParameters()

# 3. Detect motifs
motifs = detect_all_motifs(seq.sequence, params)

# 4. Filter overlaps
motifs = filter_overlaps(motifs)

# 5. Write results
write_gff(motifs, "output.gff", seqid=seq.id)
```

### Advanced API Usage

#### Custom Parameter Configuration

```python
params = MotifParameters(
    # G-Quadruplexes
    min_gq_rep=4,
    max_gq_spacer=10,
    skip_gq=False,
    
    # Inverted Repeats
    min_ir_rep=8,
    max_ir_spacer=50,
    min_ir_percent_match=80.0,
    
    # Skip some analyses
    skip_str=True,
    skip_apr=True,
)

# Validate parameters
params.validate()
```

#### Process Multiple Sequences

```python
from nonb_dna.io import read_multiple_fasta

results = {}

for seq in read_multiple_fasta("sequences.fasta"):
    print(f"Processing {seq.id}...")
    motifs = detect_all_motifs(seq.sequence, params)
    results[seq.id] = motifs
    
    # Write individual outputs
    write_gff(motifs, f"{seq.id}_motifs.gff", seqid=seq.id)
```

#### Filter and Analyze Results

```python
from nonb_dna.filtering import (
    filter_by_type,
    filter_by_length,
    filter_by_strand,
)
from nonb_dna import MOTIF_GQ, MOTIF_IR

# Get only G-quadruplexes
gq_motifs = filter_by_type(motifs, {MOTIF_GQ})

# Get long motifs (>100 bp)
long_motifs = filter_by_length(motifs, min_length=100)

# Get plus strand motifs
plus_strand = filter_by_strand(motifs, '+')

# Combine filters
gq_long = filter_by_length(
    filter_by_type(motifs, {MOTIF_GQ}),
    min_length=50
)
```

## Output Interpretation

### GFF2 Format Fields

```
SeqID Source Type Start End Score Strand Frame Attributes
chr1  nonb   IR   100   200  .     +      .     Loop=10;Repeats=2;Special=1
```

- **SeqID**: Sequence identifier from FASTA header
- **Type**: Motif type (Inverted_Repeat, G_Quadruplex, etc.)
- **Start/End**: 1-based coordinates
- **Strand**: + (forward) or - (reverse complement)
- **Loop**: Size of spacer/loop in repeat structures
- **Repeats**: Number of repetitions
- **Special**: 1 if classified as Cruciform/Triplex/Slipped

### TSV Format

Easy to import into Excel, R, or Python pandas:

```python
import pandas as pd

# Load TSV results
df = pd.read_csv("results.tsv", sep='\t')

# Count motifs by type
print(df['MotifType'].value_counts())

# Get statistics
print(df['Length'].describe())

# Filter special subsets
special = df[df['Special'] == 1]
```

## Advanced Usage

### Batch Processing

```python
import glob
from pathlib import Path

# Process all FASTA files in directory
for fasta_file in glob.glob("sequences/*.fasta"):
    name = Path(fasta_file).stem
    print(f"Processing {name}...")
    
    seq = read_fasta(fasta_file)
    motifs = detect_all_motifs(seq.sequence, params)
    
    write_gff(motifs, f"results/{name}.gff", seqid=seq.id)
```

### Integration with BioPython

```python
from Bio import SeqIO
from nonb_dna import detect_all_motifs, MotifParameters

params = MotifParameters()

# Process GenBank file
for record in SeqIO.parse("genome.gbk", "genbank"):
    sequence = str(record.seq)
    motifs = detect_all_motifs(sequence, params)
    print(f"{record.id}: {len(motifs)} motifs found")
```

## Best Practices

### 1. Parameter Selection

- **Start with defaults**: Good balance for most sequences
- **Adjust for GC content**: GC-rich genomes may need higher GQ thresholds
- **Consider sequence length**: Very long sequences may benefit from higher thresholds

### 2. Performance Optimization

- **Skip unused analyses**: Use `--skip*` flags to disable unwanted motif types
- **Process in batches**: Split large genomes into manageable chunks
- **Use appropriate thresholds**: Higher thresholds = faster processing

### 3. Result Interpretation

- **Consider biological context**: Not all predicted motifs will form in vivo
- **Check special subsets**: These have stronger evidence for structure formation
- **Validate important findings**: Use wet-lab methods for critical results

### 4. Quality Control

```python
# Check for suspicious results
def validate_results(motifs):
    # Very high density might indicate parameter issues
    if len(motifs) > 10000:
        print("Warning: Very high motif count")
    
    # Check for reasonable size distribution
    lengths = [m.length for m in motifs]
    avg_length = sum(lengths) / len(lengths)
    if avg_length < 10:
        print("Warning: Motifs seem very short")
```

## Troubleshooting

### Common Issues

#### 1. "No motifs detected"

**Causes**:
- Thresholds too stringent
- Sequence lacks non-B DNA forming potential
- Wrong strand analyzed

**Solutions**:
```bash
# Lower thresholds
nonb-dna -seq sequence.fasta -out results \
    --minGQrep 2 \
    --minIRrep 4

# Ensure both strands processed (default)
```

#### 2. "Too many motifs"

**Causes**:
- Thresholds too permissive
- Repetitive sequence
- Overlapping motifs not filtered

**Solutions**:
```python
# Use stricter filtering
motifs = filter_overlaps(motifs, method="included")

# Apply length filters
from nonb_dna.filtering import filter_by_length
motifs = filter_by_length(motifs, min_length=50)
```

#### 3. Memory Issues

**Solutions**:
- Process sequences in chunks
- Increase system memory
- Skip unnecessary motif types

```python
# Process in chunks
chunk_size = 1000000  # 1 Mb
for i in range(0, len(sequence), chunk_size):
    chunk = sequence[i:i+chunk_size]
    chunk_motifs = detect_all_motifs(chunk, params)
```

### Getting Help

- Check documentation: `docs/` directory
- Search issues: GitHub issue tracker
- Ask questions: Open a new issue with `[question]` tag

---

For more information, see the [API Reference](api_reference.md) and [Examples](examples.md).
