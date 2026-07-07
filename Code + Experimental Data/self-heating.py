#!/bin/python

import matplotlib.pyplot as plt
import numpy as np
from numpy.polynomial import Polynomial

# Parameters
REF_T = 31.0    # Reference temperature
A = 0.003384    # TCR of the sensors for the above reference temperature
POLY_DEGREE = 5    # Degree of the polyfit for display purposes

# Plot font sizes
plt.rcParams["font.sans-serif"] = ["Noto Sans"]
plt.rcParams["font.size"] = 18
plt.rcParams["axes.titlesize"] = 22
plt.rcParams["axes.labelsize"] = 20
plt.rcParams["axes.labelweight"] = "medium"
plt.rcParams["legend.fontsize"] = 16
plt.rcParams["figure.titlesize"] = 24

# Board 1
refR = np.loadtxt ("csv/b1-ref.csv", delimiter = ",", usecols = (54))
res = np.loadtxt ("csv/b1-self-heat.csv", delimiter = ",", usecols = (54)).T
temps = (res - refR) / (A * refR) + REF_T
timestamps = 3.25 * np.arange (0, 100) / 60
poly = Polynomial.fit (timestamps, temps, POLY_DEGREE)

plt.plot (timestamps, poly (timestamps), "r--")
plt.plot (timestamps, temps, "g-", label = "PCB 1")

# Board 2
refR = np.loadtxt ("csv/b2-ref.csv", delimiter = ",", usecols = (54))
res = np.loadtxt ("csv/b2-self-heat.csv", delimiter = ",", usecols = (54)).T
temps = (res - refR) / (A * refR) + REF_T
timestamps = 3.25 * np.arange (0, 100) / 60
poly = Polynomial.fit (timestamps, temps, POLY_DEGREE)

#plt.title ("Sensor 55 Self-Heating")
plt.plot (timestamps, poly (timestamps), "r--")
plt.plot (timestamps, temps, "b-", label = "PCB 2")
plt.xlabel ("Time (min)")
plt.ylabel ("Sensor Temperature (°C)")
plt.legend ()
plt.grid ()
plt.show ()
