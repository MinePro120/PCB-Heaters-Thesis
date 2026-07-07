#!/bin/python

import math, itertools
from colorama import Fore as fore, Style as style

# Parameters
pi = math.pi
R_TOLERANCE = 1 / 100
R_RTD = 0.61
R_LEAD = 0.8
R_MUX = 4
R_REF = 130
RTD_COUNT = 64
RTD_INTER_LEAD = 0.1
COPPER_TEMP_COEFFICIENT = 0.393 / 100
C_TOLERANCE = 1 / 100
TEMP_REF = 25
TEMP_MIN = 0
TEMP_MAX = 120
MATCH_THRESHOLD = 95    # percent
# PGA filter
R_PGA_CM = 8450
C_PGA_CM = 4.7 / 10 ** 9
C_PGA_DIFF = 10 * C_PGA_CM
# Reference filter
R_REF_CM = 8450
C_REF_CM = 4.7 / 10 ** 9
C_REF_DIFF = 10 * C_REF_CM

# PGA filter differential (nominal)
print ("PGA differential filter")
rEq = R_RTD + 2 * (R_PGA_CM + R_LEAD + R_MUX)
bwPgaDiff = round (1 / (2 * pi * C_PGA_DIFF * rEq), 1)
print ("Bandwidth (nominal):", bwPgaDiff, "Hz")

# PGA filter differential (worst-case)
rVals = [R_PGA_CM * (1 - R_TOLERANCE), R_PGA_CM * (1 + R_TOLERANCE)]
cVals = [C_PGA_DIFF * (1 - C_TOLERANCE), C_PGA_DIFF * (1 + C_TOLERANCE)]
rRtdVals = [R_RTD * (1 + COPPER_TEMP_COEFFICIENT * (TEMP_MIN - TEMP_REF)),
            R_RTD * (1 + COPPER_TEMP_COEFFICIENT * (TEMP_MAX - TEMP_REF))]
cobinations = itertools.product (rVals, cVals, rRtdVals)
results = []
for comb in cobinations:
    r = comb[0]
    c = comb[1]
    rRtd = comb[2]
    # The worst case appears when both the resistors have maximum positive or
    # negative inaccuracies
    rEq = rRtd + 2 * (r + R_LEAD + R_MUX)
    results.append (round (1 / (2 * pi * c * rEq), 1))
print ("Bandwidth variance (worst-case): (", min (results),
       ", ", max (results), " Hz)\n", sep = "")
bwPgaDiffWorstCase = [min (results), max (results)]

# PGA filter common-mode (nominal)
print ("PGA common-mode filter")
rEqFirst1 = R_PGA_CM + R_MUX + R_LEAD + RTD_COUNT * (R_RTD + RTD_INTER_LEAD)\
    + R_REF
rEqFirst2 = rEqFirst1 - R_RTD
rEqLast1 = R_PGA_CM + R_MUX + R_LEAD + R_RTD + R_REF
rEqLast2 = rEqLast1 - R_RTD
bwPgaCmFirst1 = round (1 / (2 * pi * C_PGA_CM * rEqFirst1), 1)
bwPgaCmFirst2 = round (1 / (2 * pi * C_PGA_CM * rEqFirst2), 1)
bwPgaCmLast1 = round (1 / (2 * pi * C_PGA_CM * rEqLast1), 1)
bwPgaCmLast2 = round (1 / (2 * pi * C_PGA_CM * rEqLast2), 1)
print ("Bandwidths (first sensor, nominal): [",
       bwPgaCmFirst1, ", ", bwPgaCmFirst2, " Hz]", sep = "")
print ("Bandwidths (last sensor, nominal): [",
       bwPgaCmLast1, ", ", bwPgaCmLast2, " Hz]", sep = "")

# PGA filter common-mode (worst-case)
rVals = [R_PGA_CM * (1 - R_TOLERANCE), R_PGA_CM * (1 + R_TOLERANCE)]
cVals = [C_PGA_CM * (1 - C_TOLERANCE), C_PGA_CM * (1 + C_TOLERANCE)]
rRtdVals = [R_RTD * (1 + COPPER_TEMP_COEFFICIENT * (TEMP_MIN - TEMP_REF)),
            R_RTD * (1 + COPPER_TEMP_COEFFICIENT * (TEMP_MAX - TEMP_REF))]
cobinations = itertools.product (rVals, cVals, rRtdVals)
results = [[], [], [], []]
for comb in cobinations:
    r = comb[0]
    c = comb[1]
    rRtd = comb[2]
    rEqFirst1 = r + R_MUX + R_LEAD + RTD_COUNT * (rRtd + RTD_INTER_LEAD) + R_REF
    rEqFirst2 = rEqFirst1 - rRtd
    rEqLast1 = r + R_MUX + R_LEAD + rRtd + R_REF
    rEqLast2 = rEqLast1 - rRtd
    results[0].append (round (1 / (2 * pi * c * rEqFirst1), 1))
    results[1].append (round (1 / (2 * pi * c * rEqFirst2), 1))
    results[2].append (round (1 / (2 * pi * c * rEqLast1), 1))
    results[3].append (round (1 / (2 * pi * c * rEqLast2), 1))
print ("Bandwidths (first sensor, worst-case): [(",
       min (results[0]), ", ", max(results[0]), "), (",
       min (results[1]), ", ", max(results[1]), ") Hz]", sep = "")
print ("Bandwidths (last sensor, worst-case): [(",
       min (results[2]), ", ", max(results[2]), "), (",
       min (results[3]), ", ", max(results[3]), ") Hz]\n", sep = "")

# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

# Rref filter differential (nominal)
print ("Rref differential filter")
rEq = R_REF + 2 * R_REF_CM
bwRefDiff = round (1 / (2 * pi * C_REF_DIFF * rEq), 1)
print ("Bandwidth (nominal):", bwRefDiff, "Hz")

# Rref filter differential (worst-case)
rVals = [R_REF_CM * (1 - R_TOLERANCE), R_REF_CM * (1 + R_TOLERANCE)]
cVals = [C_REF_DIFF * (1 - C_TOLERANCE), C_REF_DIFF * (1 + C_TOLERANCE)]
cobinations = itertools.product (rVals, cVals)
results = []
for comb in cobinations:
    r = comb[0]
    c = comb[1]
    rEq = R_REF + 2 * r
    results.append (round (1 / (2 * pi * c * rEq), 1))
print ("Bandwidth variance (worst-case): (", min (results), ", ", max (results),
       " Hz)\n", sep = "")
bwRefDiffWorstCase = [min (results), max (results)]

# Rref filter common-mode (nominal)
print ("Rref common-mode filter")
rEq1 = R_REF + R_REF_CM
rEq2 = R_REF_CM
bwRefCm1 = round (1 / (2 * pi * C_REF_CM * rEq1), 1)
bwRefCm2 = round (1 / (2 * pi * C_REF_CM * rEq2), 1)
print ("Bandwidths (nominal): [", bwRefCm1, ", ", bwRefCm2, " Hz]", sep = "")

# Rref filter common-mode (worst-case)
rVals = [R_REF_CM * (1 - R_TOLERANCE), R_REF_CM * (1 + R_TOLERANCE)]
cVals = [C_REF_CM * (1 - C_TOLERANCE), C_REF_CM * (1 + C_TOLERANCE)]
cobinations = itertools.product (rVals, cVals)
results = [[], []]
for comb in cobinations:
    r = comb[0]
    c = comb[1]
    rEq1 = R_REF + r
    rEq2 = r
    results[0].append (round (1 / (2 * pi * c * rEq1), 1))
    results[1].append (round (1 / (2 * pi * c * rEq2), 1))
print ("Bandwidths (worst-case): [(", min (results[0]), ", ", max(results[0]),
       "), (", min (results[1]), ", ", max(results[1]), ") Hz]\n", sep = "")

# Calculate match percentage
match = 100 * (1 - abs (bwPgaDiff - bwRefDiff) / ((bwPgaDiff + bwRefDiff) / 2))
print ("Match percentage of the differential filters (nominal): ", fore.GREEN\
       if match > MATCH_THRESHOLD else fore.RED, round (match, 1), " %",
       style.RESET_ALL, sep = "")
match = 100 * min (1 - abs (a - b) / ((a + b) / 2) for a in bwPgaDiffWorstCase\
                   for b in bwRefDiffWorstCase)
print ("Match percentage of the differential filters (worst-case): ",
       fore.GREEN if match > MATCH_THRESHOLD else fore.RED, round (match, 1),
       " %", sep = "")
