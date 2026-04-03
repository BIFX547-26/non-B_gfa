# Troubleshooting Common Errors

## Error: "FASTA file not found: sequence.fasta"

### What this means:
The tool cannot find the FASTA file you specified. The filename `sequence.fasta` is just an example from the documentation - **you need to provide your own FASTA file**.

### How to fix:

#### ✅ **Quick Solution: Use the example file**
```bash
nonb-dna -seq example_sequence.fasta -out results
```

Or on Windows, double-click: **`run_example.bat`**

#### ✅ **Use your own file**

1. First, check if your file exists:
   ```bash
   # Windows Command Prompt
   dir *.fasta
   
   # PowerShell/Linux/Mac
   ls *.fasta
   ```

2. Use the correct filename:
   ```bash
   # If your file is called "genome.fasta"
   nonb-dna -seq genome.fasta -out results
   
   # If your file is in another folder (Windows)
   nonb-dna -seq C:\Data\genome.fasta -out results
   
   # If your file is in another folder (Linux/Mac)
   nonb-dna -seq /home/user/data/genome.fasta -out results
   ```

3. Or navigate to the folder containing your file first:
   ```bash
   cd path\to\your\folder
   nonb-dna -seq your_file.fasta -out results
   ```

## Other Common Errors

### Error: "nonb-dna: command not found"

**Solution:** The package is not installed. Run:
```bash
pip install -e .
```

### Error: "Invalid FASTA format"

**Solution:** Your FASTA file must:
- Start with a header line beginning with `>`
- Contain DNA sequence (A, C, G, T, N)

Example valid FASTA:
```
>my_sequence
ACGTACGTACGT
GGGGTTTTGGGG
```

### Error: "No module named 'nonb_dna'"

**Solution:** Install the package:
```bash
cd /path/to/non-B-gfa
pip install -e .
```

### Warning: "C extensions not available"

**Solution:** The package works, but for full functionality build the C extensions:
```bash
python nonb_dna/_c_extensions/build_c.py
```

See `docs/BUILD_QUICK_START.md` for GCC installation help.

## Still Having Issues?

1. Check `QUICK_RUN.md` for a step-by-step guide
2. Review the full `README.md` 
3. Try the test files in `tests/fixtures/`:
   ```bash
   nonb-dna -seq tests/fixtures/test_sequence.fasta -out test_output
   ```
