"""
Tests for sequence processing utilities.
"""

import pytest
from nonb_dna.sequence import (
    complement,
    reverse_complement,
    validate_sequence,
    gc_content,
    count_bases,
    normalize_sequence,
    is_palindrome,
    find_homopolymer_runs,
)


class TestComplement:
    """Tests for DNA complement function."""
    
    def test_basic_complement(self):
        assert complement("ACGT") == "TGCA"
        assert complement("AAAA") == "TTTT"
        assert complement("GGGG") == "CCCC"
    
    def test_mixed_case(self):
        assert complement("AcGt") == "TgCa"
        assert complement("acgt") == "tgca"
    
    def test_with_n(self):
        assert complement("ACGTN") == "TGCAN"
    
    def test_empty_string(self):
        assert complement("") == ""
    
    def test_bytes_input(self):
        assert complement(b"ACGT") == "TGCA"


class TestReverseComplement:
    """Tests for reverse complement function."""
    
    def test_basic_reverse_complement(self):
        assert reverse_complement("ACGT") == "ACGT"  # Palindrome
        assert reverse_complement("AAAA") == "TTTT"
        assert reverse_complement("ACGG") == "CCGT"
    
    def test_mixed_case(self):
        result = reverse_complement("AcGt")
        assert result == "aCgT"
    
    def test_empty_string(self):
        assert reverse_complement("") == ""


class TestValidateSequence:
    """Tests for sequence validation."""
    
    def test_valid_sequences(self):
        assert validate_sequence("ACGT") == True
        assert validate_sequence("ACGTN") == True
        assert validate_sequence("acgt") == True
    
    def test_invalid_sequences(self):
        assert validate_sequence("ACGTZ") == False
        assert validate_sequence("ACG123") == False
        assert validate_sequence("ACGT ") == False
    
    def test_ambiguous_bases(self):
        assert validate_sequence("ACGTN", allow_ambiguous=True) == True
        assert validate_sequence("ACGTN", allow_ambiguous=False) == False


class TestGCContent:
    """Tests for GC content calculation."""
    
    def test_basic_gc_content(self):
        assert gc_content("ACGT") == 50.0
        assert gc_content("AAAA") == 0.0
        assert gc_content("GGGG") == 100.0
        assert gc_content("ACGG") == 75.0
    
    def test_empty_sequence(self):
        assert gc_content("") == 0.0
    
    def test_mixed_case(self):
        assert gc_content("AcGt") == 50.0


class TestCountBases:
    """Tests for base counting."""
    
    def test_basic_counting(self):
        result = count_bases("AACGT")
        assert result['A'] == 2
        assert result['C'] == 1
        assert result['G'] == 1
        assert result['T'] == 1
        assert result['N'] == 0
    
    def test_with_n(self):
        result = count_bases("ACGTN")
        assert result['N'] == 1
    
    def test_mixed_case(self):
        result = count_bases("AaCcGgTt")
        assert result['A'] == 2
        assert result['C'] == 2


class TestNormalizeSequence:
    """Tests for sequence normalization."""
    
    def test_basic_normalization(self):
        assert normalize_sequence(" acgt ") == "ACGT"
        assert normalize_sequence("ac gt") == "ACGT"
        assert normalize_sequence("ac\ngt") == "ACGT"
    
    def test_already_normalized(self):
        assert normalize_sequence("ACGT") == "ACGT"


class TestIsPalindrome:
    """Tests for palindrome detection."""
    
    def test_palindromes(self):
        assert is_palindrome("ACGT") == True  # ACGT reverse comp is ACGT
        assert is_palindrome("GAATTC") == True  # EcoRI site
    
    def test_non_palindromes(self):
        assert is_palindrome("AAAA") == False
        assert is_palindrome("ACGG") == False


class TestFindHomopolymerRuns:
    """Tests for homopolymer detection."""
    
    def test_basic_runs(self):
        runs = find_homopolymer_runs("ACGGGGTA", min_length=3)
        assert len(runs) == 1
        assert runs[0] == ('G', 2, 4)
    
    def test_multiple_runs(self):
        runs = find_homopolymer_runs("AAAAGGGGTTTT", min_length=4)
        assert len(runs) == 3
    
    def test_no_runs(self):
        runs = find_homopolymer_runs("ACGTACGT", min_length=4)
        assert len(runs) == 0
    
    def test_empty_sequence(self):
        runs = find_homopolymer_runs("", min_length=3)
        assert len(runs) == 0
