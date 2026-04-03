"""
Tests for filtering and post-processing functions.
"""

import pytest
from nonb_dna.config import MotifResult, MOTIF_IR, MOTIF_MR, MOTIF_DR
from nonb_dna.filtering import (
    filter_overlaps,
    filter_centered_overlaps,
    filter_included_overlaps,
    motifs_overlap,
    is_motif_included,
    calculate_centeredness,
    classify_subset_motifs,
    merge_motif_lists,
    filter_by_type,
    filter_by_strand,
    filter_by_length,
)


@pytest.fixture
def overlapping_motifs():
    """Create overlapping motifs for testing."""
    return [
        MotifResult(MOTIF_IR, 100, 200, 100, '+', 10, 2),
        MotifResult(MOTIF_IR, 150, 250, 100, '+', 15, 2),
        MotifResult(MOTIF_IR, 300, 400, 100, '+', 20, 2),
    ]


@pytest.fixture
def nested_motifs():
    """Create nested motifs for testing."""
    return [
        MotifResult(MOTIF_IR, 100, 300, 200, '+', 10, 2),  # Outer
        MotifResult(MOTIF_IR, 150, 250, 100, '+', 5, 2),   # Inner
    ]


class TestMotifsOverlap:
    """Tests for overlap detection."""
    
    def test_overlapping_motifs(self):
        m1 = MotifResult(MOTIF_IR, 100, 200, 100, '+')
        m2 = MotifResult(MOTIF_IR, 150, 250, 100, '+')
        assert motifs_overlap(m1, m2) == True
    
    def test_non_overlapping_motifs(self):
        m1 = MotifResult(MOTIF_IR, 100, 200, 100, '+')
        m2 = MotifResult(MOTIF_IR, 300, 400, 100, '+')
        assert motifs_overlap(m1, m2) == False
    
    def test_different_strands(self):
        m1 = MotifResult(MOTIF_IR, 100, 200, 100, '+')
        m2 = MotifResult(MOTIF_IR, 150, 250, 100, '-')
        assert motifs_overlap(m1, m2) == False


class TestIsMotifIncluded:
    """Tests for inclusion detection."""
    
    def test_fully_included(self):
        outer = MotifResult(MOTIF_IR, 100, 300, 200, '+')
        inner = MotifResult(MOTIF_IR, 150, 250, 100, '+')
        assert is_motif_included(inner, outer) == True
    
    def test_not_included(self):
        m1 = MotifResult(MOTIF_IR, 100, 200, 100, '+')
        m2 = MotifResult(MOTIF_IR, 300, 400, 100, '+')
        assert is_motif_included(m1, m2) == False
    
    def test_different_strands(self):
        outer = MotifResult(MOTIF_IR, 100, 300, 200, '+')
        inner = MotifResult(MOTIF_IR, 150, 250, 100, '-')
        assert is_motif_included(inner, outer) == False


class TestCalculateCenteredness:
    """Tests for centeredness calculation."""
    
    def test_no_loop(self):
        motif = MotifResult(MOTIF_IR, 100, 200, 100, '+', loop=0)
        score = calculate_centeredness(motif)
        assert score == 1.0
    
    def test_with_loop(self):
        motif = MotifResult(MOTIF_IR, 100, 200, 100, '+', loop=10)
        score = calculate_centeredness(motif)
        assert 0.0 <= score <= 1.0
    
    def test_zero_length(self):
        motif = MotifResult(MOTIF_IR, 100, 100, 0, '+')
        score = calculate_centeredness(motif)
        assert score == 0.0


class TestFilterCenteredOverlaps:
    """Tests for centered overlap filtering."""
    
    def test_removes_overlaps(self, overlapping_motifs):
        filtered = filter_centered_overlaps(overlapping_motifs)
        # Should remove some overlaps
        assert len(filtered) < len(overlapping_motifs)
    
    def test_preserves_non_overlapping(self):
        motifs = [
            MotifResult(MOTIF_IR, 100, 200, 100, '+'),
            MotifResult(MOTIF_IR, 300, 400, 100, '+'),
        ]
        filtered = filter_centered_overlaps(motifs)
        assert len(filtered) == 2


class TestFilterIncludedOverlaps:
    """Tests for included overlap filtering."""
    
    def test_removes_included(self, nested_motifs):
        filtered = filter_included_overlaps(nested_motifs)
        # Should keep outer, remove inner
        assert len(filtered) == 1
        assert filtered[0].length == 200  # The outer one
    
    def test_preserves_non_included(self):
        motifs = [
            MotifResult(MOTIF_IR, 100, 200, 100, '+'),
            MotifResult(MOTIF_IR, 300, 400, 100, '+'),
        ]
        filtered = filter_included_overlaps(motifs)
        assert len(filtered) == 2


class TestClassifySubsetMotifs:
    """Tests for special subset classification."""
    
    def test_classify_ir_as_cruciform(self):
        motifs = [
            MotifResult(MOTIF_IR, 100, 200, 100, '+', loop=10),
        ]
        classified = classify_subset_motifs(motifs, min_ir_loop=5)
        assert classified[0].special == True
    
    def test_classify_mr_as_triplex(self):
        motifs = [
            MotifResult(MOTIF_MR, 100, 200, 100, '+', loop=15),
        ]
        classified = classify_subset_motifs(motifs, min_mr_loop=10)
        assert classified[0].special == True
    
    def test_below_threshold_not_special(self):
        motifs = [
            MotifResult(MOTIF_IR, 100, 200, 100, '+', loop=5),
        ]
        classified = classify_subset_motifs(motifs, min_ir_loop=10)
        assert classified[0].special == False


class TestMergeMotifLists:
    """Tests for merging motif lists."""
    
    def test_merge_two_lists(self):
        list1 = [MotifResult(MOTIF_IR, 100, 200, 100)]
        list2 = [MotifResult(MOTIF_MR, 50, 150, 100)]
        
        merged = merge_motif_lists(list1, list2)
        assert len(merged) == 2
        # Should be sorted by start
        assert merged[0].start == 50
        assert merged[1].start == 100
    
    def test_merge_empty_lists(self):
        merged = merge_motif_lists([], [])
        assert len(merged) == 0


class TestFilterByType:
    """Tests for filtering by motif type."""
    
    def test_filter_single_type(self):
        motifs = [
            MotifResult(MOTIF_IR, 100, 200, 100),
            MotifResult(MOTIF_MR, 200, 300, 100),
            MotifResult(MOTIF_IR, 300, 400, 100),
        ]
        
        filtered = filter_by_type(motifs, {MOTIF_IR})
        assert len(filtered) == 2
        assert all(m.motif_type == MOTIF_IR for m in filtered)
    
    def test_filter_multiple_types(self):
        motifs = [
            MotifResult(MOTIF_IR, 100, 200, 100),
            MotifResult(MOTIF_MR, 200, 300, 100),
            MotifResult(MOTIF_DR, 300, 400, 100),
        ]
        
        filtered = filter_by_type(motifs, {MOTIF_IR, MOTIF_MR})
        assert len(filtered) == 2


class TestFilterByStrand:
    """Tests for filtering by strand."""
    
    def test_filter_plus_strand(self):
        motifs = [
            MotifResult(MOTIF_IR, 100, 200, 100, '+'),
            MotifResult(MOTIF_IR, 200, 300, 100, '-'),
            MotifResult(MOTIF_IR, 300, 400, 100, '+'),
        ]
        
        filtered = filter_by_strand(motifs, '+')
        assert len(filtered) == 2
        assert all(m.strand == '+' for m in filtered)


class TestFilterByLength:
    """Tests for filtering by length."""
    
    def test_filter_by_min_length(self):
        motifs = [
            MotifResult(MOTIF_IR, 100, 200, 100),
            MotifResult(MOTIF_IR, 200, 250, 50),
            MotifResult(MOTIF_IR, 300, 400, 100),
        ]
        
        filtered = filter_by_length(motifs, min_length=75)
        assert len(filtered) == 2
        assert all(m.length >= 75 for m in filtered)
    
    def test_filter_by_length_range(self):
        motifs = [
            MotifResult(MOTIF_IR, 100, 200, 100),
            MotifResult(MOTIF_IR, 200, 250, 50),
            MotifResult(MOTIF_IR, 300, 500, 200),
        ]
        
        filtered = filter_by_length(motifs, min_length=60, max_length=150)
        assert len(filtered) == 1
        assert filtered[0].length == 100
