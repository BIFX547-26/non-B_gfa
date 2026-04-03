"""
Post-processing and filtering of non-B DNA motif results.

Provides functions to remove overlapping motifs and classify special subsets.
"""

from typing import List, Set
from .config import MotifResult, MOTIF_IR, MOTIF_MR, MOTIF_DR
from .config import SUBSET_CRUCIFORM, SUBSET_TRIPLEX, SUBSET_SLIPPED


def filter_overlaps(motifs: List[MotifResult], method: str = "centered") -> List[MotifResult]:
    """
    Remove overlapping motifs using specified method.
    
    Args:
        motifs: List of MotifResult objects
        method: "centered" or "included" - overlap removal strategy
        
    Returns:
        Filtered list of non-overlapping motifs
        
    The "centered" method keeps motifs with the most centered structure,
    while "included" method removes motifs that are completely contained
    within larger motifs.
    """
    if method == "centered":
        return filter_centered_overlaps(motifs)
    elif method == "included":
        return filter_included_overlaps(motifs)
    else:
        raise ValueError(f"Unknown filtering method: {method}")


def filter_centered_overlaps(motifs: List[MotifResult]) -> List[MotifResult]:
    """
    Remove overlaps by keeping motifs with most centered structure.
    
    For repeats, this favors motifs where the spacer/loop is more
    centrally positioned within the total length.
    
    Args:
        motifs: List of MotifResult objects
        
    Returns:
        Filtered list
    """
    if not motifs:
        return []
    
    # Sort by start position, then by length (descending)
    sorted_motifs = sorted(motifs, key=lambda m: (m.start, -m.length))
    
    filtered = []
    
    for motif in sorted_motifs:
        # Check if this motif overlaps with any already filtered motif
        overlaps = False
        
        for kept_motif in filtered:
            if motifs_overlap(motif, kept_motif):
                # Keep the one with better "centeredness"
                if calculate_centeredness(motif) > calculate_centeredness(kept_motif):
                    # Remove the kept motif and add the current one
                    filtered.remove(kept_motif)
                    break
                else:
                    overlaps = True
                    break
        
        if not overlaps:
            filtered.append(motif)
    
    return filtered


def filter_included_overlaps(motifs: List[MotifResult]) -> List[MotifResult]:
    """
    Remove motifs that are completely contained within larger motifs.
    
    A motif is removed if its entire span is contained within another
    motif's span.
    
    Args:
        motifs: List of MotifResult objects
        
    Returns:
        Filtered list
    """
    if not motifs:
        return []
    
    # Sort by length (descending) to process larger motifs first
    sorted_motifs = sorted(motifs, key=lambda m: -m.length)
    
    filtered = []
    
    for motif in sorted_motifs:
        # Check if this motif is included in any already filtered motif
        is_included = False
        
        for kept_motif in filtered:
            if is_motif_included(motif, kept_motif):
                is_included = True
                break
        
        if not is_included:
            filtered.append(motif)
    
    # Sort back by position
    return sorted(filtered, key=lambda m: m.start)


def motifs_overlap(m1: MotifResult, m2: MotifResult) -> bool:
    """
    Check if two motifs overlap in their genomic positions.
    
    Args:
        m1, m2: MotifResult objects to compare
        
    Returns:
        True if motifs overlap
    """
    # Must be on same strand to overlap
    if m1.strand != m2.strand:
        return False
    
    # Check for position overlap
    return not (m1.end < m2.start or m2.end < m1.start)


def is_motif_included(inner: MotifResult, outer: MotifResult) -> bool:
    """
    Check if one motif is completely contained within another.
    
    Args:
        inner: Potentially contained motif
        outer: Potentially containing motif
        
    Returns:
        True if inner is completely within outer
    """
    # Must be on same strand
    if inner.strand != outer.strand:
        return False
    
    return outer.start <= inner.start and inner.end <= outer.end


def calculate_centeredness(motif: MotifResult) -> float:
    """
    Calculate how centered a motif's structure is.
    
    For repeats with loops, this measures how close the loop position
    is to the center of the total motif.
    
    Args:
        motif: MotifResult object
        
    Returns:
        Centeredness score (higher = more centered)
    """
    if motif.length == 0:
        return 0.0
    
    if motif.loop == 0:
        # For motifs without explicit loop structure
        return 1.0
    
    # Calculate where the loop is positioned
    # Assuming symmetric repeat structure: repeat1 + loop + repeat2
    half_length = motif.length / 2.0
    loop_center = motif.loop / 2.0
    
    # Distance from true center
    center_distance = abs(half_length - loop_center)
    
    # Normalize to 0-1 scale (higher is more centered)
    max_distance = motif.length / 2.0
    if max_distance == 0:
        return 1.0
    
    return 1.0 - (center_distance / max_distance)


def classify_subset_motifs(motifs: List[MotifResult], 
                           min_ir_loop: int = 0,
                           min_mr_loop: int = 0,
                           min_dr_loop: int = 0) -> List[MotifResult]:
    """
    Classify motifs into special subsets based on structure.
    
    Special subsets:
    - Cruciform: Inverted repeats with small loops (potential cruciform structures)
    - Triplex: Mirror repeats with specific characteristics (triplex DNA)
    - Slipped: Direct repeats with specific characteristics (slipped-strand DNA)
    
    Args:
        motifs: List of MotifResult objects
        min_ir_loop: Minimum loop size for IR to be Cruciform
        min_mr_loop: Minimum loop size for MR to be Triplex
        min_dr_loop: Minimum loop size for DR to be Slipped
        
    Returns:
        List of motifs with special flags updated
    """
    classified = []
    
    for motif in motifs:
        new_motif = motif  # Could copy if needed
        
        # Classify Inverted Repeats as Cruciforms
        if motif.motif_type == MOTIF_IR:
            if motif.loop >= min_ir_loop:
                new_motif.special = True
        
        # Classify Mirror Repeats as Triplexes
        elif motif.motif_type == MOTIF_MR:
            if motif.loop >= min_mr_loop:
                new_motif.special = True
        
        # Classify Direct Repeats as Slipped
        elif motif.motif_type == MOTIF_DR:
            if motif.loop >= min_dr_loop:
                new_motif.special = True
        
        classified.append(new_motif)
    
    return classified


def merge_motif_lists(*motif_lists: List[MotifResult]) -> List[MotifResult]:
    """
    Merge multiple lists of motifs and sort by position.
    
    Args:
        *motif_lists: Variable number of motif lists
        
    Returns:
        Combined and sorted list of motifs
    """
    all_motifs = []
    for motif_list in motif_lists:
        all_motifs.extend(motif_list)
    
    return sorted(all_motifs, key=lambda m: (m.start, m.motif_type))


def filter_by_type(motifs: List[MotifResult], motif_types: Set[str]) -> List[MotifResult]:
    """
    Filter motifs to include only specified types.
    
    Args:
        motifs: List of MotifResult objects
        motif_types: Set of motif type strings to keep
        
    Returns:
        Filtered list
    """
    return [m for m in motifs if m.motif_type in motif_types]


def filter_by_strand(motifs: List[MotifResult], strand: str) -> List[MotifResult]:
    """
    Filter motifs by strand.
    
    Args:
        motifs: List of MotifResult objects
        strand: '+' or '-'
        
    Returns:
        Filtered list
    """
    return [m for m in motifs if m.strand == strand]


def filter_by_length(motifs: List[MotifResult], 
                     min_length: int = 0, 
                     max_length: int = float('inf')) -> List[MotifResult]:
    """
    Filter motifs by length range.
    
    Args:
        motifs: List of MotifResult objects
        min_length: Minimum motif length
        max_length: Maximum motif length
        
    Returns:
        Filtered list
    """
    return [m for m in motifs 
            if min_length <= m.length <= max_length]
