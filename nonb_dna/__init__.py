"""
nonb_dna: Python package for detecting non-B DNA forming motifs

This package provides tools to analyze genomic sequences and identify
seven types of non-B DNA structures that are associated with genomic
instability and disease.

Motif Types:
    - Inverted Repeats (IR): Can form cruciform structures
    - Mirror Repeats (MR): Can form triplex DNA
    - Direct Repeats (DR): Can form slipped-strand DNA
    - G-Quadruplexes (GQ): Four-stranded structures from G-rich regions
    - Z-DNA: Left-handed double helix
    - Short Tandem Repeats (STR): Microsatellites
    - A-Phased Repeats (APR): Can form bent DNA

Example usage:
    >>> from nonb_dna import MotifParameters, detect_all_motifs
    >>> from nonb_dna.io import read_fasta
    >>> 
    >>> # Read sequence
    >>> seq = read_fasta("my_sequence.fasta")
    >>> 
    >>> # Configure detection parameters
    >>> params = MotifParameters()
    >>> 
    >>> # Detect motifs
    >>> motifs = detect_all_motifs(seq.sequence, params)
    >>> 
    >>> # Output results
    >>> from nonb_dna.output import write_gff, write_tsv
    >>> write_gff(motifs, "output.gff", seqid=seq.id)
    >>> write_tsv(motifs, "output.tsv", seqid=seq.id)
"""

__version__ = "1.0.0"
__author__ = "NCI-Frederick/Frederick National Lab"
__license__ = "MIT"

# Import main classes and functions for easy access
from .config import (
    MotifParameters,
    MotifResult,
    MOTIF_IR,
    MOTIF_MR,
    MOTIF_DR,
    MOTIF_GQ,
    MOTIF_ZDNA,
    MOTIF_STR,
    MOTIF_APR,
)

from .motif_detection import (
    find_inverted_repeats,
    find_mirror_repeats,
    find_direct_repeats,
    find_g_quadruplexes,
    find_z_dna,
    find_short_tandem_repeats,
    find_a_phased_repeats,
    detect_all_motifs,
)

from .sequence import (
    complement,
    reverse_complement,
    validate_sequence,
    gc_content,
)

from .io import (
    read_fasta,
    read_multiple_fasta,
    write_fasta,
    FastaSequence,
)

from .filtering import (
    filter_overlaps,
    filter_centered_overlaps,
    filter_included_overlaps,
    classify_subset_motifs,
)

from .output import (
    write_gff,
    write_tsv,
    write_summary,
    format_summary_stats,
)

__all__ = [
    # Version info
    "__version__",
    "__author__",
    "__license__",
    
    # Configuration
    "MotifParameters",
    "MotifResult",
    
    # Motif type constants
    "MOTIF_IR",
    "MOTIF_MR",
    "MOTIF_DR",
    "MOTIF_GQ",
    "MOTIF_ZDNA",
    "MOTIF_STR",
    "MOTIF_APR",
    
    # Motif detection
    "find_inverted_repeats",
    "find_mirror_repeats",
    "find_direct_repeats",
    "find_g_quadruplexes",
    "find_z_dna",
    "find_short_tandem_repeats",
    "find_a_phased_repeats",
    "detect_all_motifs",
    
    # Sequence utilities
    "complement",
    "reverse_complement",
    "validate_sequence",
    "gc_content",
    
    # I/O
    "read_fasta",
    "read_multiple_fasta",
    "write_fasta",
    "FastaSequence",
    
    # Filtering
    "filter_overlaps",
    "filter_centered_overlaps",
    "filter_included_overlaps",
    "classify_subset_motifs",
    
    # Output
    "write_gff",
    "write_tsv",
    "write_summary",
    "format_summary_stats",
]
