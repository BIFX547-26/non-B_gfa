"""
C wrapper for non-B DNA motif detection functions.

This module provides ctypes-based wrappers around the compiled C library.
"""

import ctypes
import os
import platform
from pathlib import Path
from typing import List, Optional
import numpy as np


def get_library_path() -> Optional[Path]:
    """Get the path to the compiled C library."""
    system = platform.system()
    
    if system == "Windows":
        lib_name = "libnonb.dll"
    elif system == "Darwin":
        lib_name = "libnonb.dylib"
    else:
        lib_name = "libnonb.so"
    
    # Look in the _c_extensions directory
    lib_dir = Path(__file__).parent
    lib_path = lib_dir / lib_name
    
    if lib_path.exists():
        return lib_path
    
    return None


def load_c_library():
    """Load the compiled C library."""
    lib_path = get_library_path()
    
    if lib_path is None:
        raise FileNotFoundError(
            "C library not found. Please run: python nonb_dna/_c_extensions/build_c.py"
        )
    
    try:
        return ctypes.CDLL(str(lib_path))
    except Exception as e:
        raise RuntimeError(f"Failed to load C library: {e}")


# Try to load library at import time
try:
    _c_lib = load_c_library()
    C_LIBRARY_AVAILABLE = True
except (FileNotFoundError, RuntimeError) as e:
    _c_lib = None
    C_LIBRARY_AVAILABLE = False
    _load_error = str(e)


class CRep(ctypes.Structure):
    """C structure for REP (motif result)."""
    _fields_ = [
        ("start", ctypes.c_int),
        ("loop", ctypes.c_int),
        ("len", ctypes.c_int),
        ("num", ctypes.c_int),
        ("end", ctypes.c_int),
        ("sub", ctypes.c_int),
        ("strand", ctypes.c_int),
        ("special", ctypes.c_int),
    ]


# Maximum sizes from gfa.h
MAX_DNA = 300000000
MAX_REPS = 2500000


class CLibraryWrapper:
    """
    Wrapper around the C library functions.
    
    This class provides Python-friendly interfaces to the C motif detection functions.
    """
    
    def __init__(self):
        if not C_LIBRARY_AVAILABLE:
            raise RuntimeError(f"C library not available: {_load_error}")
        
        self.lib = _c_lib
        self._setup_function_signatures()
        self._allocate_global_arrays()
    
    def _setup_function_signatures(self):
        """Set up ctypes function signatures."""
        # Define return types and argument types for C functions
        
        # int findIR(int mincrf, int cspacer, int cut, int shortSpacer, int total_bases)
        self.lib.findIR.argtypes = [ctypes.c_int] * 5
        self.lib.findIR.restype = ctypes.c_int
        
        # int findMR(int minmir, int mspacer, int total_bases)
        self.lib.findMR.argtypes = [ctypes.c_int] * 3
        self.lib.findMR.restype = ctypes.c_int
        
        # int findDR(int mindir, int maxdir, int dspacer, int total_bases)
        self.lib.findDR.argtypes = [ctypes.c_int] * 4
        self.lib.findDR.restype = ctypes.c_int
        
        # int findGQ(int minGQ, int maxGQspacer)
        self.lib.findGQ.argtypes = [ctypes.c_int] * 2
        self.lib.findGQ.restype = ctypes.c_int
        
        # int findZDNA(int minZ, int total_bases)
        self.lib.findZDNA.argtypes = [ctypes.c_int] * 2
        self.lib.findZDNA.restype = ctypes.c_int
        
        # int findSTR(int minSTR, int maxSTR, int minSTRlen, int minReps, int total_bases)
        self.lib.findSTR.argtypes = [ctypes.c_int] * 5
        self.lib.findSTR.restype = ctypes.c_int
        
        # int findAPR(int minAPR, int maxAPR, int minATracts, int total_bases)
        self.lib.findAPR.argtypes = [ctypes.c_int] * 4
        self.lib.findAPR.restype = ctypes.c_int
        
        # void rcdna(int total_bases)
        self.lib.rcdna.argtypes = [ctypes.c_int]
        self.lib.rcdna.restype = None
        
        # void cdna(int total_bases)
        self.lib.cdna.argtypes = [ctypes.c_int]
        self.lib.cdna.restype = None
    
    def _allocate_global_arrays(self):
        """Get pointers to global arrays in the C library."""
        # Access global arrays
        try:
            # DNA sequence arrays
            self.dna = (ctypes.c_char * (MAX_DNA + 1)).in_dll(self.lib, "dna")
            self.dna2 = (ctypes.c_char * (MAX_DNA + 1)).in_dll(self.lib, "dna2")
            self.dna3 = (ctypes.c_char * (MAX_DNA + 1)).in_dll(self.lib, "dna3")
            
            # Result arrays
            self.irep = (CRep * (MAX_REPS + 1)).in_dll(self.lib, "irep")
            self.mrep = (CRep * (MAX_REPS + 1)).in_dll(self.lib, "mrep")
            self.drep = (CRep * (MAX_REPS + 1)).in_dll(self.lib, "drep")
            self.grep = (CRep * (MAX_REPS + 1)).in_dll(self.lib, "grep")
            self.zrep = (CRep * (MAX_REPS + 1)).in_dll(self.lib, "zrep")
            self.srep = (CRep * (MAX_REPS + 1)).in_dll(self.lib, "srep")
            self.arep = (CRep * (MAX_REPS + 1)).in_dll(self.lib, "arep")
            
        except Exception as e:
            raise RuntimeError(f"Failed to access global arrays: {e}")
    
    def set_sequence(self, sequence: str):
        """
        Load DNA sequence into the C library's global array.
        
        Args:
            sequence: DNA sequence string (uppercase A, C, G, T)
        """
        if len(sequence) > MAX_DNA:
            raise ValueError(f"Sequence too long: {len(sequence)} > {MAX_DNA}")
        
        # Convert to lowercase for C code (C code uses lowercase)
        seq_lower = sequence.lower().encode('ascii')
        
        # Copy to C array
        for i, char in enumerate(seq_lower):
            self.dna[i] = char
        self.dna[len(seq_lower)] = b'\0'
        
        # Generate complement and reverse complement
        seq_len = len(sequence)
        self.lib.rcdna(seq_len)
        self.lib.cdna(seq_len)
    
    def call_findIR(self, min_rep: int, max_spacer: int, percent_match: int,
                    short_spacer: int, seq_len: int) -> int:
        """Call findIR C function."""
        # Calculate cut parameter from percent match
        cut = int((100 - percent_match) * min_rep / 100)
        return self.lib.findIR(min_rep, max_spacer, cut, short_spacer, seq_len)
    
    def call_findMR(self, min_rep: int, max_spacer: int, seq_len: int) -> int:
        """Call findMR C function."""
        return self.lib.findMR(min_rep, max_spacer, seq_len)
    
    def call_findDR(self, min_rep: int, max_rep: int, max_spacer: int, seq_len: int) -> int:
        """Call findDR C function."""
        return self.lib.findDR(min_rep, max_rep, max_spacer, seq_len)
    
    def call_findGQ(self, min_gq: int, max_spacer: int) -> int:
        """Call findGQ C function."""
        return self.lib.findGQ(min_gq, max_spacer)
    
    def call_findZDNA(self, min_z: int, seq_len: int) -> int:
        """Call findZDNA C function."""
        return self.lib.findZDNA(min_z, seq_len)
    
    def call_findSTR(self, min_str: int, max_str: int, min_len: int,
                     min_reps: int, seq_len: int) -> int:
        """Call findSTR C function."""
        return self.lib.findSTR(min_str, max_str, min_len, min_reps, seq_len)
    
    def call_findAPR(self, min_apr: int, max_apr: int, min_tracts: int, seq_len: int) -> int:
        """Call findAPR C function."""
        return self.lib.findAPR(min_apr, max_apr, min_tracts, seq_len)
    
    def get_results(self, rep_array, count: int) -> List[dict]:
        """
        Extract results from a C REP array.
        
        Args:
            rep_array: C array of CRep structures
            count: Number of results to extract
        
        Returns:
            List of dictionaries with motif information
        """
        results = []
        for i in range(count):
            rep = rep_array[i]
            results.append({
                'start': rep.start + 1,  # Convert to 1-based
                'end': rep.end + 1,      # Convert to 1-based
                'length': rep.len,
                'loop': rep.loop,
                'num_repeats': rep.num,
                'strand': '+' if rep.strand == 0 else '-',
                'special': rep.special == 1,
                'sub': rep.sub,
            })
        return results


# Global wrapper instance (lazy loading)
_wrapper_instance = None


def get_wrapper() -> CLibraryWrapper:
    """Get the global C library wrapper instance."""
    global _wrapper_instance
    
    if _wrapper_instance is None:
        _wrapper_instance = CLibraryWrapper()
    
    return _wrapper_instance


def is_c_library_available() -> bool:
    """Check if the C library is available."""
    return C_LIBRARY_AVAILABLE
