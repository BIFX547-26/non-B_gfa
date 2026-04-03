"""
Tests for output formatting functions.
"""

import pytest
from pathlib import Path
from nonb_dna.config import MotifResult, MOTIF_IR, MOTIF_GQ, MOTIF_MR
from nonb_dna.output import (
    write_gff,
    write_tsv,
    format_summary_stats,
    write_summary,
)


@pytest.fixture
def sample_motifs():
    """Create sample motifs for testing."""
    return [
        MotifResult(MOTIF_IR, 100, 150, 50, '+', 10, 2),
        MotifResult(MOTIF_GQ, 200, 250, 50, '+', 5, 4),
        MotifResult(MOTIF_MR, 300, 400, 100, '-', 20, 2, special=True),
    ]


class TestWriteGFF:
    """Tests for GFF output."""
    
    def test_write_gff_creates_file(self, tmp_path, sample_motifs):
        output_file = tmp_path / "output.gff"
        write_gff(sample_motifs, output_file, seqid="test_seq")
        
        assert output_file.exists()
    
    def test_gff_content(self, tmp_path, sample_motifs):
        output_file = tmp_path / "output.gff"
        write_gff(sample_motifs, output_file, seqid="test_seq")
        
        with open(output_file, 'r') as f:
            content = f.read()
        
        assert "##gff-version 2" in content
        assert "test_seq" in content
        assert "Inverted_Repeat" in content
        assert "G_Quadruplex" in content
    
    def test_gff_sorting(self, tmp_path):
        # Create unsorted motifs
        motifs = [
            MotifResult(MOTIF_IR, 300, 350, 50),
            MotifResult(MOTIF_GQ, 100, 150, 50),
            MotifResult(MOTIF_MR, 200, 250, 50),
        ]
        
        output_file = tmp_path / "output.gff"
        write_gff(motifs, output_file, seqid="seq")
        
        with open(output_file, 'r') as f:
            lines = [l for l in f.readlines() if not l.startswith('#')]
        
        # Extract start positions from non-comment lines
        positions = []
        for line in lines:
            parts = line.split('\t')
            if len(parts) >= 4:
                positions.append(int(parts[3]))
        
        # Should be sorted
        assert positions == sorted(positions)


class TestWriteTSV:
    """Tests for TSV output."""
    
    def test_write_tsv_creates_file(self, tmp_path, sample_motifs):
        output_file = tmp_path / "output.tsv"
        write_tsv(sample_motifs, output_file, seqid="test_seq")
        
        assert output_file.exists()
    
    def test_tsv_header(self, tmp_path, sample_motifs):
        output_file = tmp_path / "output.tsv"
        write_tsv(sample_motifs, output_file, seqid="test_seq", add_header=True)
        
        with open(output_file, 'r') as f:
            first_line = f.readline()
        
        assert "SeqID" in first_line
        assert "MotifType" in first_line
        assert "Start" in first_line
    
    def test_tsv_content(self, tmp_path, sample_motifs):
        output_file = tmp_path / "output.tsv"
        write_tsv(sample_motifs, output_file, seqid="test_seq")
        
        with open(output_file, 'r') as f:
            lines = f.readlines()
        
        # Should have header + 3 motifs
        assert len(lines) >= 4


class TestFormatSummaryStats:
    """Tests for summary statistics formatting."""
    
    def test_empty_motifs(self):
        summary = format_summary_stats([])
        assert "No motifs detected" in summary
    
    def test_basic_summary(self, sample_motifs):
        summary = format_summary_stats(sample_motifs)
        assert "Total motifs detected: 3" in summary
        assert "Inverted_Repeat" in summary
        assert "G_Quadruplex" in summary
    
    def test_special_count(self, sample_motifs):
        summary = format_summary_stats(sample_motifs)
        assert "Special subsets" in summary
        assert "1" in summary  # One special motif


class TestWriteSummary:
    """Tests for writing summary reports."""
    
    def test_write_summary_creates_file(self, tmp_path, sample_motifs):
        output_file = tmp_path / "summary.txt"
        write_summary(sample_motifs, output_file)
        
        assert output_file.exists()
    
    def test_summary_content(self, tmp_path, sample_motifs):
        output_file = tmp_path / "summary.txt"
        write_summary(sample_motifs, output_file)
        
        with open(output_file, 'r') as f:
            content = f.read()
        
        assert "Non-B DNA Motif Detection Summary" in content
        assert "Inverted_Repeat" in content
        assert "100" in content  # Start position
