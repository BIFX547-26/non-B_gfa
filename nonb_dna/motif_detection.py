"""
Non-B DNA motif detection functions.

This module provides Python interfaces to detect various non-B DNA structures.
Uses the C library for performance when available, falls back to warnings otherwise.
"""

from typing import List, Optional
from .config import MotifResult, MotifParameters
from .config import MOTIF_IR, MOTIF_MR, MOTIF_DR, MOTIF_GQ, MOTIF_ZDNA, MOTIF_STR, MOTIF_APR

# Try to import C wrapper
try:
    from ._c_extensions.c_wrapper import get_wrapper, is_c_library_available
    C_AVAILABLE = is_c_library_available()
except ImportError:
    C_AVAILABLE = False


def find_inverted_repeats(sequence: str, params: MotifParameters, 
                          strand: str = '+') -> List[MotifResult]:
    """
    Detect inverted repeats (palindromic sequences) that can form cruciforms.
    
    Args:
        sequence: DNA sequence string
        params: MotifParameters with detection thresholds
        strand: '+' or '-' for strand designation
        
    Returns:
        List of MotifResult objects for detected inverted repeats
        
    Note:
        Uses C implementation for performance. Run build_c.py if not available.
    """
    if params.skip_ir:
        return []
    
    if not C_AVAILABLE:
        import warnings
        warnings.warn("C library not available. Run: python nonb_dna/_c_extensions/build_c.py")
        return []
    
    try:
        wrapper = get_wrapper()
        wrapper.set_sequence(sequence)
        
        # Call C function
        count = wrapper.call_findIR(
            min_rep=params.min_ir_rep,
            max_spacer=params.max_ir_spacer,
            percent_match=int(params.min_ir_percent_match),
            short_spacer=0,  # Use 0 for default
            seq_len=len(sequence)
        )
        
        # Extract results
        results = wrapper.get_results(wrapper.irep, count)
        
        # Convert to MotifResult objects
        motifs = []
        for r in results:
            motif = MotifResult(
                motif_type=MOTIF_IR,
                start=r['start'],
                end=r['end'],
                length=r['length'],
                strand=strand,
                loop=r['loop'],
                num_repeats=r['num_repeats'],
                special=r['special']
            )
            motifs.append(motif)
        
        return motifs
        
    except Exception as e:
        import warnings
        warnings.warn(f"Error calling C function: {e}")
        return []


def find_mirror_repeats(sequence: str, params: MotifParameters,
                       strand: str = '+') -> List[MotifResult]:
    """
    Detect mirror repeats that can form triplex DNA structures.
    
    Args:
        sequence: DNA sequence string
        params: MotifParameters with detection thresholds
        strand: '+' or '-' for strand designation
        
    Returns:
        List of MotifResult objects for detected mirror repeats
    """
    if params.skip_mr:
        return []
    
    if not C_AVAILABLE:
        return []
    
    try:
        wrapper = get_wrapper()
        wrapper.set_sequence(sequence)
        
        count = wrapper.call_findMR(
            min_rep=params.min_mr_rep,
            max_spacer=params.max_mr_spacer,
            seq_len=len(sequence)
        )
        
        results = wrapper.get_results(wrapper.mrep, count)
        
        motifs = []
        for r in results:
            motif = MotifResult(
                motif_type=MOTIF_MR,
                start=r['start'],
                end=r['end'],
                length=r['length'],
                strand=strand,
                loop=r['loop'],
                num_repeats=r['num_repeats'],
                special=r['special']
            )
            motifs.append(motif)
        
        return motifs
        
    except Exception as e:
        return []


def find_direct_repeats(sequence: str, params: MotifParameters,
                       strand: str = '+') -> List[MotifResult]:
    """
    Detect direct repeats that can form slipped-strand DNA structures.
    
    Args:
        sequence: DNA sequence string
        params: MotifParameters with detection thresholds
        strand: '+' or '-' for strand designation
        
    Returns:
        List of MotifResult objects for detected direct repeats
    """
    if params.skip_dr:
        return []
    
    if not C_AVAILABLE:
        return []
    
    try:
        wrapper = get_wrapper()
        wrapper.set_sequence(sequence)
        
        count = wrapper.call_findDR(
            min_rep=params.min_dr_rep,
            max_rep=params.min_dr_rep * 2,  # maxdir parameter
            max_spacer=params.max_dr_spacer,
            seq_len=len(sequence)
        )
        
        results = wrapper.get_results(wrapper.drep, count)
        
        motifs = []
        for r in results:
            motif = MotifResult(
                motif_type=MOTIF_DR,
                start=r['start'],
                end=r['end'],
                length=r['length'],
                strand=strand,
                loop=r['loop'],
                num_repeats=r['num_repeats'],
                special=r['special']
            )
            motifs.append(motif)
        
        return motifs
        
    except Exception as e:
        return []


def find_g_quadruplexes(sequence: str, params: MotifParameters,
                       strand: str = '+') -> List[MotifResult]:
    """
    Detect G-quadruplex forming sequences (G-rich regions with specific patterns).
    
    Args:
        sequence: DNA sequence string
        params: MotifParameters with detection thresholds
        strand: '+' or '-' for strand designation
        
    Returns:
        List of MotifResult objects for detected G-quadruplexes
    """
    if params.skip_gq:
        return []
    
    if not C_AVAILABLE:
        return []
    
    try:
        wrapper = get_wrapper()
        wrapper.set_sequence(sequence)
        
        count = wrapper.call_findGQ(
            min_gq=params.min_gq_rep,
            max_spacer=params.max_gq_spacer
        )
        
        results = wrapper.get_results(wrapper.grep, count)
        
        motifs = []
        for r in results:
            motif = MotifResult(
                motif_type=MOTIF_GQ,
                start=r['start'],
                end=r['end'],
                length=r['length'],
                strand=strand,
                loop=r['loop'],
                num_repeats=r['num_repeats'],
                special=r['special']
            )
            motifs.append(motif)
        
        return motifs
        
    except Exception as e:
        return []


def find_z_dna(sequence: str, params: MotifParameters,
              strand: str = '+') -> List[MotifResult]:
    """
    Detect Z-DNA forming sequences (alternating purine-pyrimidine sequences).
    
    Args:
        sequence: DNA sequence string
        params: MotifParameters with detection thresholds
        strand: '+' or '-' for strand designation
        
    Returns:
        List of MotifResult objects for detected Z-DNA motifs
    """
    if params.skip_zdna:
        return []
    
    if not C_AVAILABLE:
        return []
    
    try:
        wrapper = get_wrapper()
        wrapper.set_sequence(sequence)
        
        count = wrapper.call_findZDNA(
            min_z=params.min_zdna_len,
            seq_len=len(sequence)
        )
        
        results = wrapper.get_results(wrapper.zrep, count)
        
        motifs = []
        for r in results:
            motif = MotifResult(
                motif_type=MOTIF_ZDNA,
                start=r['start'],
                end=r['end'],
                length=r['length'],
                strand=strand,
                loop=r['loop'],  # KV score for Z-DNA
                num_repeats=r['num_repeats'],
                special=r['special']
            )
            motifs.append(motif)
        
        return motifs
        
    except Exception as e:
        return []


def find_short_tandem_repeats(sequence: str, params: MotifParameters,
                              strand: str = '+') -> List[MotifResult]:
    """
    Detect short tandem repeats (microsatellites).
    
    Args:
        sequence: DNA sequence string
        params: MotifParameters with detection thresholds
        strand: '+' or '-' for strand designation
        
    Returns:
        List of MotifResult objects for detected STRs
    """
    if params.skip_str:
        return []
    
    if not C_AVAILABLE:
        return []
    
    try:
        wrapper = get_wrapper()
        wrapper.set_sequence(sequence)
        
        count = wrapper.call_findSTR(
            min_str=1,  # Minimum unit size
            max_str=6,  # Maximum unit size
            min_len=params.min_str_len,
            min_reps=params.min_str_num,
            seq_len=len(sequence)
        )
        
        results = wrapper.get_results(wrapper.srep, count)
        
        motifs = []
        for r in results:
            motif = MotifResult(
                motif_type=MOTIF_STR,
                start=r['start'],
                end=r['end'],
                length=r['length'],
                strand=strand,
                loop=r['loop'],
                num_repeats=r['num_repeats'],
                special=r['special']
            )
            motifs.append(motif)
        
        return motifs
        
    except Exception as e:
        return []


def find_a_phased_repeats(sequence: str, params: MotifParameters,
                         strand: str = '+') -> List[MotifResult]:
    """
    Detect A-phased repeats that can form bent DNA structures.
    
    Args:
        sequence: DNA sequence string
        params: MotifParameters with detection thresholds
        strand: '+' or '-' for strand designation
        
    Returns:
        List of MotifResult objects for detected A-phased repeats
    """
    if params.skip_apr:
        return []
    
    if not C_AVAILABLE:
        return []
    
    try:
        wrapper = get_wrapper()
        wrapper.set_sequence(sequence)
        
        count = wrapper.call_findAPR(
            min_apr=params.min_apr_len,
            max_apr=params.max_apr_spacer,
            min_tracts=params.min_apr_num,
            seq_len=len(sequence)
        )
        
        results = wrapper.get_results(wrapper.arep, count)
        
        motifs = []
        for r in results:
            motif = MotifResult(
                motif_type=MOTIF_APR,
                start=r['start'],
                end=r['end'],
                length=r['length'],
                strand=strand,
                loop=r['loop'],
                num_repeats=r['num_repeats'],
                special=r['special']
            )
            motifs.append(motif)
        
        return motifs
        
    except Exception as e:
        return []


def detect_all_motifs(sequence: str, params: MotifParameters) -> List[MotifResult]:
    """
    Run all enabled motif detection functions on a sequence.
    
    Args:
        sequence: DNA sequence string
        params: MotifParameters with detection thresholds
        
    Returns:
        Combined list of all detected motifs from all types
    """
    all_motifs = []
    
    # Detect on forward strand
    all_motifs.extend(find_inverted_repeats(sequence, params, '+'))
    all_motifs.extend(find_mirror_repeats(sequence, params, '+'))
    all_motifs.extend(find_direct_repeats(sequence, params, '+'))
    all_motifs.extend(find_g_quadruplexes(sequence, params, '+'))
    all_motifs.extend(find_z_dna(sequence, params, '+'))
    all_motifs.extend(find_short_tandem_repeats(sequence, params, '+'))
    all_motifs.extend(find_a_phased_repeats(sequence, params, '+'))
    
    # Optionally detect on reverse strand
    if params.process_both_strands:
        from .sequence import reverse_complement
        rc_sequence = reverse_complement(sequence)
        
        all_motifs.extend(find_inverted_repeats(rc_sequence, params, '-'))
        all_motifs.extend(find_mirror_repeats(rc_sequence, params, '-'))
        all_motifs.extend(find_direct_repeats(rc_sequence, params, '-'))
        all_motifs.extend(find_g_quadruplexes(rc_sequence, params, '-'))
        all_motifs.extend(find_z_dna(rc_sequence, params, '-'))
        all_motifs.extend(find_short_tandem_repeats(rc_sequence, params, '-'))
        all_motifs.extend(find_a_phased_repeats(rc_sequence, params, '-'))
    
    return sorted(all_motifs, key=lambda m: m.start)
