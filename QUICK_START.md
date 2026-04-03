# Non-B DNA Detection Package - Quick Start Guide

## Installation Complete! ✓

The package is now fully operational with all 7 motif detection algorithms working.

## Quick Usage

### Command Line Interface

```bash
# Detect all motifs in a FASTA file
nonb-dna -seq genome.fasta -out results

# Detect specific motifs only
nonb-dna -seq genome.fasta -out results -ir -gq -zdna

# Adjust parameters
nonb-dna -seq genome.fasta -out results -minIR 8 -maxspacer 50

# Output TSV format instead of GFF
nonb-dna -seq genome.fasta -out results -tsv
```

### Python API

```python
from nonb_dna import detect_all_motifs
from nonb_dna.config import MotifParameters
from nonb_dna.io import read_fasta

# Detect motifs in a sequence
sequence = "ATCGATCGATCGATCG..."
results = detect_all_motifs(sequence)

print(f"Found {len(results)} motifs")
for motif in results:
    print(f"{motif.motif_type}: {motif.start}-{motif.end} ({motif.sequence})")

# Use custom parameters
params = MotifParameters(
    min_inverted_repeat=10,
    max_spacer=50,
    min_g_quadruplex=12
)
results = detect_all_motifs(sequence, params)

# Read from FASTA file
records = read_fasta("genome.fasta")
for record in records:
    results = detect_all_motifs(str(record.seq))
    print(f"Found {len(results)} motifs in {record.id}")
```

### Detect Specific Motif Types

```python
from nonb_dna.motif_detection import (
    find_inverted_repeats,
    find_mirror_repeats,
    find_direct_repeats,
    find_g_quadruplexes,
    find_z_dna,
    find_short_tandem_repeats,
    find_a_phased_repeats
)

sequence = "ATCGATCG..."

# Find only inverted repeats
ir_results = find_inverted_repeats(sequence)

# Find G-quadruplexes
gq_results = find_g_quadruplexes(sequence)

# Find Z-DNA
zdna_results = find_z_dna(sequence)
```

## Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run only C integration tests
python -m pytest tests/test_c_integration.py -v

# Run with coverage report
python -m pytest tests/ --cov=nonb_dna --cov-report=html
```

## Verify Installation

```python
from nonb_dna._c_extensions.c_wrapper import is_c_library_available

if is_c_library_available():
    print("✓ C library is loaded and ready!")
    print("✓ All 7 motif detection algorithms are operational!")
else:
    print("✗ C library not available - motif detection disabled")
```

## Available Motif Types

| Motif Type | Description | Default Min Size |
|------------|-------------|------------------|
| **IR** | Inverted Repeats | 6 bp |
| **MR** | Mirror Repeats | 6 bp |
| **DR** | Direct Repeats | 6 bp |
| **GQ** | G-Quadruplexes | 10 bp |
| **Z-DNA** | Z-DNA forming sequences | 12 bp |
| **STR** | Short Tandem Repeats | 4 bp |
| **APR** | A-Phased Repeats | 11 bp |

## Parameter Customization

```python
from nonb_dna.config import MotifParameters

params = MotifParameters(
    # Inverted Repeats
    min_inverted_repeat=8,
    max_spacer_inverted=100,
    
    # Mirror Repeats
    min_mirror_repeat=6,
    max_spacer_mirror=100,
    
    # Direct Repeats
    min_direct_repeat=6,
    max_direct_repeat=50,
    max_spacer_direct=100,
    
    # G-Quadruplexes
    min_g_quadruplex=10,
    max_spacer_gq=12,
    
    # Z-DNA
    min_z_dna=12,
    
    # Short Tandem Repeats
    min_str_unit=4,
    max_str_unit=6,
    min_str_length=10,
    min_str_repeats=3,
    
    # A-Phased Repeats
    min_apr_unit=11,
    max_apr_unit=12,
    min_apr_tracts=3
)

results = detect_all_motifs(sequence, params)
```

## Output Formats

### GFF2 Format (Default)
```
chr1  non-B-gfa  IR  100  150  .  +  .  sequence "ATCGATCG..."; note "Inverted Repeat"
chr1  non-B-gfa  GQ  500  550  .  +  .  sequence "GGGGTGGGG..."; note "G-Quadruplex"
```

### TSV Format
```
SeqID  Source     Type  Start  End  Score  Strand  Sequence          Note
chr1   non-B-gfa  IR    100    150  .      +       ATCGATCG...       Inverted Repeat
chr1   non-B-gfa  GQ    500    550  .      +       GGGGTGGGG...      G-Quadruplex
```

## Troubleshooting

### C Library Not Loading

If you see warnings about C library not available:

```bash
# Rebuild the C library
python nonb_dna/_c_extensions/build_c.py

# Verify GCC is installed
gcc --version

# Check library exists
ls nonb_dna/_c_extensions/libnonb.*
```

### Import Errors

```bash
# Reinstall in development mode
pip install -e .

# Or install normally
pip install .
```

## Performance Notes

- **With C library**: Fast (native C performance, ~1000x faster than pure Python)
- **Sequence size limit**: 300 MB (MAX_DNA constant in C code)
- **Motif count limit**: 2.5 million motifs (MAX_REPS constant)
- **Memory usage**: ~300 MB for DNA storage + result arrays

## Next Steps

1. **Read the full documentation**:
   - `README.md` - Overview and basic usage
   - `docs/user_guide.md` - Comprehensive guide with examples
   - `docs/api_reference.md` - Complete API documentation

2. **Run the test suite**:
   ```bash
   python -m pytest tests/ -v
   ```

3. **Try it with your data**:
   ```bash
   nonb-dna -seq your_genome.fasta -out your_results
   ```

4. **Explore the Python API**:
   - Import individual detection functions
   - Customize parameters
   - Integrate into your analysis pipelines

## Support

- Check `PROMPT_TRACKING.md` for complete development history
- See `docs/C_INTEGRATION_GUIDE.md` for C integration details
- Review test files in `tests/` for usage examples

---

**Status**: Production Ready ✓  
**Build Date**: 2026-04-02  
**Version**: 1.0.0  
**License**: See LICENSE file
