# API Reference

Complete API documentation for the nonb_dna package.

## Core Modules

### nonb_dna.config

Configuration and data structures for motif detection.

#### MotifParameters

```python
class MotifParameters:
    """Configuration parameters for non-B DNA motif detection."""
```

**Attributes**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `min_gq_rep` | int | 3 | Minimum G-run length for G-quadruplexes |
| `max_gq_spacer` | int | 7 | Maximum spacer between G-runs |
| `max_gq_bulge` | int | 1 | Maximum bulge size in G-runs |
| `skip_gq` | bool | False | Skip G-quadruplex detection |
| `min_mr_rep` | int | 10 | Minimum mirror repeat half-length |
| `max_mr_spacer` | int | 100 | Maximum spacer for mirror repeats |
| `min_mr_percent_match` | float | 75.0 | Minimum % match for mirror repeats |
| `skip_mr` | bool | False | Skip mirror repeat detection |
| `min_ir_rep` | int | 6 | Minimum inverted repeat half-length |
| `max_ir_spacer` | int | 100 | Maximum spacer for inverted repeats |
| `min_ir_percent_match` | float | 75.0 | Minimum % match for inverted repeats |
| `skip_ir` | bool | False | Skip inverted repeat detection |
| `min_dr_rep` | int | 10 | Minimum direct repeat length |
| `max_dr_spacer` | int | 100 | Maximum spacer for direct repeats |
| `min_dr_percent_match` | float | 75.0 | Minimum % match for direct repeats |
| `skip_dr` | bool | False | Skip direct repeat detection |
| `min_str_len` | int | 6 | Minimum STR unit length |
| `min_str_num` | int | 3 | Minimum number of STR repeats |
| `skip_str` | bool | False | Skip STR detection |
| `min_zdna_len` | int | 4 | Minimum Z-DNA length |
| `min_zdna_kv` | float | 10.1 | Minimum KV score for Z-DNA |
| `skip_zdna` | bool | False | Skip Z-DNA detection |
| `min_apr_len` | int | 3 | Minimum A-tract length |
| `max_apr_spacer` | int | 11 | Maximum A-tract spacing |
| `min_apr_num` | int | 3 | Minimum number of A-tracts |
| `skip_apr` | bool | False | Skip A-phased repeat detection |

**Methods**:

```python
def validate() -> None:
    """Validate parameter values. Raises ValueError if invalid."""
```

#### MotifResult

```python
class MotifResult:
    """Represents a detected non-B DNA motif."""
```

**Attributes**:

| Attribute | Type | Description |
|-----------|------|-------------|
| `motif_type` | str | Type of motif (use constants: MOTIF_IR, MOTIF_MR, etc.) |
| `start` | int | Start position (1-based) |
| `end` | int | End position (1-based, inclusive) |
| `length` | int | Total length of motif |
| `strand` | str | '+' for forward, '-' for reverse |
| `loop` | int | Size of loop/spacer in repeat structures |
| `num_repeats` | int | Number of repetitions |
| `sequence` | str | DNA sequence of the motif (optional) |
| `score` | float | Quality/confidence score (optional) |
| `special` | bool | True if special subset (Cruciform/Triplex/Slipped) |

**Methods**:

```python
def to_gff_line(seqid: str, source: str = "nonb_dna") -> str:
    """Convert motif to GFF2 format line."""

def to_tsv_line(seqid: str) -> str:
    """Convert motif to TSV format line."""
```

#### Constants

```python
MOTIF_IR = "Inverted_Repeat"
MOTIF_MR = "Mirror_Repeat"
MOTIF_DR = "Direct_Repeat"
MOTIF_GQ = "G_Quadruplex"
MOTIF_ZDNA = "Z_DNA"
MOTIF_STR = "Short_Tandem_Repeat"
MOTIF_APR = "A_Phased_Repeat"

SUBSET_CRUCIFORM = "Cruciform"
SUBSET_TRIPLEX = "Triplex"
SUBSET_SLIPPED = "Slipped"
```

---

### nonb_dna.motif_detection

Core motif detection algorithms.

#### detect_all_motifs

```python
def detect_all_motifs(sequence: str, params: MotifParameters) -> List[MotifResult]:
    """
    Run all enabled motif detection functions on a sequence.
    
    Args:
        sequence: DNA sequence string (A, C, G, T)
        params: MotifParameters with detection thresholds
    
    Returns:
        Combined sorted list of all detected motifs
    
    Example:
        >>> seq = read_fasta("seq.fasta")
        >>> params = MotifParameters()
        >>> motifs = detect_all_motifs(seq.sequence, params)
    """
```

#### find_inverted_repeats

```python
def find_inverted_repeats(sequence: str, params: MotifParameters, 
                         strand: str = '+') -> List[MotifResult]:
    """
    Detect inverted repeats (palindromes) that can form cruciforms.
    
    Args:
        sequence: DNA sequence string
        params: MotifParameters with min_ir_rep, max_ir_spacer, etc.
        strand: '+' or '-' for strand designation
    
    Returns:
        List of MotifResult objects for inverted repeats
    """
```

#### find_mirror_repeats

```python
def find_mirror_repeats(sequence: str, params: MotifParameters,
                       strand: str = '+') -> List[MotifResult]:
    """
    Detect mirror repeats that can form triplex DNA (H-DNA).
    
    Args:
        sequence: DNA sequence string
        params: MotifParameters
        strand: '+' or '-'
    
    Returns:
        List of MotifResult objects
    """
```

#### find_direct_repeats

```python
def find_direct_repeats(sequence: str, params: MotifParameters,
                       strand: str = '+') -> List[MotifResult]:
    """
    Detect direct repeats that can form slipped-strand DNA.
    """
```

#### find_g_quadruplexes

```python
def find_g_quadruplexes(sequence: str, params: MotifParameters,
                       strand: str = '+') -> List[MotifResult]:
    """
    Detect G-quadruplex forming sequences.
    Pattern: GGG+ spacer GGG+ spacer GGG+ spacer GGG+
    """
```

#### find_z_dna

```python
def find_z_dna(sequence: str, params: MotifParameters,
              strand: str = '+') -> List[MotifResult]:
    """
    Detect Z-DNA forming sequences (alternating purines/pyrimidines).
    """
```

#### find_short_tandem_repeats

```python
def find_short_tandem_repeats(sequence: str, params: MotifParameters,
                              strand: str = '+') -> List[MotifResult]:
    """
    Detect short tandem repeats (microsatellites).
    """
```

#### find_a_phased_repeats

```python
def find_a_phased_repeats(sequence: str, params: MotifParameters,
                         strand: str = '+') -> List[MotifResult]:
    """
    Detect A-phased repeats that can form bent DNA.
    """
```

---

### nonb_dna.sequence

DNA sequence processing utilities.

#### complement

```python
def complement(sequence: Union[str, bytes]) -> str:
    """
    Generate the complement of a DNA sequence.
    A↔T, C↔G
    
    Args:
        sequence: DNA sequence
    
    Returns:
        Complement sequence
    
    Example:
        >>> complement("ACGT")
        'TGCA'
    """
```

#### reverse_complement

```python
def reverse_complement(sequence: Union[str, bytes]) -> str:
    """
    Generate the reverse complement of a DNA sequence.
    
    Example:
        >>> reverse_complement("ACGT")
        'ACGT'  # Palindrome
    """
```

#### validate_sequence

```python
def validate_sequence(sequence: str, allow_ambiguous: bool = True) -> bool:
    """
    Validate that string contains only valid DNA bases.
    
    Args:
        sequence: DNA sequence to validate
        allow_ambiguous: Allow N and other ambiguous bases
    
    Returns:
        True if valid
    """
```

#### gc_content

```python
def gc_content(sequence: str) -> float:
    """
    Calculate GC content percentage.
    
    Returns:
        GC content as percentage (0-100)
    
    Example:
        >>> gc_content("ACGT")
        50.0
    """
```

#### count_bases

```python
def count_bases(sequence: str) -> dict:
    """
    Count occurrences of each base.
    
    Returns:
        Dict with keys: 'A', 'C', 'G', 'T', 'N'
    """
```

---

### nonb_dna.io

FASTA file input/output operations.

#### FastaSequence

```python
class FastaSequence:
    """
    Represents a single FASTA sequence.
    
    Attributes:
        id: Sequence identifier
        description: Full FASTA header
        sequence: DNA sequence (uppercase)
    """
```

**Methods**:

```python
def __len__() -> int:
    """Return sequence length."""

def to_fasta(line_length: int = 80) -> str:
    """Format as FASTA string with line wrapping."""
```

#### read_fasta

```python
def read_fasta(filepath: Union[str, Path]) -> FastaSequence:
    """
    Read a single FASTA sequence from file.
    
    Args:
        filepath: Path to FASTA file
    
    Returns:
        FastaSequence object
    
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If invalid FASTA format
    
    Example:
        >>> seq = read_fasta("sequence.fasta")
        >>> print(seq.id, len(seq.sequence))
    """
```

#### read_multiple_fasta

```python
def read_multiple_fasta(filepath: Union[str, Path]) -> Iterator[FastaSequence]:
    """
    Read multiple FASTA sequences from file.
    
    Yields:
        FastaSequence objects
    
    Example:
        >>> for seq in read_multiple_fasta("seqs.fasta"):
        ...     print(seq.id)
    """
```

#### write_fasta

```python
def write_fasta(sequence: FastaSequence, filepath: Union[str, Path],
               line_length: int = 80) -> None:
    """
    Write FASTA sequence to file.
    
    Args:
        sequence: FastaSequence to write
        filepath: Output path
        line_length: Characters per line (default: 80)
    """
```

---

### nonb_dna.filtering

Post-processing and filtering functions.

#### filter_overlaps

```python
def filter_overlaps(motifs: List[MotifResult], 
                   method: str = "centered") -> List[MotifResult]:
    """
    Remove overlapping motifs.
    
    Args:
        motifs: List of MotifResult objects
        method: "centered" or "included"
    
    Returns:
        Filtered list
    
    Methods:
        - "centered": Keep most centered structures
        - "included": Remove completely contained motifs
    """
```

#### classify_subset_motifs

```python
def classify_subset_motifs(motifs: List[MotifResult],
                          min_ir_loop: int = 0,
                          min_mr_loop: int = 0,
                          min_dr_loop: int = 0) -> List[MotifResult]:
    """
    Classify motifs into special subsets.
    
    Sets special=True for:
        - Cruciforms (from IR with sufficient loop)
        - Triplexes (from MR)
        - Slipped DNA (from DR)
    
    Args:
        motifs: List of motifs
        min_ir_loop: Min loop for Cruciform classification
        min_mr_loop: Min loop for Triplex classification
        min_dr_loop: Min loop for Slipped classification
    
    Returns:
        Motifs with updated special flags
    """
```

#### filter_by_type

```python
def filter_by_type(motifs: List[MotifResult], 
                  motif_types: Set[str]) -> List[MotifResult]:
    """
    Keep only specified motif types.
    
    Example:
        >>> from nonb_dna import MOTIF_GQ, MOTIF_IR
        >>> gq_and_ir = filter_by_type(motifs, {MOTIF_GQ, MOTIF_IR})
    """
```

#### filter_by_strand

```python
def filter_by_strand(motifs: List[MotifResult], strand: str) -> List[MotifResult]:
    """Filter motifs by strand ('+' or '-')."""
```

#### filter_by_length

```python
def filter_by_length(motifs: List[MotifResult],
                    min_length: int = 0,
                    max_length: int = float('inf')) -> List[MotifResult]:
    """Filter motifs by length range."""
```

---

### nonb_dna.output

Output formatting functions.

#### write_gff

```python
def write_gff(motifs: List[MotifResult], filepath: Union[str, Path],
             seqid: str = "sequence", source: str = "nonb_dna",
             add_header: bool = True) -> None:
    """
    Write motifs to GFF2 format file.
    
    Args:
        motifs: List of MotifResult objects
        filepath: Output file path
        seqid: Sequence identifier for GFF
        source: Source field value
        add_header: Include GFF header comments
    
    Example:
        >>> write_gff(motifs, "output.gff", seqid="chr1")
    """
```

#### write_tsv

```python
def write_tsv(motifs: List[MotifResult], filepath: Union[str, Path],
             seqid: str = "sequence", add_header: bool = True) -> None:
    """
    Write motifs to TSV format file.
    
    Args:
        motifs: List of motifs
        filepath: Output path
        seqid: Sequence identifier
        add_header: Include column headers
    """
```

#### write_summary

```python
def write_summary(motifs: List[MotifResult], filepath: Union[str, Path]) -> None:
    """
    Write detailed summary report.
    
    Includes:
        - Total motif counts
        - Breakdown by type
        - Detailed listings
    """
```

#### format_summary_stats

```python
def format_summary_stats(motifs: List[MotifResult]) -> str:
    """
    Generate text summary of motifs.
    
    Returns:
        Formatted summary string
    """
```

---

## Complete Usage Example

```python
from nonb_dna import (
    # Configuration
    MotifParameters,
    MotifResult,
    MOTIF_GQ,
    MOTIF_IR,
    
    # Detection
    detect_all_motifs,
    find_g_quadruplexes,
    
    # I/O
    read_fasta,
    write_fasta,
    
    # Filtering
    filter_overlaps,
    classify_subset_motifs,
    filter_by_type,
    filter_by_length,
    
    # Output
    write_gff,
    write_tsv,
    write_summary,
    
    # Sequence utilities
    reverse_complement,
    gc_content,
)

# Load sequence
seq = read_fasta("input.fasta")
print(f"Loaded {seq.id}: {len(seq)} bp, GC={gc_content(seq.sequence):.1f}%")

# Configure parameters
params = MotifParameters(
    min_gq_rep=4,
    max_gq_spacer=10,
    skip_str=True,
)
params.validate()

# Detect motifs
all_motifs = detect_all_motifs(seq.sequence, params)
print(f"Found {len(all_motifs)} total motifs")

# Filter and classify
motifs = filter_overlaps(all_motifs, method="centered")
motifs = classify_subset_motifs(motifs)

# Analyze results
gq_motifs = filter_by_type(motifs, {MOTIF_GQ})
long_motifs = filter_by_length(motifs, min_length=100)

print(f"G-quadruplexes: {len(gq_motifs)}")
print(f"Long motifs (>100bp): {len(long_motifs)}")

# Write outputs
write_gff(motifs, "results.gff", seqid=seq.id)
write_tsv(motifs, "results.tsv", seqid=seq.id)
write_summary(motifs, "summary.txt")
```

---

For more examples, see [user_guide.md](user_guide.md) and [examples.md](examples.md).
