@echo off
REM Example script to run non-B DNA motif detection
REM Make sure you have installed the package: pip install -e .

echo Running non-B DNA motif detection on example_sequence.fasta...
echo.

nonb-dna -seq example_sequence.fasta -out example_results --summary

echo.
echo Analysis complete! Check example_results.gff and example_results.tsv for results.
pause
