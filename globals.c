/*
 * globals.c - Global variable definitions for non-B DNA library
 * 
 * This file defines the global arrays used by the motif detection functions.
 * These globals are declared as 'extern' in gfa.h and are shared across
 * all detection modules.
 */

#include "gfa.h"

/* DNA sequence arrays */
char dna[MAX_DNA + 1];      /* Primary DNA sequence */
char dna2[MAX_DNA + 1];     /* Reverse complement DNA */
char dna3[MAX_DNA + 1];     /* Complement DNA */

/* G-quadruplex detection arrays */
int nGisls = 0;             /* Number of G islands */
int nCisls = 0;             /* Number of C islands */
G_Island gisle[5*MAX_REPS + 1];      /* G islands */
G_Island rcgisle[5*MAX_REPS + 1];    /* Reverse complement G islands */

/* A-phased repeats detection array */
potential_Bent_DNA pAPRs[5*MAX_REPS + 1];

/* Motif result arrays - one for each motif type */
REP irep[MAX_REPS + 1];     /* Inverted repeats */
REP mrep[MAX_REPS + 1];     /* Mirror repeats */
REP drep[MAX_REPS + 1];     /* Direct repeats */
REP grep[MAX_REPS + 1];     /* G-quadruplexes */
REP zrep[MAX_REPS + 1];     /* Z-DNA */
REP srep[MAX_REPS + 1];     /* Short tandem repeats */
REP arep[MAX_REPS + 1];     /* A-phased repeats */
