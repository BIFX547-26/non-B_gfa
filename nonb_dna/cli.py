"""
Command-line interface for non-B DNA motif detection.

Provides a command-line tool compatible with the original gfa C tool.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .config import MotifParameters
from .io import read_fasta, read_multiple_fasta
from .motif_detection import detect_all_motifs
from .filtering import filter_overlaps, classify_subset_motifs
from .output import write_gff, write_tsv, format_summary_stats


def create_parser() -> argparse.ArgumentParser:
    """Create command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Detect non-B DNA forming motifs in genomic sequences",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    # Required arguments
    parser.add_argument(
        "-seq", "--sequence",
        required=True,
        type=str,
        help="Input FASTA sequence file"
    )
    
    parser.add_argument(
        "-out", "--output",
        required=True,
        type=str,
        help="Output prefix for GFF and TSV files"
    )
    
    # G-Quadruplex parameters
    gq_group = parser.add_argument_group("G-Quadruplex parameters")
    gq_group.add_argument("--minGQrep", type=int, default=3,
                         help="Minimum G-run length")
    gq_group.add_argument("--maxGQspacer", type=int, default=7,
                         help="Maximum spacer between G-runs")
    gq_group.add_argument("--maxGQbulge", type=int, default=1,
                         help="Maximum bulge size")
    gq_group.add_argument("--skipGQ", action="store_true",
                         help="Skip G-quadruplex detection")
    
    # Mirror Repeat parameters
    mr_group = parser.add_argument_group("Mirror Repeat (Triplex) parameters")
    mr_group.add_argument("--minMRrep", type=int, default=10,
                         help="Minimum mirror repeat length")
    mr_group.add_argument("--maxMRspacer", type=int, default=100,
                         help="Maximum spacer between mirror repeats")
    mr_group.add_argument("--minMRpercent", type=float, default=75.0,
                         help="Minimum percent match")
    mr_group.add_argument("--skipMR", action="store_true",
                         help="Skip mirror repeat detection")
    
    # Inverted Repeat parameters
    ir_group = parser.add_argument_group("Inverted Repeat (Cruciform) parameters")
    ir_group.add_argument("--minIRrep", type=int, default=6,
                         help="Minimum inverted repeat length")
    ir_group.add_argument("--maxIRspacer", type=int, default=100,
                         help="Maximum spacer between inverted repeats")
    ir_group.add_argument("--minIRpercent", type=float, default=75.0,
                         help="Minimum percent match")
    ir_group.add_argument("--skipIR", action="store_true",
                         help="Skip inverted repeat detection")
    
    # Direct Repeat parameters
    dr_group = parser.add_argument_group("Direct Repeat (Slipped) parameters")
    dr_group.add_argument("--minDRrep", type=int, default=10,
                         help="Minimum direct repeat length")
    dr_group.add_argument("--maxDRspacer", type=int, default=100,
                         help="Maximum spacer between direct repeats")
    dr_group.add_argument("--minDRpercent", type=float, default=75.0,
                         help="Minimum percent match")
    dr_group.add_argument("--skipDR", action="store_true",
                         help="Skip direct repeat detection")
    
    # Short Tandem Repeat parameters
    str_group = parser.add_argument_group("Short Tandem Repeat parameters")
    str_group.add_argument("--minSTRlen", type=int, default=6,
                          help="Minimum STR unit length")
    str_group.add_argument("--minSTRnum", type=int, default=3,
                          help="Minimum number of repeats")
    str_group.add_argument("--skipSTR", action="store_true",
                          help="Skip STR detection")
    
    # Z-DNA parameters
    z_group = parser.add_argument_group("Z-DNA parameters")
    z_group.add_argument("--minZlen", type=int, default=4,
                        help="Minimum Z-DNA length")
    z_group.add_argument("--minZKV", type=float, default=10.1,
                        help="Minimum KV score")
    z_group.add_argument("--skipZ", action="store_true",
                        help="Skip Z-DNA detection")
    
    # A-Phased Repeat parameters
    apr_group = parser.add_argument_group("A-Phased Repeat (Bent DNA) parameters")
    apr_group.add_argument("--minAPRlen", type=int, default=3,
                          help="Minimum A-tract length")
    apr_group.add_argument("--maxAPRspacer", type=int, default=11,
                          help="Maximum spacer between A-tracts")
    apr_group.add_argument("--minAPRnum", type=int, default=3,
                          help="Minimum number of A-tracts")
    apr_group.add_argument("--skipAPR", action="store_true",
                          help="Skip A-phased repeat detection")
    
    # Output options
    output_group = parser.add_argument_group("Output options")
    output_group.add_argument("--no-gff", action="store_true",
                             help="Do not write GFF output file")
    output_group.add_argument("--no-tsv", action="store_true",
                             help="Do not write TSV output file")
    output_group.add_argument("--summary", action="store_true",
                             help="Print summary statistics")
    
    return parser


def args_to_params(args: argparse.Namespace) -> MotifParameters:
    """Convert command-line arguments to MotifParameters."""
    return MotifParameters(
        # G-Quadruplex
        min_gq_rep=args.minGQrep,
        max_gq_spacer=args.maxGQspacer,
        max_gq_bulge=args.maxGQbulge,
        skip_gq=args.skipGQ,
        # Mirror Repeat
        min_mr_rep=args.minMRrep,
        max_mr_spacer=args.maxMRspacer,
        min_mr_percent_match=args.minMRpercent,
        skip_mr=args.skipMR,
        # Inverted Repeat
        min_ir_rep=args.minIRrep,
        max_ir_spacer=args.maxIRspacer,
        min_ir_percent_match=args.minIRpercent,
        skip_ir=args.skipIR,
        # Direct Repeat
        min_dr_rep=args.minDRrep,
        max_dr_spacer=args.maxDRspacer,
        min_dr_percent_match=args.minDRpercent,
        skip_dr=args.skipDR,
        # Short Tandem Repeat
        min_str_len=args.minSTRlen,
        min_str_num=args.minSTRnum,
        skip_str=args.skipSTR,
        # Z-DNA
        min_zdna_len=args.minZlen,
        min_zdna_kv=args.minZKV,
        skip_zdna=args.skipZ,
        # A-Phased Repeat
        min_apr_len=args.minAPRlen,
        max_apr_spacer=args.maxAPRspacer,
        min_apr_num=args.minAPRnum,
        skip_apr=args.skipAPR,
        # Output
        output_prefix=args.output,
        write_gff=not args.no_gff,
        write_tsv=not args.no_tsv,
    )


def analyze_sequence(sequence_file: str, params: MotifParameters) -> None:
    """
    Analyze a FASTA file for non-B DNA motifs.
    
    Args:
        sequence_file: Path to input FASTA file
        params: MotifParameters configuration
    """
    # Read sequence
    print(f"Reading sequence from {sequence_file}...")
    try:
        seq_obj = read_fasta(sequence_file)
    except Exception as e:
        print(f"Error reading FASTA file: {e}", file=sys.stderr)
        sys.exit(1)
    
    print(f"Sequence ID: {seq_obj.id}")
    print(f"Sequence length: {len(seq_obj.sequence):,} bp")
    
    # Detect motifs
    print("\nDetecting non-B DNA motifs...")
    motifs = detect_all_motifs(seq_obj.sequence, params)
    
    # Filter overlaps
    print("Filtering overlaps...")
    motifs = filter_overlaps(motifs, method="centered")
    
    # Classify subsets
    print("Classifying special subsets...")
    motifs = classify_subset_motifs(motifs)
    
    print(f"\nTotal motifs detected: {len(motifs)}")
    
    # Write output files
    if params.write_gff:
        gff_file = f"{params.output_prefix}.gff"
        print(f"Writing GFF output to {gff_file}...")
        write_gff(motifs, gff_file, seqid=seq_obj.id)
    
    if params.write_tsv:
        tsv_file = f"{params.output_prefix}.tsv"
        print(f"Writing TSV output to {tsv_file}...")
        write_tsv(motifs, tsv_file, seqid=seq_obj.id)
    
    print("\nAnalysis complete!")


def main(argv: Optional[list] = None) -> int:
    """Main entry point for CLI."""
    parser = create_parser()
    args = parser.parse_args(argv)
    
    # Convert args to parameters
    params = args_to_params(args)
    
    # Validate parameters
    try:
        params.validate()
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    
    # Run analysis
    try:
        analyze_sequence(args.sequence, params)
        
        if args.summary:
            # Re-read results for summary (in real implementation, keep in memory)
            print("\n" + "=" * 60)
            print("Summary will be displayed here")
            print("=" * 60)
        
        return 0
    
    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        return 130
    
    except Exception as e:
        print(f"Error during analysis: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
