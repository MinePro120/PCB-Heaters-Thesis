#!/bin/python

import numpy as np
from numpy.polynomial import Polynomial
from PIL import Image, ImageFilter
from scipy.interpolate import RBFInterpolator
import csv, os

# Parameters
SENSOR_CSV_FILENAME = "csv/b2-low.csv"
THERMAL_IMG_FILENAME = "images/b2-low-1-bw-crop.png"
FIT_CSV_FILENAME = "csv/camera-fits.csv"
TEST_ONLY_SENS = False    # Test only sensors (instead of all points)
POINTS_PER_MM = 2.0    # Points per dimension
REF_T = 31.0    # Reference temperature
A = 0.003384    # TCR of the sensors for the above reference temperature
BLUR_RADIUS = 1

# Define sensor coordinates (in mm)
x1 = np.linspace (16.885, 57.907, 4)      # Row 1
y1 = 78.947 * np.ones (4)
x2 = np.linspace (10.048, 133.115, 10)    # Row 2
y2 = 67.105 * np.ones (10)
x3 = np.linspace (16.885, 139.952, 10)    # Row 3
y3 = 55.263 * np.ones (10)
x4 = x2                                   # Row 4
y4 = 43.421 * np.ones (10)
x5 = x3                                   # Row 5
y5 = 31.579 * np.ones (10)
x6 = x2                                   # Row 6
y6 = 19.737 * np.ones (10)
x7 = x3                                   # Row 7
y7 = 7.895 * np.ones (10)

xSens = np.round (np.concatenate ((x1, x2, x3, x4, x5, x6, x7)), 3)
ySens = np.concatenate ((y1, y2, y3, y4, y5, y6, y7))
x = xSens.reshape ((-1, 1))
y = ySens.reshape ((-1, 1))

# Interpolation grid
xGrid, yGrid =\
    np.meshgrid (np.linspace (0, 150, int (POINTS_PER_MM * 150),\
                              endpoint = False) + 1 / (2 * POINTS_PER_MM),\
                 np.linspace (0, 100, int (POINTS_PER_MM * 100),\
                              endpoint = False) + 1 / (2 * POINTS_PER_MM))

# Set reference resistances based on 2nd character of csv filename
if os.path.basename (SENSOR_CSV_FILENAME)[1] == "1":
    refR = np.loadtxt ("csv/b1-ref.csv", delimiter = ",")
elif os.path.basename (SENSOR_CSV_FILENAME)[1] == "2":
    refR = np.loadtxt ("csv/b2-ref.csv", delimiter = ",")

# Calculate temperatures
res = np.loadtxt (SENSOR_CSV_FILENAME, delimiter = ",")
sensorTemps = (res - refR) / (A * refR) + REF_T
temps = sensorTemps.reshape ((-1, 1))

# Fetch camera precalculated fitted curve
with open (FIT_CSV_FILENAME) as csvFile:
    reader = csv.reader (csvFile)
    for row in reader:
        if row and row[0] == os.path.basename (THERMAL_IMG_FILENAME):
            poly = Polynomial (np.asarray (row[1:], dtype = np.float64))
            #print (poly.convert())
            break

# Test points for comparison (in mm)
#np.random.seed (0)
#xTest = np.random.rand (2000) * 150.0
#yTest = np.random.rand (2000) * 100.0
if TEST_ONLY_SENS:
    xTest = xSens
    yTest = ySens
else:
    xTest = xGrid.flatten ()
    yTest = yGrid.flatten ()

# Mask test points using the provided image
maskFilename = os.path.splitext (THERMAL_IMG_FILENAME)[0]+ "-mask.png"
#maskFilename = "images/mask-white.png"
mask = Image.open (maskFilename).convert ("L")
mask = mask.resize ((int (POINTS_PER_MM * 150), int (POINTS_PER_MM * 100)),\
                    resample = Image.LANCZOS)
#plt.imshow (mask)
#plt.show ()
rejectIdx = np.array ([i for (x, y, i) in zip (xTest, yTest, range (xTest.size))\
                       if mask.getpixel ((x * POINTS_PER_MM, (100 - y)\
                                          * POINTS_PER_MM)) < 128])
xTest = np.array ([x for i, x in enumerate (xTest) if not i in rejectIdx])
yTest = np.array ([y for i, y in enumerate (yTest) if not i in rejectIdx])

# Calculate thermal image temperatures at test points
img = Image.open (THERMAL_IMG_FILENAME).convert ("L")
img = img.resize ((int (POINTS_PER_MM * 150), int (POINTS_PER_MM * 100)),\
                  resample = Image.LANCZOS)
img = img.filter (ImageFilter.GaussianBlur (radius = BLUR_RADIUS))
#plt.imshow (img)
#plt.show ()
camTemps = np.array ([round (poly (img.getpixel ((x * POINTS_PER_MM, (100 - y)\
                                                  * POINTS_PER_MM))), 1)\
                      for (x, y) in zip (xTest, yTest)])

# Interpolation
for kernel in ["linear", "thin_plate_spline", "cubic", "quintic",\
               "multiquadric", "inverse_multiquadric", "inverse_quadratic",\
               "gaussian"]:
    xy = np.concatenate ((x, y), axis = 1)    # Sorted as S1, S2, ...S64
    if kernel in ["multiquadric", "inverse_multiquadric", "inverse_quadratic",\
                  "gaussian"]:
        rmses = np.array ([])
        epsilons = np.array ([])
        for epsilon in np.arange (0.001, 1.001, 0.001):
            rbf = RBFInterpolator (xy, temps, kernel = kernel, epsilon = epsilon)
            surf = rbf (np.concatenate ((xGrid.reshape ((-1, 1)), yGrid.reshape ((-1, 1))),\
                                        axis = 1))
            surf = surf.reshape (xGrid.shape)
            # Temps from heatmap
            # No need for y-inversion because of inverted coordinates in yGrid
            surfTemps = np.array ([surf[int (y * POINTS_PER_MM)][int (x * POINTS_PER_MM)]\
                                   for (x, y) in zip (xTest, yTest)])
            rmses = np.append (rmses, np.sqrt (np.mean ((surfTemps - camTemps) ** 2)))
            epsilons = np.append (epsilons, epsilon)
        minRmseIdx = np.argmin (rmses)
        print (kernel, round (epsilons[minRmseIdx], 3), "RMSE:", round (rmses[minRmseIdx], 3))
    else:
        rbf = RBFInterpolator (xy, temps, kernel = kernel)
        surf = rbf (np.concatenate ((xGrid.reshape ((-1, 1)), yGrid.reshape ((-1, 1))),\
                                    axis = 1))
        surf = surf.reshape (xGrid.shape)
        # Temps from heatmap
        # No need for y-inversion because of inverted coordinates in yGrid
        surfTemps = np.array ([surf[int (y * POINTS_PER_MM)][int (x * POINTS_PER_MM)]\
                               for (x, y) in zip (xTest, yTest)])
        rmse = np.sqrt (np.mean ((surfTemps - camTemps) ** 2))
        print (kernel, "RMSE:", round (rmse, 3))
