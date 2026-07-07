#!/bin/python

import numpy as np
import csv

# Parameters
CHAR_CSV_FILENAME = "csv/char-data.csv"    # Characterization data
TEMP = 84.8    # Temperature to take measurements from
REF_T = 31.0    # Reference temperature
A = 0.003384    # TCR of the sensors for the above reference temperature


# Board 1
res = np.empty ((0, 64))

# Parse CSV
with open (CHAR_CSV_FILENAME) as csvFile:
    reader = csv.reader (csvFile)
    row = next (reader)
    while True:
        if row[0] == "b1" and float (row[1]) == TEMP:
            while True:
                try:
                    row = next (reader)
                except StopIteration:
                    break
                if row[0] == "b1" or row[0] == "b2":
                    break
                res = np.vstack ([np.asarray (row, dtype = np.float64),\
                                  res])
        else:
            try:
                row = next (reader)
            except StopIteration:
                break

meanRes = np.mean (res, axis = 0)
mad = np.mean (np.abs (res - meanRes), axis = 0)
tempRes = mad / (meanRes / (1 / A + TEMP - REF_T))
print ("PCB 1")
print (f"Mean res. @ {TEMP} *C: {round (np.mean (meanRes), 3)} Ω")
print (f"Mean MAD: {round (np.mean (mad * 1000), 3)} mΩ")
print (f"Mean Temperature Resolution: {round (np.mean (tempRes), 3)} *C\n")


# Board 2
res = np.empty ((0, 64))

# Parse CSV
with open (CHAR_CSV_FILENAME) as csvFile:
    reader = csv.reader (csvFile)
    row = next (reader)
    while True:
        if row[0] == "b2" and float (row[1]) == TEMP:
            while True:
                try:
                    row = next (reader)
                except StopIteration:
                    break
                if row[0] == "b1" or row[0] == "b2":
                    break
                res = np.vstack ([np.asarray (row, dtype = np.float64),\
                                  res])
        else:
            try:
                row = next (reader)
            except StopIteration:
                break

meanRes = np.mean (res, axis = 0)
mad = np.mean (np.abs (res - meanRes), axis = 0)
tempRes = mad / (meanRes / (1 / A + TEMP - REF_T))
print ("PCB 2")
print (f"Mean res. @ {TEMP} *C: {round (np.mean (meanRes), 3)} Ω")
print (f"Mean MAD: {round (np.mean (mad * 1000), 3)} mΩ")
print (f"Mean Temperature Resolution: {round (np.mean (tempRes), 3)} *C\n")
