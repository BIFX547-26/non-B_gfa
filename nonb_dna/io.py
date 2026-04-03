"""
FASTA file input/output operations.

Provides functions for reading and writing FASTA format sequence files.
"""

from typing import Iterator, Tuple, Optional, Union
from pathlib import Path
try:
    from Bio import SeqIO
    from Bio.Seq import Seq
    from Bio.SeqRecord import SeqRecord
    BIOPYTHON_AVAILABLE = True
except ImportError:
    BIOPYTHON_AVAILABLE = False


class FastaSequence:
    """
    Represents a single FASTA sequence.
    
    Attributes:
        id: Sequence identifier
        description: Full FASTA header
        sequence: DNA sequence string
    """
    
    def __init__(self, seq_id: str, sequence: str, description: str = ""):
        self.id = seq_id
        self.sequence = sequence.upper()
        self.description = description or seq_id
    
    def __len__(self) -> int:
        return len(self.sequence)
    
    def __str__(self) -> str:
        return f">{self.description}\n{self.sequence}"
    
    def to_fasta(self, line_length: int = 80) -> str:
        """Format as FASTA with line wrapping."""
        lines = [f">{self.description}"]
        for i in range(0, len(self.sequence), line_length):
            lines.append(self.sequence[i:i + line_length])
        return "\n".join(lines)


def read_fasta_simple(filepath: Union[str, Path]) -> FastaSequence:
    """
    Read a single FASTA sequence from a file (simple parser).
    
    Args:
        filepath: Path to FASTA file
        
    Returns:
        FastaSequence object
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is empty or invalid FASTA format
        
    Example:
        >>> seq = read_fasta_simple("sequence.fasta")
        >>> print(seq.id, len(seq.sequence))
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"FASTA file not found: {filepath}")
    
    with open(filepath, 'r') as f:
        lines = f.readlines()
    
    if not lines:
        raise ValueError("Empty FASTA file")
    
    if not lines[0].startswith('>'):
        raise ValueError("Invalid FASTA format: header must start with '>'")
    
    # Parse header
    header = lines[0][1:].strip()
    seq_id = header.split()[0] if header else "unknown"
    
    # Parse sequence
    sequence_lines = [line.strip() for line in lines[1:] if line.strip() and not line.startswith('>')]
    sequence = ''.join(sequence_lines)
    
    if not sequence:
        raise ValueError("No sequence found in FASTA file")
    
    return FastaSequence(seq_id, sequence, header)


def read_fasta(filepath: Union[str, Path]) -> FastaSequence:
    """
    Read a single FASTA sequence from a file.
    
    Uses BioPython if available, otherwise falls back to simple parser.
    
    Args:
        filepath: Path to FASTA file
        
    Returns:
        FastaSequence object
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is empty or invalid FASTA format
    """
    if BIOPYTHON_AVAILABLE:
        return read_fasta_biopython(filepath)
    else:
        return read_fasta_simple(filepath)


def read_fasta_biopython(filepath: Union[str, Path]) -> FastaSequence:
    """
    Read a single FASTA sequence using BioPython.
    
    Args:
        filepath: Path to FASTA file
        
    Returns:
        FastaSequence object
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"FASTA file not found: {filepath}")
    
    records = list(SeqIO.parse(str(filepath), "fasta"))
    
    if not records:
        raise ValueError("No sequences found in FASTA file")
    
    if len(records) > 1:
        print(f"Warning: Multiple sequences found, using only the first one")
    
    record = records[0]
    return FastaSequence(record.id, str(record.seq), record.description)


def read_multiple_fasta(filepath: Union[str, Path]) -> Iterator[FastaSequence]:
    """
    Read multiple FASTA sequences from a file.
    
    Args:
        filepath: Path to multi-FASTA file
        
    Yields:
        FastaSequence objects
        
    Example:
        >>> for seq in read_multiple_fasta("sequences.fasta"):
        ...     print(seq.id, len(seq.sequence))
    """
    if BIOPYTHON_AVAILABLE:
        yield from read_multiple_fasta_biopython(filepath)
    else:
        yield from read_multiple_fasta_simple(filepath)


def read_multiple_fasta_biopython(filepath: Union[str, Path]) -> Iterator[FastaSequence]:
    """Read multiple sequences using BioPython."""
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"FASTA file not found: {filepath}")
    
    for record in SeqIO.parse(str(filepath), "fasta"):
        yield FastaSequence(record.id, str(record.seq), record.description)


def read_multiple_fasta_simple(filepath: Union[str, Path]) -> Iterator[FastaSequence]:
    """Read multiple sequences using simple parser."""
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"FASTA file not found: {filepath}")
    
    with open(filepath, 'r') as f:
        current_header = None
        current_seq = []
        
        for line in f:
            line = line.strip()
            if not line:
                continue
            
            if line.startswith('>'):
                # Yield previous sequence
                if current_header is not None:
                    seq_id = current_header.split()[0]
                    sequence = ''.join(current_seq)
                    yield FastaSequence(seq_id, sequence, current_header)
                
                # Start new sequence
                current_header = line[1:]
                current_seq = []
            else:
                current_seq.append(line)
        
        # Yield last sequence
        if current_header is not None:
            seq_id = current_header.split()[0]
            sequence = ''.join(current_seq)
            yield FastaSequence(seq_id, sequence, current_header)


def write_fasta(sequence: FastaSequence, filepath: Union[str, Path], 
                line_length: int = 80) -> None:
    """
    Write a FASTA sequence to a file.
    
    Args:
        sequence: FastaSequence object to write
        filepath: Output file path
        line_length: Number of characters per line (default: 80)
    """
    filepath = Path(filepath)
    
    with open(filepath, 'w') as f:
        f.write(sequence.to_fasta(line_length=line_length))
        f.write('\n')


def get_fasta_count(filepath: Union[str, Path]) -> int:
    """
    Count the number of sequences in a FASTA file.
    
    Args:
        filepath: Path to FASTA file
        
    Returns:
        Number of sequences
    """
    count = 0
    for _ in read_multiple_fasta(filepath):
        count += 1
    return count
