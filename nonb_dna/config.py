"""
Configuration module for non-B DNA motif detection parameters.

This module defines default parameters and configuration classes for all motif types.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class MotifParameters:
    """
    Configuration parameters for non-B DNA motif detection.
    
    All default values match the original C implementation of gfa.
    """
    
    # G-Quadruplex parameters
    min_gq_rep: int = 3
    max_gq_spacer: int = 7
    max_gq_bulge: int = 1
    skip_gq: bool = False
    
    # Mirror Repeat (Triplex) parameters
    min_mr_rep: int = 10
    max_mr_spacer: int = 100
    min_mr_percent_match: float = 75.0
    skip_mr: bool = False
    
    # Inverted Repeat (Cruciform) parameters
    min_ir_rep: int = 6
    max_ir_spacer: int = 100
    min_ir_percent_match: float = 75.0
    skip_ir: bool = False
    
    # Direct Repeat (Slipped) parameters
    min_dr_rep: int = 10
    max_dr_spacer: int = 100
    min_dr_percent_match: float = 75.0
    skip_dr: bool = False
    
    # Short Tandem Repeat parameters
    min_str_len: int = 6
    min_str_num: int = 3
    skip_str: bool = False
    
    # Z-DNA parameters
    min_zdna_len: int = 4
    min_zdna_kv: float = 10.1
    skip_zdna: bool = False
    
    # A-Phased Repeat (Bent DNA) parameters
    min_apr_len: int = 3
    max_apr_spacer: int = 11
    min_apr_num: int = 3
    skip_apr: bool = False
    
    # General parameters
    output_prefix: Optional[str] = None
    write_gff: bool = True
    write_tsv: bool = True
    process_both_strands: bool = True
    
    def validate(self) -> None:
        """Validate parameter values."""
        errors = []
        
        if self.min_gq_rep < 2:
            errors.append("min_gq_rep must be >= 2")
        if self.max_gq_spacer < 1:
            errors.append("max_gq_spacer must be >= 1")
        if self.min_mr_rep < 1:
            errors.append("min_mr_rep must be >= 1")
        if not (0 <= self.min_mr_percent_match <= 100):
            errors.append("min_mr_percent_match must be between 0 and 100")
        if self.min_ir_rep < 1:
            errors.append("min_ir_rep must be >= 1")
        if not (0 <= self.min_ir_percent_match <= 100):
            errors.append("min_ir_percent_match must be between 0 and 100")
        if self.min_dr_rep < 1:
            errors.append("min_dr_rep must be >= 1")
        if not (0 <= self.min_dr_percent_match <= 100):
            errors.append("min_dr_percent_match must be between 0 and 100")
        if self.min_str_len < 1:
            errors.append("min_str_len must be >= 1")
        if self.min_str_num < 2:
            errors.append("min_str_num must be >= 2")
        if self.min_zdna_len < 1:
            errors.append("min_zdna_len must be >= 1")
        if self.min_apr_len < 1:
            errors.append("min_apr_len must be >= 1")
        if self.min_apr_num < 2:
            errors.append("min_apr_num must be >= 2")
            
        if errors:
            raise ValueError("Invalid parameters:\n  " + "\n  ".join(errors))


@dataclass
class MotifResult:
    """
    Represents a detected non-B DNA motif.
    
    Attributes:
        motif_type: Type of motif (IR, MR, DR, GQ, Z, STR, APR)
        start: Start position (1-based)
        end: End position (1-based)
        length: Total length of motif
        strand: '+' for forward strand, '-' for reverse
        loop: Loop/spacer size for repeats
        num_repeats: Number of repetitions
        sequence: DNA sequence of the motif
        score: Quality/confidence score (optional)
        special: Whether this is a special subset (Cruciform/Triplex/Slipped)
    """
    motif_type: str
    start: int
    end: int
    length: int
    strand: str = '+'
    loop: int = 0
    num_repeats: int = 0
    sequence: str = ""
    score: float = 0.0
    special: bool = False
    
    def to_gff_line(self, seqid: str, source: str = "nonb_dna") -> str:
        """Convert motif to GFF2 format line."""
        attributes = f"Loop={self.loop};Repeats={self.num_repeats}"
        if self.special:
            attributes += ";Special=1"
        
        return "\t".join([
            seqid,
            source,
            self.motif_type,
            str(self.start),
            str(self.end),
            f"{self.score:.1f}" if self.score else ".",
            self.strand,
            ".",
            attributes
        ])
    
    def to_tsv_line(self, seqid: str) -> str:
        """Convert motif to TSV format line."""
        return "\t".join([
            seqid,
            self.motif_type,
            str(self.start),
            str(self.end),
            str(self.length),
            self.strand,
            str(self.loop),
            str(self.num_repeats),
            f"{self.score:.2f}" if self.score else "0",
            "1" if self.special else "0"
        ])


# Motif type constants
MOTIF_IR = "Inverted_Repeat"
MOTIF_MR = "Mirror_Repeat"
MOTIF_DR = "Direct_Repeat"
MOTIF_GQ = "G_Quadruplex"
MOTIF_ZDNA = "Z_DNA"
MOTIF_STR = "Short_Tandem_Repeat"
MOTIF_APR = "A_Phased_Repeat"

# Special subset names
SUBSET_CRUCIFORM = "Cruciform"
SUBSET_TRIPLEX = "Triplex"
SUBSET_SLIPPED = "Slipped"
