# C Extension Integration Guide

## Overview

The nonb_dna package includes Python wrappers for the C motif detection algorithms. The C code provides high-performance implementations of the 7 motif detection functions.

## Status

✅ **Python Wrappers**: Complete  
✅ **Build Script**: Complete  
⚠️ **Compilation**: Requires GCC/MinGW  

## Prerequisites

### Windows
Install MinGW or TDM-GCC:
- **MinGW-w64**: https://www.mingw-w64.org/
- **TDM-GCC**: https://jmeubank.github.io/tdm-gcc/
- Or use MSYS2: https://www.msys2.org/

After installation, ensure `gcc` is in your PATH:
```bash
gcc --version
```

### macOS
Install Xcode Command Line Tools:
```bash
xcode-select --install
```

### Linux
Install build-essential:
```bash
sudo apt-get install build-essential
```

## Building the C Library

Once GCC is installed, build the library:

```bash
# From the repository root
python nonb_dna/_c_extensions/build_c.py
```

This will:
1. Compile all C source files from `non-B_gfa/`
2. Create a shared library (`libnonb.dll`, `.so`, or `.dylib`)
3. Place it in `nonb_dna/_c_extensions/`
4. Verify the library can be loaded

## What Gets Compiled

The build script compiles 17 C source files:
- `findIR.c` - Inverted repeats detection
- `findMR.c` - Mirror repeats detection
- `findDR.c` - Direct repeats detection
- `findGQ.c` - G-quadruplex detection
- `findZDNA.c` - Z-DNA detection
- `findSTR.c` - Short tandem repeats detection
- `findAPR.c` - A-phased repeats detection
- Plus 10 utility files (sequence processing, I/O, etc.)

## How It Works

### 1. C Wrapper Layer

The `c_wrapper.py` module uses ctypes to:
- Load the compiled shared library
- Define function signatures
- Access global arrays (DNA sequences, result arrays)
- Provide Python-friendly interfaces

### 2. Motif Detection Functions

Each detection function in `motif_detection.py`:
1. Checks if C library is available
2. Loads sequence into C global array
3. Calls the C function via ctypes
4. Extracts results from C result arrays
5. Converts to Python `MotifResult` objects

### 3. Memory Management

The C code uses pre-allocated global arrays:
- `dna[MAX_DNA]` - Forward strand (300 MB)
- `dna2[MAX_DNA]` - Reverse complement
- `dna3[MAX_DNA]` - Complement
- `irep[MAX_REPS]`, `mrep[MAX_REPS]`, etc. - Results

## Usage After Building

```python
from nonb_dna import detect_all_motifs, MotifParameters
from nonb_dna.io import read_fasta

# Check if C library is available
from nonb_dna._c_extensions.c_wrapper import is_c_library_available
print(f"C library available: {is_c_library_available()}")

# Use normally if available
seq = read_fasta("sequence.fasta")
params = MotifParameters()
motifs = detect_all_motifs(seq.sequence, params)
```

## Troubleshooting

### Library Not Found

If you see: `C library not available. Run: python nonb_dna/_c_extensions/build_c.py`

Solutions:
1. Install GCC/MinGW
2. Run the build script
3. Verify `libnonb.dll/.so/.dylib` exists in `nonb_dna/_c_extensions/`

### Compilation Errors

**Missing headers:**
```bash
# Make sure you have standard C libraries
gcc -v
```

**Link errors:**
The build script handles platform-specific linking automatically.

**Permission errors:**
```bash
# Run as administrator on Windows, or use sudo on Linux/Mac
```

### Runtime Errors

**"Failed to load C library":**
- Check library file exists
- Verify it's the correct architecture (32-bit vs 64-bit)
- On Windows, ensure no DLL dependencies are missing

**"Failed to access global arrays":**
- This indicates a symbol visibility issue
- Try adding `-fvisibility=default` to compiler flags

## Alternative: Pure Python Implementation

If C compilation is not possible, you can:

1. **Use placeholders** (current behavior):
   - Functions return empty lists
   - All Python utilities still work

2. **Implement pure Python versions**:
   - Slower but portable
   - Good for prototyping/testing
   - See `docs/PURE_PYTHON_FALLBACK.md` (to be created)

3. **Use existing tools**:
   - BioPython for some motif types
   - Custom regex-based detection
   - Other specialized libraries

## Performance

### With C Library (compiled):
- **Speed**: 100-1000x faster than pure Python
- **Memory**: Uses pre-allocated global arrays
- **Capacity**: Up to 300 MB sequences

### Without C Library:
- Python utilities work (I/O, filtering, output)
- Motif detection returns empty results
- Good for pipeline development and testing

## Architecture

```
Python Application
        ↓
nonb_dna.motif_detection
        ↓
_c_extensions.c_wrapper (ctypes)
        ↓
libnonb.dll/.so/.dylib (compiled C)
        ↓
findIR/MR/DR/GQ/ZDNA/STR/APR functions
```

## Build Customization

Edit `build_c.py` to customize:
- Compiler flags
- Optimization level
- Target architecture
- Output location

Example:
```python
def get_compiler_flags():
    return ["-O3", "-fPIC", "-shared", "-march=native"]
```

## Testing

After building, run tests:
```bash
# Test C wrapper
pytest tests/test_c_integration.py -v

# Test full pipeline
pytest tests/ -v

# Test specific motif type
python -c "from nonb_dna import *; print(find_inverted_repeats('ACGT'*100, MotifParameters()))"
```

## Continuous Integration

For CI/CD pipelines, ensure GCC is available:

**GitHub Actions:**
```yaml
- name: Install GCC
  run: |
    sudo apt-get update
    sudo apt-get install -y build-essential

- name: Build C Extensions
  run: python nonb_dna/_c_extensions/build_c.py
```

**Docker:**
```dockerfile
FROM python:3.11
RUN apt-get update && apt-get install -y build-essential
COPY . /app
WORKDIR /app
RUN python nonb_dna/_c_extensions/build_c.py
RUN pip install -e .
```

## Support

If you encounter issues:
1. Check this guide
2. Verify GCC installation
3. Check `build_c.py` output for errors
4. Open an issue with compilation log

## Future Enhancements

Planned improvements:
- [ ] Cython alternative implementation
- [ ] Numba-accelerated pure Python
- [ ] Conda binary packages
- [ ] Pre-compiled wheels for PyPI
- [ ] Rust bindings for memory safety
