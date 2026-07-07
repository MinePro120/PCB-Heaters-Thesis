#!/bin/python

import numpy as np
from numpy.polynomial import Polynomial
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter
import csv, os

# Parameters
THERMAL_IMG_FILENAME = "images/b1-high-1-bw-crop.png"
SENSOR_CSV_FILENAME = "csv/b1-high.csv"
CALIB_CSV_FILENAME = "csv/camera-calib.csv"
POLY_DEGREE = 3
BLUR_RADIUS = 10

# Fetch calibration data from datapoints
with open (CALIB_CSV_FILENAME) as csvFile:
    reader = csv.reader (csvFile)
    for row in reader:
        if row and row[0] == os.path.basename (THERMAL_IMG_FILENAME):
            xCalib = np.asarray (next (reader), dtype = np.float64)
            yCalib = np.asarray (next (reader), dtype = np.float64)
            tempsCalib = np.asarray (next (reader), dtype = np.float64)
            break

# Get gray values
img = Image.open (THERMAL_IMG_FILENAME).convert ("L")
img = img.filter (ImageFilter.GaussianBlur (radius = BLUR_RADIUS))
img.show ()
grayVals = np.array([img.getpixel ((x, y)) for (x, y) in zip (xCalib, yCalib)])

# Polynomial fit
poly = Polynomial.fit (grayVals, tempsCalib, deg = POLY_DEGREE)
print (poly.convert())
polyTemps = np.array ([poly (img.getpixel ((x, y)))\
                       for (x, y) in zip (xCalib, yCalib)])
print ("\nFit MAE:", round (np.mean (abs (tempsCalib - polyTemps)), 1))
print ("Fit RMSE:", round (np.sqrt (np.mean ((tempsCalib - polyTemps) ** 2)), 1))

# Plot fitted curve
plt.plot (grayVals, tempsCalib, "o")
space = np.linspace (0, 255, 255)
plt.plot (space, poly (space))
plt.title (os.path.basename (THERMAL_IMG_FILENAME))
plt.show ()
