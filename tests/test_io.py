"""
Tests for FASTA I/O operations.
"""

import pytest
from pathlib import Path
from nonb_dna.io import (
    FastaSequence,
    read_fasta,
    read_multiple_fasta,
    write_fasta,
    get_fasta_count,
)


@pytest.fixture
def fixtures_dir():
    """Return path to test fixtures directory."""
    return Path(__file__).parent / "fixtures"


@pytest.fixture
def single_fasta(fixtures_dir):
    """Return path to single sequence FASTA file."""
    return fixtures_dir / "test_sequence.fasta"


@pytest.fixture
def multi_fasta(fixtures_dir):
    """Return path to multi-sequence FASTA file."""
    return fixtures_dir / "multi_sequence.fasta"


class TestFastaSequence:
    """Tests for FastaSequence class."""
    
    def test_creation(self):
        seq = FastaSequence("test_id", "ACGT", "test sequence")
        assert seq.id == "test_id"
        assert seq.sequence == "ACGT"
        assert seq.description == "test sequence"
    
    def test_length(self):
        seq = FastaSequence("test_id", "ACGT")
        assert len(seq) == 4
    
    def test_to_fasta(self):
        seq = FastaSequence("test_id", "ACGT", "test sequence")
        fasta_str = seq.to_fasta(line_length=2)
        assert ">test sequence" in fasta_str
        assert "AC" in fasta_str
        assert "GT" in fasta_str
    
    def test_uppercase_conversion(self):
        seq = FastaSequence("test_id", "acgt")
        assert seq.sequence == "ACGT"


class TestReadFasta:
    """Tests for reading single FASTA files."""
    
    def test_read_single_fasta(self, single_fasta):
        seq = read_fasta(single_fasta)
        assert seq.id == "test_sequence_1"
        assert len(seq.sequence) > 0
        assert seq.sequence.isupper()
    
    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            read_fasta("nonexistent_file.fasta")
    
    def test_sequence_content(self, single_fasta):
        seq = read_fasta(single_fasta)
        # Should contain only valid DNA bases
        assert all(c in "ACGTN" for c in seq.sequence)


class TestReadMultipleFasta:
    """Tests for reading multi-sequence FASTA files."""
    
    def test_read_multiple_sequences(self, multi_fasta):
        sequences = list(read_multiple_fasta(multi_fasta))
        assert len(sequences) >= 2
    
    def test_sequence_ids(self, multi_fasta):
        sequences = list(read_multiple_fasta(multi_fasta))
        ids = [seq.id for seq in sequences]
        assert "sequence_1" in ids or "sequence_2" in ids
    
    def test_all_uppercase(self, multi_fasta):
        sequences = list(read_multiple_fasta(multi_fasta))
        for seq in sequences:
            assert seq.sequence.isupper()


class TestWriteFasta:
    """Tests for writing FASTA files."""
    
    def test_write_and_read(self, tmp_path):
        # Create a sequence
        original = FastaSequence("test_id", "ACGTACGT", "test description")
        
        # Write to file
        output_file = tmp_path / "output.fasta"
        write_fasta(original, output_file)
        
        # Read it back
        read_seq = read_fasta(output_file)
        
        # Verify
        assert read_seq.id == original.id
        assert read_seq.sequence == original.sequence
    
    def test_line_wrapping(self, tmp_path):
        # Create long sequence
        seq = FastaSequence("test", "A" * 100)
        
        # Write with specific line length
        output_file = tmp_path / "output.fasta"
        write_fasta(seq, output_file, line_length=50)
        
        # Read file and check format
        with open(output_file, 'r') as f:
            lines = f.readlines()
        
        # Should have header + at least 2 sequence lines
        assert len(lines) >= 3
        # Sequence lines should be ≤ 50 chars (plus newline)
        for line in lines[1:]:
            assert len(line.strip()) <= 50


class TestGetFastaCount:
    """Tests for counting sequences in FASTA files."""
    
    def test_single_sequence_count(self, single_fasta):
        count = get_fasta_count(single_fasta)
        assert count == 1
    
    def test_multiple_sequence_count(self, multi_fasta):
        count = get_fasta_count(multi_fasta)
        assert count >= 2
