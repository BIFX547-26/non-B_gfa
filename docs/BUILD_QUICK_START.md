# Quick Start: Building the C Extensions

## TL;DR

```bash
# 1. Install GCC (if not already installed)
# See platform-specific instructions below

# 2. Build the C library
python nonb_dna/_c_extensions/build_c.py

# 3. Test it works
python -c "from nonb_dna._c_extensions.c_wrapper import is_c_library_available; print('C library available:', is_c_library_available())"

# 4. Run the package
nonb-dna -seq sequence.fasta -out results
```

## Platform-Specific GCC Installation

### Windows

**Option 1: MinGW-w64 (Recommended)**
1. Download from: https://www.mingw-w64.org/downloads/
2. Install to `C:\mingw-w64\`
3. Add to PATH: `C:\mingw-w64\bin`
4. Verify: `gcc --version`

**Option 2: TDM-GCC**
1. Download from: https://jmeubank.github.io/tdm-gcc/
2. Run installer (automatically adds to PATH)
3. Verify: `gcc --version`

**Option 3: MSYS2**
```bash
# Download and install MSYS2 from https://www.msys2.org/
# Then in MSYS2 terminal:
pacman -S mingw-w64-x86_64-gcc
```

### macOS

```bash
# Install Xcode Command Line Tools
xcode-select --install

# Or install via Homebrew
brew install gcc
```

### Linux (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install build-essential
```

### Linux (CentOS/RHEL)

```bash
sudo yum groupinstall "Development Tools"
```

## Building

Once GCC is installed:

```bash
cd /path/to/non-B-gfa
python nonb_dna/_c_extensions/build_c.py
```

Expected output:
```
============================================================
Building C Extensions for non-B DNA Detection
============================================================

Compiling C library...
Command: gcc -O2 -fPIC -shared ...
Source files: 17
Output: .../nonb_dna/_c_extensions/libnonb.dll
✓ Successfully compiled libnonb.dll
✓ Library size: 123,456 bytes

Verifying library...
✓ Library loaded successfully
✓ Found functions: findIR, findMR, findDR, findGQ, findZDNA, findSTR, findAPR

============================================================
Build complete!
============================================================
```

## Verifying the Build

```python
from nonb_dna._c_extensions.c_wrapper import is_c_library_available

if is_c_library_available():
    print("✓ C library is ready!")
else:
    print("✗ C library not available")
```

## Running Tests

```bash
# Run C integration tests
pytest tests/test_c_integration.py -v

# Run all tests
pytest tests/ -v
```

## Using the Package

```python
from nonb_dna import detect_all_motifs, MotifParameters
from nonb_dna.io import read_fasta

# Read sequence
seq = read_fasta("my_sequence.fasta")

# Detect motifs
params = MotifParameters()
motifs = detect_all_motifs(seq.sequence, params)

print(f"Found {len(motifs)} motifs")
```

## Troubleshooting

### "gcc not found"
- Make sure GCC is installed
- Check it's in your PATH: `gcc --version`
- Restart terminal after installation

### "Library not found" at runtime
- Make sure build_c.py completed successfully
- Check file exists: `nonb_dna/_c_extensions/libnonb.dll` (or .so/.dylib)
- Permissions: ensure file is readable

### Compilation errors
- Check GCC version: `gcc --version` (needs 4.8+)
- On Windows: use MinGW-w64, not old MinGW
- Check C source files exist in `non-B_gfa/`

### "Failed to access global arrays"
- This is rare - try rebuilding
- Check if symbols are exported: `nm libnonb.dll` (Unix)

## Alternative: Skip C Integration

The package works without C (but motif detection won't work):

```python
# All these work without C library:
from nonb_dna import MotifResult, MotifParameters
from nonb_dna.io import read_fasta, write_fasta
from nonb_dna.sequence import reverse_complement, gc_content
from nonb_dna.filtering import filter_overlaps
from nonb_dna.output import write_gff, write_tsv

# Only these need C library:
from nonb_dna import detect_all_motifs  # ⚠️ Returns empty without C
```

## Docker Alternative

If you have trouble with GCC, use Docker:

```dockerfile
FROM python:3.11
RUN apt-get update && apt-get install -y build-essential
COPY . /app
WORKDIR /app
RUN python nonb_dna/_c_extensions/build_c.py
RUN pip install -e .
CMD ["nonb-dna", "--help"]
```

Build and run:
```bash
docker build -t nonb-dna .
docker run -v $(pwd):/data nonb-dna -seq /data/sequence.fasta -out /data/results
```

## Getting Help

1. Check `docs/C_INTEGRATION_GUIDE.md` for detailed info
2. Run build script with verbose output
3. Open an issue with build log if stuck

## Success Indicators

✓ Build script exits with code 0  
✓ Library file exists in `_c_extensions/`  
✓ `is_c_library_available()` returns `True`  
✓ Tests pass: `pytest tests/test_c_integration.py`  
✓ CLI returns motifs: `nonb-dna -seq test.fasta -out test`  
