"""
Integration tests for C library wrapper.

These tests verify the C library integration works correctly.
They will be skipped if the C library is not compiled.
"""

import pytest
from nonb_dna._c_extensions.c_wrapper import is_c_library_available, get_wrapper
from nonb_dna import (
    MotifParameters,
    detect_all_motifs,
    find_inverted_repeats,
    find_g_quadruplexes,
)
from nonb_dna.io import read_fasta


# Skip all tests if C library not available
pytestmark = pytest.mark.skipif(
    not is_c_library_available(),
    reason="C library not compiled. Run: python nonb_dna/_c_extensions/build_c.py"
)


class TestCWrapper:
    """Tests for C library wrapper."""
    
    def test_library_loads(self):
        """Test that C library can be loaded."""
        assert is_c_library_available()
        wrapper = get_wrapper()
        assert wrapper is not None
    
    def test_set_sequence(self):
        """Test setting DNA sequence."""
        wrapper = get_wrapper()
        test_seq = "ACGTACGTACGT"
        wrapper.set_sequence(test_seq)
        # If no exception, test passes
    
    def test_call_findIR(self):
        """Test calling findIR function."""
        wrapper = get_wrapper()
        test_seq = "ACGTACGTACGT" * 10
        wrapper.set_sequence(test_seq)
        
        count = wrapper.call_findIR(
            min_rep=6,
            max_spacer=100,
            percent_match=75,
            short_spacer=0,
            seq_len=len(test_seq)
        )
        
        # Should return number of results
        assert isinstance(count, int)
        assert count >= 0
    
    def test_call_findGQ(self):
        """Test calling findGQ function."""
        wrapper = get_wrapper()
        # Sequence with G-runs
        test_seq = "GGGTTTGGGTTTGGGTTTGGG" * 5
        wrapper.set_sequence(test_seq)
        
        count = wrapper.call_findGQ(min_gq=3, max_spacer=7)
        
        assert isinstance(count, int)
        assert count >= 0


class TestMotifDetectionIntegration:
    """Integration tests for motif detection with C library."""
    
    def test_find_inverted_repeats_basic(self):
        """Test IR detection returns results."""
        params = MotifParameters(min_ir_rep=6)
        # Simple palindromic sequence
        test_seq = "ACGTACGTACGTACGT" * 10
        
        results = find_inverted_repeats(test_seq, params)
        assert isinstance(results, list)
    
    def test_find_g_quadruplexes_basic(self):
        """Test GQ detection with G-rich sequence."""
        params = MotifParameters(min_gq_rep=3, max_gq_spacer=7)
        # G-quadruplex forming sequence
        test_seq = "GGGTTTGGGTTTGGGTTTGGG" * 5
        
        results = find_g_quadruplexes(test_seq, params)
        assert isinstance(results, list)
    
    def test_detect_all_motifs_integration(self):
        """Test full detection pipeline."""
        params = MotifParameters()
        test_seq = "ACGT" * 100  # Simple test sequence
        
        motifs = detect_all_motifs(test_seq, params)
        assert isinstance(motifs, list)
    
    def test_skip_flags_respected(self):
        """Test that skip flags prevent detection."""
        params = MotifParameters(skip_ir=True, skip_gq=True)
        test_seq = "ACGT" * 100
        
        motifs = detect_all_motifs(test_seq, params)
        
        # Should have no IR or GQ motifs
        ir_motifs = [m for m in motifs if m.motif_type == "Inverted_Repeat"]
        gq_motifs = [m for m in motifs if m.motif_type == "G_Quadruplex"]
        
        assert len(ir_motifs) == 0
        assert len(gq_motifs) == 0


class TestSequenceProcessing:
    """Test sequence loading and processing."""
    
    def test_long_sequence(self):
        """Test with longer sequence."""
        wrapper = get_wrapper()
        # 10K base sequence
        test_seq = "ACGTACGTACGTACGT" * 625
        assert len(test_seq) == 10000
        
        wrapper.set_sequence(test_seq)
        # Should not raise exception
    
    def test_sequence_with_n(self):
        """Test sequence with N bases."""
        wrapper = get_wrapper()
        test_seq = "ACGTNNNACGT"
        wrapper.set_sequence(test_seq)
        # Should handle N bases


class TestResultExtraction:
    """Test extracting results from C arrays."""
    
    def test_get_results_empty(self):
        """Test getting results when count is 0."""
        wrapper = get_wrapper()
        results = wrapper.get_results(wrapper.irep, 0)
        assert results == []
    
    def test_result_structure(self):
        """Test that results have expected fields."""
        wrapper = get_wrapper()
        test_seq = "ACGT" * 100
        wrapper.set_sequence(test_seq)
        
        count = wrapper.call_findIR(6, 100, 75, 0, len(test_seq))
        
        if count > 0:
            results = wrapper.get_results(wrapper.irep, min(count, 5))
            
            for r in results:
                assert 'start' in r
                assert 'end' in r
                assert 'length' in r
                assert 'loop' in r
                assert 'num_repeats' in r
                assert 'strand' in r
                assert 'special' in r


def test_c_library_info():
    """Display information about C library."""
    if is_c_library_available():
        print("\n✓ C library is available and loaded")
        wrapper = get_wrapper()
        print(f"✓ Wrapper created successfully")
    else:
        print("\n✗ C library not available")
        print("  Run: python nonb_dna/_c_extensions/build_c.py")
