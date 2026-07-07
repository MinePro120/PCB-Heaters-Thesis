#!/bin/python

import matplotlib.pyplot as plt
import numpy as np
from numpy.polynomial import Polynomial

# Parameters
REF_T = 31.0    # Reference temperature
A = 0.003384    # TCR of the sensors for the above reference temperature
POLY_DEGREE = 5    # Poly degree to smooth the curves for slope calculation

# Plot font sizes
plt.rcParams["font.sans-serif"] = ["Noto Sans"]
plt.rcParams["font.size"] = 18
plt.rcParams["axes.titlesize"] = 22
plt.rcParams["axes.labelsize"] = 20
plt.rcParams["axes.labelweight"] = "medium"
plt.rcParams["legend.fontsize"] = 16
plt.rcParams["figure.titlesize"] = 24

# Board 1

# Variant 2
refR = np.loadtxt ("csv/b1-ref.csv", delimiter = ",", usecols = (57, 58))
sensData = np.loadtxt ("csv/b1-trans-var-2.csv", delimiter = ",")
tcData = np.loadtxt ("csv/b1-trans-var-2-tc.csv", delimiter = ",")
refRVias, refRStd = refR[0], refR[1]
resVias, resStd = sensData[:, 1], sensData[:, 2]
timestamps = sensData[:, 0] / 1000
tcTemps = tcData[:, 1]
tcTimestamps = tcData[:, 0] / 1000
tempsVias = (resVias - np.tile (refRVias, len (resVias)))\
    / (A * np.tile (refRVias, len (resVias))) + REF_T
tempsStd = (resStd - np.tile (refRStd, len (resStd)))\
    / (A * np.tile (refRStd, len (resStd))) + REF_T

# Smooth curves with a poly fit and calculate max slopes
poly = Polynomial.fit (timestamps, tempsStd, POLY_DEGREE)
stdMaxSlope = np.max (np.diff (poly (timestamps)) / np.diff (timestamps))
poly = Polynomial.fit (timestamps, tempsVias, POLY_DEGREE)
viasMaxSlope = np.max (np.diff (poly (timestamps)) / np.diff (timestamps))
poly = Polynomial.fit (tcTimestamps, tcTemps, POLY_DEGREE)
tcMaxSlope = np.max (np.diff (poly (tcTimestamps)) / np.diff (tcTimestamps))

plt.figure ()
plt.plot (timestamps, tempsVias, "g-",\
          label = f"Variant 2 ({round (viasMaxSlope, 1)} °C/s max)")
plt.plot (timestamps, tempsStd, "b-",\
          label = f"Variant 1 ({round (stdMaxSlope, 1)} °C/s max)")
plt.plot (tcTimestamps, tcTemps, "r-", marker = ".",\
          label = f"TC ({round (tcMaxSlope, 1)} °C/s max)")
#plt.title ("PCB 1 Variant 2 Transient Response")
plt.xlabel ("Time (s)")
plt.ylabel ("Temperature (°C)")
plt.legend ()
plt.grid ()


# Variant 3
refR = np.loadtxt ("csv/b1-ref.csv", delimiter = ",", usecols = (61, 62))
sensData = np.loadtxt ("csv/b1-trans-var-3.csv", delimiter = ",")
tcData = np.loadtxt ("csv/b1-trans-var-3-tc.csv", delimiter = ",")
refRVias, refRStd = refR[0], refR[1]
resVias, resStd = sensData[:, 1], sensData[:, 2]
timestamps = sensData[:, 0] / 1000
tcTemps = tcData[:, 1]
tcTimestamps = tcData[:, 0] / 1000
tempsVias = (resVias - np.tile (refRVias, len (resVias)))\
    / (A * np.tile (refRVias, len (resVias))) + REF_T
tempsStd = (resStd - np.tile (refRStd, len (resStd)))\
    / (A * np.tile (refRStd, len (resStd))) + REF_T

# Smooth curves with a poly fit and calculate max slopes
poly = Polynomial.fit (timestamps, tempsStd, POLY_DEGREE)
stdMaxSlope = np.max (np.diff (poly (timestamps)) / np.diff (timestamps))
poly = Polynomial.fit (timestamps, tempsVias, POLY_DEGREE)
viasMaxSlope = np.max (np.diff (poly (timestamps)) / np.diff (timestamps))
poly = Polynomial.fit (tcTimestamps, tcTemps, POLY_DEGREE)
tcMaxSlope = np.max (np.diff (poly (tcTimestamps)) / np.diff (tcTimestamps))

plt.figure ()
plt.plot (timestamps, tempsVias, "g-",\
          label = f"Variant 3 ({round (viasMaxSlope, 1)} °C/s max)")
plt.plot (timestamps, tempsStd, "b-",\
          label = f"Variant 1 ({round (stdMaxSlope, 1)} °C/s max)")
plt.plot (tcTimestamps, tcTemps, "r-", marker = ".",\
          label = f"TC ({round (tcMaxSlope, 1)} °C/s max)")
#plt.title ("PCB 1 Variant 3 Transient Response")
plt.xlabel ("Time (s)")
plt.ylabel ("Temperature (°C)")
plt.legend ()
plt.grid ()
plt.show ()


# Board 2

# Variant 2
refR = np.loadtxt ("csv/b2-ref.csv", delimiter = ",", usecols = (57, 58))
sensData = np.loadtxt ("csv/b2-trans-var-2.csv", delimiter = ",")
tcData = np.loadtxt ("csv/b2-trans-var-2-tc.csv", delimiter = ",")
refRVias, refRStd = refR[0], refR[1]
resVias, resStd = sensData[:, 1], sensData[:, 2]
timestamps = sensData[:, 0] / 1000
tcTemps = tcData[:, 1]
tcTimestamps = tcData[:, 0] / 1000
tempsVias = (resVias - np.tile (refRVias, len (resVias)))\
    / (A * np.tile (refRVias, len (resVias))) + REF_T
tempsStd = (resStd - np.tile (refRStd, len (resStd)))\
    / (A * np.tile (refRStd, len (resStd))) + REF_T

# Smooth curves with a poly fit and calculate max slopes
poly = Polynomial.fit (timestamps, tempsStd, POLY_DEGREE)
stdMaxSlope = np.max (np.diff (poly (timestamps)) / np.diff (timestamps))
poly = Polynomial.fit (timestamps, tempsVias, POLY_DEGREE)
viasMaxSlope = np.max (np.diff (poly (timestamps)) / np.diff (timestamps))
poly = Polynomial.fit (tcTimestamps, tcTemps, POLY_DEGREE)
tcMaxSlope = np.max (np.diff (poly (tcTimestamps)) / np.diff (tcTimestamps))

plt.figure ()
plt.plot (timestamps, tempsVias, "g-",\
          label = f"Variant 2 ({round (viasMaxSlope, 1)} °C/s max)")
plt.plot (timestamps, tempsStd, "b-",\
          label = f"Variant 1 ({round (stdMaxSlope, 1)} °C/s max)")
plt.plot (tcTimestamps, tcTemps, "r-", marker = ".",\
          label = f"TC ({round (tcMaxSlope, 1)} °C/s max)")
#plt.title ("PCB 2 Variant 2 Transient Response")
plt.xlabel ("Time (s)")
plt.ylabel ("Temperature (°C)")
plt.legend ()
plt.grid ()


# Variant 3
refR = np.loadtxt ("csv/b2-ref.csv", delimiter = ",", usecols = (61, 62))
sensData = np.loadtxt ("csv/b2-trans-var-3.csv", delimiter = ",")
tcData = np.loadtxt ("csv/b2-trans-var-3-tc.csv", delimiter = ",")
refRVias, refRStd = refR[0], refR[1]
resVias, resStd = sensData[:, 1], sensData[:, 2]
timestamps = sensData[:, 0] / 1000
tcTemps = tcData[:, 1]
tcTimestamps = tcData[:, 0] / 1000
tempsVias = (resVias - np.tile (refRVias, len (resVias)))\
    / (A * np.tile (refRVias, len (resVias))) + REF_T
tempsStd = (resStd - np.tile (refRStd, len (resStd)))\
    / (A * np.tile (refRStd, len (resStd))) + REF_T

# Smooth curves with a poly fit and calculate max slopes
poly = Polynomial.fit (timestamps, tempsStd, POLY_DEGREE)
stdMaxSlope = np.max (np.diff (poly (timestamps)) / np.diff (timestamps))
poly = Polynomial.fit (timestamps, tempsVias, POLY_DEGREE)
viasMaxSlope = np.max (np.diff (poly (timestamps)) / np.diff (timestamps))
poly = Polynomial.fit (tcTimestamps, tcTemps, POLY_DEGREE)
tcMaxSlope = np.max (np.diff (poly (tcTimestamps)) / np.diff (tcTimestamps))

plt.figure ()
plt.plot (timestamps, tempsVias, "g-",\
          label = f"Variant 3 ({round (viasMaxSlope, 1)} °C/s max)")
plt.plot (timestamps, tempsStd, "b-",\
          label = f"Variant 1 ({round (stdMaxSlope, 1)} °C/s max)")
plt.plot (tcTimestamps, tcTemps, "r-", marker = ".",\
          label = f"TC ({round (tcMaxSlope, 1)} °C/s max)")
#plt.title ("PCB 2 Variant 3 Transient Response")
plt.xlabel ("Time (s)")
plt.ylabel ("Temperature (°C)")
plt.legend ()
plt.grid ()
plt.show ()
