"""
Output formatting for non-B DNA motif results.

Provides functions to write results in GFF2 and TSV formats.
"""

from typing import List, Union, TextIO
from pathlib import Path
from datetime import datetime
from .config import MotifResult


def write_gff(motifs: List[MotifResult], filepath: Union[str, Path], 
              seqid: str = "sequence", source: str = "nonb_dna",
              add_header: bool = True) -> None:
    """
    Write motif results to a GFF2 format file.
    
    Args:
        motifs: List of MotifResult objects
        filepath: Output file path
        seqid: Sequence identifier for the GFF file
        source: Source field value (default: "nonb_dna")
        add_header: Whether to add GFF header comments
        
    Example:
        >>> motifs = [MotifResult("IR", 100, 200, 100)]
        >>> write_gff(motifs, "output.gff", seqid="chr1")
    """
    filepath = Path(filepath)
    
    with open(filepath, 'w') as f:
        if add_header:
            _write_gff_header(f, seqid, source)
        
        # Sort motifs by start position
        sorted_motifs = sorted(motifs, key=lambda m: (m.start, m.motif_type))
        
        for motif in sorted_motifs:
            f.write(motif.to_gff_line(seqid, source) + '\n')


def _write_gff_header(f: TextIO, seqid: str, source: str) -> None:
    """Write GFF header comments."""
    f.write("##gff-version 2\n")
    f.write(f"##source {source}\n")
    f.write(f"##date {datetime.now().strftime('%Y-%m-%d')}\n")
    f.write(f"##sequence-region {seqid}\n")


def write_tsv(motifs: List[MotifResult], filepath: Union[str, Path],
              seqid: str = "sequence", add_header: bool = True) -> None:
    """
    Write motif results to a TSV (tab-separated values) file.
    
    Args:
        motifs: List of MotifResult objects
        filepath: Output file path
        seqid: Sequence identifier
        add_header: Whether to add column headers
        
    Example:
        >>> motifs = [MotifResult("IR", 100, 200, 100)]
        >>> write_tsv(motifs, "output.tsv", seqid="chr1")
    """
    filepath = Path(filepath)
    
    with open(filepath, 'w') as f:
        if add_header:
            _write_tsv_header(f)
        
        # Sort motifs by start position
        sorted_motifs = sorted(motifs, key=lambda m: (m.start, m.motif_type))
        
        for motif in sorted_motifs:
            f.write(motif.to_tsv_line(seqid) + '\n')


def _write_tsv_header(f: TextIO) -> None:
    """Write TSV column headers."""
    headers = [
        "SeqID",
        "MotifType",
        "Start",
        "End",
        "Length",
        "Strand",
        "Loop/Spacer",
        "NumRepeats",
        "Score",
        "Special"
    ]
    f.write('\t'.join(headers) + '\n')


def format_summary_stats(motifs: List[MotifResult]) -> str:
    """
    Generate a text summary of detected motifs.
    
    Args:
        motifs: List of MotifResult objects
        
    Returns:
        Formatted summary string
    """
    if not motifs:
        return "No motifs detected."
    
    # Count by motif type
    counts = {}
    for motif in motifs:
        motif_type = motif.motif_type
        counts[motif_type] = counts.get(motif_type, 0) + 1
    
    # Format summary
    lines = [
        f"Total motifs detected: {len(motifs)}",
        "",
        "Breakdown by type:"
    ]
    
    for motif_type in sorted(counts.keys()):
        count = counts[motif_type]
        lines.append(f"  {motif_type}: {count}")
    
    # Special subsets
    special_count = sum(1 for m in motifs if m.special)
    if special_count > 0:
        lines.append("")
        lines.append(f"Special subsets (Cruciform/Triplex/Slipped): {special_count}")
    
    return "\n".join(lines)


def write_summary(motifs: List[MotifResult], filepath: Union[str, Path]) -> None:
    """
    Write a summary report of detected motifs.
    
    Args:
        motifs: List of MotifResult objects
        filepath: Output file path
    """
    filepath = Path(filepath)
    
    with open(filepath, 'w') as f:
        f.write("=" * 60 + "\n")
        f.write("Non-B DNA Motif Detection Summary\n")
        f.write("=" * 60 + "\n\n")
        f.write(format_summary_stats(motifs))
        f.write("\n\n")
        
        # Detailed listings by type
        motif_types = {}
        for motif in motifs:
            if motif.motif_type not in motif_types:
                motif_types[motif.motif_type] = []
            motif_types[motif.motif_type].append(motif)
        
        for motif_type in sorted(motif_types.keys()):
            f.write(f"\n{motif_type}:\n")
            f.write("-" * 60 + "\n")
            
            type_motifs = sorted(motif_types[motif_type], key=lambda m: m.start)
            for motif in type_motifs:
                special_mark = " [SPECIAL]" if motif.special else ""
                f.write(f"  {motif.start:8d} - {motif.end:8d}  "
                       f"({motif.length:5d} bp)  "
                       f"Strand: {motif.strand}  "
                       f"Loop: {motif.loop:3d}  "
                       f"Reps: {motif.num_repeats:2d}{special_mark}\n")
        
        f.write("\n" + "=" * 60 + "\n")


def print_motif_table(motifs: List[MotifResult], max_rows: int = 20) -> None:
    """
    Print a formatted table of motifs to console.
    
    Args:
        motifs: List of MotifResult objects
        max_rows: Maximum number of rows to display
    """
    if not motifs:
        print("No motifs detected.")
        return
    
    # Header
    print("\n" + "=" * 90)
    print(f"{'Type':<20} {'Start':>10} {'End':>10} {'Length':>8} {'Strand':>6} {'Loop':>6} {'Reps':>5}")
    print("=" * 90)
    
    # Sort and display
    sorted_motifs = sorted(motifs, key=lambda m: (m.start, m.motif_type))
    display_motifs = sorted_motifs[:max_rows]
    
    for motif in display_motifs:
        special_mark = "*" if motif.special else ""
        print(f"{motif.motif_type:<20} {motif.start:10d} {motif.end:10d} "
              f"{motif.length:8d} {motif.strand:>6} {motif.loop:6d} "
              f"{motif.num_repeats:5d} {special_mark}")
    
    if len(sorted_motifs) > max_rows:
        print(f"\n... and {len(sorted_motifs) - max_rows} more motifs")
    
    print("=" * 90)
    print(f"Total: {len(motifs)} motifs\n")
