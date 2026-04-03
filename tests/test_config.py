"""
Tests for configuration and parameters.
"""

import pytest
from nonb_dna.config import (
    MotifParameters,
    MotifResult,
    MOTIF_IR,
    MOTIF_GQ,
)


class TestMotifParameters:
    """Tests for MotifParameters configuration."""
    
    def test_default_initialization(self):
        params = MotifParameters()
        assert params.min_gq_rep == 3
        assert params.max_gq_spacer == 7
        assert params.min_mr_rep == 10
        assert params.skip_gq == False
    
    def test_custom_initialization(self):
        params = MotifParameters(
            min_gq_rep=5,
            skip_gq=True,
            min_mr_rep=15
        )
        assert params.min_gq_rep == 5
        assert params.skip_gq == True
        assert params.min_mr_rep == 15
    
    def test_validation_success(self):
        params = MotifParameters()
        params.validate()  # Should not raise
    
    def test_validation_failure(self):
        params = MotifParameters(min_gq_rep=0)
        with pytest.raises(ValueError):
            params.validate()
    
    def test_percent_validation(self):
        params = MotifParameters(min_mr_percent_match=150.0)
        with pytest.raises(ValueError):
            params.validate()


class TestMotifResult:
    """Tests for MotifResult class."""
    
    def test_creation(self):
        motif = MotifResult(
            motif_type=MOTIF_IR,
            start=100,
            end=200,
            length=100,
            strand='+',
            loop=10,
            num_repeats=2
        )
        assert motif.motif_type == MOTIF_IR
        assert motif.start == 100
        assert motif.end == 200
        assert motif.length == 100
    
    def test_to_gff_line(self):
        motif = MotifResult(
            motif_type=MOTIF_GQ,
            start=100,
            end=150,
            length=50,
            strand='+',
            loop=5,
            num_repeats=4
        )
        gff_line = motif.to_gff_line("chr1", "test_source")
        
        assert "chr1" in gff_line
        assert "test_source" in gff_line
        assert "100" in gff_line
        assert "150" in gff_line
        assert "Loop=5" in gff_line
        assert "Repeats=4" in gff_line
    
    def test_to_tsv_line(self):
        motif = MotifResult(
            motif_type=MOTIF_IR,
            start=100,
            end=200,
            length=100,
            strand='-',
            loop=10,
            num_repeats=2
        )
        tsv_line = motif.to_tsv_line("seq1")
        
        parts = tsv_line.split('\t')
        assert len(parts) == 10
        assert parts[0] == "seq1"
        assert parts[1] == MOTIF_IR
        assert parts[5] == "-"
    
    def test_special_flag(self):
        motif = MotifResult(
            motif_type=MOTIF_IR,
            start=100,
            end=200,
            length=100,
            special=True
        )
        gff_line = motif.to_gff_line("chr1")
        assert "Special=1" in gff_line
