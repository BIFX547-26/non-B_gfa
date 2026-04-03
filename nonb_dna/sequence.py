"""
DNA sequence processing utilities.

Provides functions for DNA sequence manipulation including complement,
reverse complement, and validation.
"""

from typing import Union


# DNA complement mapping
DNA_COMPLEMENT = str.maketrans("ACGTacgtNn", "TGCAtgcaNn")


def complement(sequence: Union[str, bytes]) -> str:
    """
    Generate the complement of a DNA sequence.
    
    Args:
        sequence: DNA sequence string or bytes
        
    Returns:
        Complement DNA sequence (A↔T, C↔G)
        
    Example:
        >>> complement("ACGT")
        'TGCA'
        >>> complement("AAACCCGGGTT")
        'TTTGGGCCCAA'
    """
    if isinstance(sequence, bytes):
        sequence = sequence.decode('utf-8')
    
    return sequence.translate(DNA_COMPLEMENT)


def reverse_complement(sequence: Union[str, bytes]) -> str:
    """
    Generate the reverse complement of a DNA sequence.
    
    Args:
        sequence: DNA sequence string or bytes
        
    Returns:
        Reverse complement DNA sequence
        
    Example:
        >>> reverse_complement("ACGT")
        'ACGT'
        >>> reverse_complement("AAACCCGGGTT")
        'AACCCGGGTT T'
    """
    if isinstance(sequence, bytes):
        sequence = sequence.decode('utf-8')
    
    return sequence.translate(DNA_COMPLEMENT)[::-1]


def validate_sequence(sequence: str, allow_ambiguous: bool = True) -> bool:
    """
    Validate that a string contains only valid DNA bases.
    
    Args:
        sequence: DNA sequence to validate
        allow_ambiguous: Whether to allow ambiguous bases (N, etc.)
        
    Returns:
        True if sequence is valid DNA, False otherwise
        
    Example:
        >>> validate_sequence("ACGT")
        True
        >>> validate_sequence("ACGTZ")
        False
    """
    if allow_ambiguous:
        valid_chars = set("ACGTNacgtn")
    else:
        valid_chars = set("ACGTacgt")
    
    return all(c in valid_chars for c in sequence)


def gc_content(sequence: str) -> float:
    """
    Calculate GC content percentage of a DNA sequence.
    
    Args:
        sequence: DNA sequence
        
    Returns:
        GC content as percentage (0-100)
        
    Example:
        >>> gc_content("ACGT")
        50.0
        >>> gc_content("AAAA")
        0.0
    """
    if not sequence:
        return 0.0
    
    gc_count = sequence.upper().count('G') + sequence.upper().count('C')
    return (gc_count / len(sequence)) * 100.0


def count_bases(sequence: str) -> dict:
    """
    Count occurrences of each base in a DNA sequence.
    
    Args:
        sequence: DNA sequence
        
    Returns:
        Dictionary with base counts
        
    Example:
        >>> count_bases("AACGT")
        {'A': 2, 'C': 1, 'G': 1, 'T': 1}
    """
    seq_upper = sequence.upper()
    return {
        'A': seq_upper.count('A'),
        'C': seq_upper.count('C'),
        'G': seq_upper.count('G'),
        'T': seq_upper.count('T'),
        'N': seq_upper.count('N')
    }


def normalize_sequence(sequence: str) -> str:
    """
    Normalize DNA sequence to uppercase and remove whitespace.
    
    Args:
        sequence: DNA sequence
        
    Returns:
        Normalized sequence
        
    Example:
        >>> normalize_sequence(" acgt ")
        'ACGT'
    """
    return sequence.upper().strip().replace(' ', '').replace('\n', '').replace('\r', '')


def is_palindrome(sequence: str) -> bool:
    """
    Check if a DNA sequence is a palindrome (same as its reverse complement).
    
    Args:
        sequence: DNA sequence
        
    Returns:
        True if sequence is palindromic
        
    Example:
        >>> is_palindrome("GAATTC")  # EcoRI site
        True
        >>> is_palindrome("ACGT")
        True
    """
    return sequence.upper() == reverse_complement(sequence).upper()


def find_homopolymer_runs(sequence: str, min_length: int = 4) -> list:
    """
    Find runs of the same nucleotide (homopolymers).
    
    Args:
        sequence: DNA sequence
        min_length: Minimum run length to report
        
    Returns:
        List of tuples (base, start, length)
        
    Example:
        >>> find_homopolymer_runs("ACGGGGTA", min_length=3)
        [('G', 2, 4)]
    """
    runs = []
    if not sequence:
        return runs
    
    seq_upper = sequence.upper()
    current_base = seq_upper[0]
    run_start = 0
    run_length = 1
    
    for i in range(1, len(seq_upper)):
        if seq_upper[i] == current_base:
            run_length += 1
        else:
            if run_length >= min_length:
                runs.append((current_base, run_start, run_length))
            current_base = seq_upper[i]
            run_start = i
            run_length = 1
    
    # Check last run
    if run_length >= min_length:
        runs.append((current_base, run_start, run_length))
    
    return runs
