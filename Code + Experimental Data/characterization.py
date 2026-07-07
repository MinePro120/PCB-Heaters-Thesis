#!/bin/python

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from numpy.polynomial import Polynomial
import csv

# Parameters
CHAR_CSV_FILENAME = "csv/char-data.csv"    # Characterization data
TEMP_POINTS = 12    # Number of temperature points
DATA_POINTS = 10    # Number of measurements for each temperature
FROM_END = False    # Take measurements from the end of each temperature
SHOW_GRAPHS = True
BINS = 10
BAR_COLOR = "#66aad7"

# Plot font sizes
plt.rcParams["font.sans-serif"] = ["Noto Sans"]
plt.rcParams["font.size"] = 18
plt.rcParams["axes.titlesize"] = 22
plt.rcParams["axes.labelsize"] = 20
plt.rcParams["axes.labelweight"] = "medium"
plt.rcParams["figure.titlesize"] = 24

def calcRmse (x, y):
    return np.sqrt (np.mean ((x - y) ** 2))

def calcRSquared (x, y, poly):
    return np.sum ((np.mean (y) - poly (x)) ** 2)\
        / np.sum ((np.mean (y) - y) ** 2)


# Board 1
res = np.empty ((TEMP_POINTS, 64))
temps1 = np.empty (TEMP_POINTS)

# Parse CSV
with open (CHAR_CSV_FILENAME) as csvFile:
    reader = csv.reader (csvFile)
    row = next (reader)
    i = 0
    while True:
        if row[0] == "b1":
            temps1[i] = row[1]
            tempRes = np.empty ((DATA_POINTS, 64))
            j = 0
            while True:
                try:
                    row = next (reader)
                except StopIteration:
                    break
                if row[0] == "b1" or row[0] == "b2":
                    break
                tempRes[j] = np.asarray (row, dtype = np.float64)
                j += 1
                if j == DATA_POINTS:
                    if FROM_END:
                        j = 0
                    else:
                        break
            res[i] = np.mean (tempRes, axis = 0)
            i += 1
        else:
            try:
                row = next (reader)
            except StopIteration:
                break

print ("PCB 1 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~\n")
print (f"Ref. res. @ {temps1[0]} *C:")
print (",".join (map (str, np.round (res[0], 5))))
print ()

# Histogram with (reference) temperatures of 30 *C
if (SHOW_GRAPHS):
    plt.figure ()
    plt.hist (res[0], bins = BINS, color = BAR_COLOR, edgecolor = "black",\
              lw = 0.5)
    plt.gca ().set_axisbelow (True)    # Send grid to bottom
    plt.grid ()
    plt.yticks (range (0, 19, 2))
    #plt.title ("PCB 1 Sensor Histogram (30 °C)", weight = "bold")
    plt.xlabel ("Sensor Resistance (Ω)")
    plt.ylabel ("Number of Sensors")

# Linear regressions
res = res.T
rSquares = np.empty (64)
polyTemps1 = np.empty ((64, TEMP_POINTS))
coefs = np.empty ((64, 2))
if (SHOW_GRAPHS):
    plt.figure ()
    plt.plot (res.T, np.repeat (temps1.reshape ((1, -1)), 64, axis = 0).T, ".",\
              zorder = 2)
    plt.gca ().set_prop_cycle (None)    # Reset plot colors
for i in range (64):
    poly = Polynomial.fit (res[i], temps1, 1)
    polyTemps1[i] = poly (res[i])
    coefs[i] = poly.convert ().coef
    rSquares[i] = calcRSquared (res[i], temps1, poly)
    if (SHOW_GRAPHS):
        plt.plot (res[i], poly (res[i]), lw = 1, zorder = 1)
meanRSquared1 = round (np.mean (rSquares), 5)

if (SHOW_GRAPHS):
    #plt.title ("PCB 1 Sensor Linear Regressions", weight = "bold")
    #plt.yticks (temps1)
    plt.xlabel ("Sensor Resistance (Ω)")
    plt.ylabel ("Sensor Temperature (°C)")
    plt.gca ().set_axisbelow (True)    # Send grid to bottom
    plt.grid ()
    plt.show ()
    meanFig = plt.figure ("mean")
    meanRes = np.mean (res, axis = 0)
    poly = Polynomial.fit (meanRes, temps1, 1)
    plt.plot (meanRes, temps1, "go")
    plt.plot (meanRes, poly (meanRes), "g-")

tcr1 = 1 / (temps1[0] - coefs[:, 0])
meanTcr1 = np.mean (tcr1)
for i in range (0, TEMP_POINTS):
    print (f"Mean res. @ {temps1[i]} *C: {round (np.mean (res[:, i]), 3)}")
print ("Mean R^2:", meanRSquared1)
print ("Linear models RMSE:", round (calcRmse (np.tile (temps1, 64),\
                                               polyTemps1.flatten ()), 3))
print ("Max absolute error:",\
       round (np.max (np.abs (np.tile (temps1, 64) - polyTemps1.flatten ())), 3))
print (f"Mean TCR @ {temps1[0]} *C: {round (meanTcr1, 6)}\n")


# Board 2
res = np.empty ((TEMP_POINTS, 64))
temps2 = np.empty (TEMP_POINTS)

# Parse CSV
with open (CHAR_CSV_FILENAME) as csvFile:
    reader = csv.reader (csvFile)
    row = next (reader)
    i = 0
    while True:
        if row[0] == "b2":
            temps2[i] = row[1]
            tempRes = np.empty ((DATA_POINTS, 64))
            j = 0
            while True:
                try:
                    row = next (reader)
                except StopIteration:
                    break
                if row[0] == "b1" or row[0] == "b2":
                    break
                tempRes[j] = np.asarray (row, dtype = np.float64)
                j += 1
                if j == DATA_POINTS:
                    if FROM_END:
                        j = 0
                    else:
                        break
            res[i] = np.mean (tempRes, axis = 0)
            i += 1
        else:
            try:
                row = next (reader)
            except StopIteration:
                break

print ("PCB 2 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~\n")
print (f"Ref. res. @ {temps1[0]} *C:")
print (",".join (map (str, np.round (res[0], 5))))
print ()

# Histogram with (reference) temperatures of 30 *C
if (SHOW_GRAPHS):
    histFig = plt.figure ()
    plt.hist (res[0], bins = BINS, color = BAR_COLOR, edgecolor = "black",\
              lw = 0.5)
    plt.gca ().set_axisbelow (True)    # Send grid to bottom
    plt.grid ()
    #plt.yticks (range (0, 19, 2))
    #plt.title ("PCB 2 Sensor Histogram (30 °C)", weight = "bold")
    plt.xlabel ("Sensor Resistance (Ω)")
    plt.ylabel ("Number of Sensors")

# Linear regressions
res = res.T
rSquares = np.empty (64)
polyTemps2 = np.empty ((64, TEMP_POINTS))
coefs = np.empty ((64, 2))
if (SHOW_GRAPHS):
    regFig = plt.figure ()
    plt.plot (res.T, np.repeat (temps2.reshape ((1, -1)), 64, axis = 0).T, ".",\
              zorder = 2)
    plt.gca ().set_prop_cycle (None)    # Reset plot colors
for i in range (64):
    poly = Polynomial.fit (res[i], temps2, 1)
    polyTemps2[i] = poly (res[i])
    coefs[i] = poly.convert ().coef
    rSquares[i] = calcRSquared (res[i], temps2, poly)
    if (SHOW_GRAPHS):
        plt.plot (res[i], poly (res[i]), lw = 1, zorder = 1)
meanRSquared2 = round (np.mean (rSquares), 5)

if (SHOW_GRAPHS):
    #plt.title ("PCB 2 Sensor Linear Regressions", weight = "bold")
    #plt.yticks (temps2)
    plt.xlabel ("Sensor Resistance (Ω)")
    plt.ylabel ("Sensor Temperature (°C)")
    plt.gca ().set_axisbelow (True)    # Send grid to bottom
    plt.grid ()
    histFig.show ()
    regFig.show ()
    plt.figure ("mean")
    #plt.title ("Mean Sensor Linear Regressions", weight = "bold")
    #plt.yticks (temps2)
    meanRes = np.mean (res, axis = 0)
    poly = Polynomial.fit (meanRes, temps2, 1)
    plt.plot (meanRes, temps2, "bs", label = "_nolegend_")
    plt.plot (meanRes, poly (meanRes), "b-", label = "_nolegend_")
    plt.grid ()
    plt.xlabel ("Mean Sensor Resistance (Ω)")
    plt.ylabel ("Sensor Temperature (°C)")
    line1 = Line2D ([0], [0], color = "g", marker = "o")
    line2 = Line2D ([0], [0], color = "b", marker = "s")
    plt.legend ([line1, line2], [f"PCB 1 (R² = {meanRSquared1})",\
                                 f"PCB 2 (R² = {meanRSquared2})"])
    plt.show ()

tcr2 = 1 / (temps2[0] - coefs[:, 0])
meanTcr2 = np.mean (tcr2)
for i in range (0, TEMP_POINTS):
    print (f"Mean res. @ {temps2[i]} *C: {round (np.mean (res[:, i]), 3)}")
print ("Mean R^2:", meanRSquared2)
print ("Linear models RMSE:", round (calcRmse (np.tile (temps2, 64),\
                                               polyTemps2.flatten ()), 3))
print ("Max absolute error:",\
       round (np.max (np.abs (np.tile (temps2, 64) - polyTemps2.flatten ())), 3))
print (f"Mean TCR @ {temps2[0]} *C: {round (meanTcr2, 6)}\n")

print (f"Mean TCR of both PCBs @ {temps1[0]} *C:",\
       round (np.mean (np.array ([meanTcr1, meanTcr2])), 6))
print ("Linear model RMSE of both PCBs:",\
       round (calcRmse (np.concatenate ((np.tile (temps1, 64),\
                                         np.tile (temps2, 64))),\
                        np.concatenate ((polyTemps1.flatten (),\
                                         polyTemps2.flatten ()))), 3))
