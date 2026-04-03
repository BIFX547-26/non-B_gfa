# Quick Run Guide

This guide helps you get started quickly with the nonb-dna tool.

## The Error You're Seeing

If you see this error:
```
Error reading FASTA file: FASTA file not found: sequence.fasta
```

This means you're trying to run the tool with a filename that doesn't exist. `sequence.fasta` is just an example name used in documentation - you need to use your own FASTA file!

## How to Fix It

### Option 1: Use the Example File (Recommended for Testing)

An example FASTA file (`example_sequence.fasta`) is included in this repository.

**On Windows:**
```cmd
nonb-dna -seq example_sequence.fasta -out example_results --summary
```

Or simply double-click `run_example.bat`

**On Linux/Mac:**
```bash
nonb-dna -seq example_sequence.fasta -out example_results --summary
```

Or run:
```bash
bash run_example.sh
```

### Option 2: Use Your Own FASTA File

1. **Make sure your FASTA file exists** in the current directory (or provide the full path)
2. **Use the correct filename** in the command

For example, if your file is called `my_genome.fasta`:
```bash
nonb-dna -seq my_genome.fasta -out my_results
```

If your file is in a different directory:
```bash
# Windows
nonb-dna -seq C:\path\to\your\file.fasta -out results

# Linux/Mac
nonb-dna -seq /path/to/your/file.fasta -out results
```

### Option 3: Create Your Own Test File

Create a file called `test.fasta` with this content:
```
>my_test_sequence
ACGTACGTACGTACGTACGTACGTACGTACGT
GGGGTTTTGGGGTTTTGGGGTTTTGGGGTTTT
AAAAAAAAAATTTTTTTTTTAAAAAAAAAATTTTTTTTTT
```

Then run:
```bash
nonb-dna -seq test.fasta -out test_results --summary
```

## What is a FASTA File?

A FASTA file is a text file containing DNA sequences in this format:
```
>sequence_name_or_description
ACGTACGTACGTACGT
GGGGTTTTGGGGTTTT
```

- The first line starts with `>` followed by a sequence name
- Following lines contain the DNA sequence (A, C, G, T)

## Common Issues

### "File not found"
- Check that the file exists: `dir` (Windows) or `ls` (Linux/Mac)
- Make sure you're in the right directory: `cd` to change directory
- Use the full path to the file if needed

### "Invalid FASTA format"
- Make sure the first line starts with `>`
- Check that the sequence only contains valid DNA letters (A, C, G, T, N)

## Need Help?

- Check the full documentation: `README.md`
- See all available options: `nonb-dna --help`
- Try the example files in `tests/fixtures/` directory
