#!/bin/python

import numpy as np
from numpy.polynomial import Polynomial
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter
from scipy.interpolate import RBFInterpolator
import scipy.stats as stats
import csv, os

# Parameters
SENSOR_CSV_FILENAME = "csv/b2-high.csv"
THERMAL_IMG_FILENAME = "images/b2-high-1-bw-crop.png"
FIT_CSV_FILENAME = "csv/camera-fits.csv"
TEST_ONLY_SENS = False    # Test only sensors (instead of all points)
PLOT_MAX_ERRORS = 0    # Plot these N max errors
POINTS_PER_MM = 2.0    # Points per dimension
#KERNEL = "linear"
KERNEL = "thin_plate_spline"    # Produces low minimum temperatures
#KERNEL = "cubic"    # Produces even lower minimum temperatures
#KERNEL = "gaussian"    # Requires the epsilon value below
EPSILON = 0.05    # High values increase minimum temperatures (same as linear)
COLORMAP = "turbo"
REF_T = 31.0    # Reference temperature
A = 0.003384    # TCR of the sensors for the above reference temperature
HEATER_GEOMETRY_ALPHA = 0.75    # (0.0 - 1.0) 
HEATER_KERNEL = "multiquadric"    # Different rbf kernel for the heaters
HEATER_LOOKAHEAD_MM = 3.0
HEATER_POINTS_PER_MM = 0.5    # Points per dimension for heaters interpolation
MIN_BAR_T = None
MAX_BAR_T = None
BOARD_IMAGE_FILENAME = "images/board.png"
BOARD_OVERLAY_ALPHA = 0.75
BLUR_RADIUS = 1
PERCENTILE = 95

# Plot font sizes
plt.rcParams["font.sans-serif"] = ["Noto Sans"]
plt.rcParams["font.size"] = 18
plt.rcParams["axes.titlesize"] = 22
plt.rcParams["axes.labelsize"] = 20
plt.rcParams["axes.labelweight"] = "medium"
plt.rcParams["figure.titlesize"] = 24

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

# Define heater/power resistor coordinates
xyHeaters = np.array ([[[21.107, 18.090], [38.304, 69.934]],       # Heater 1
                       [[65.249, 27.435], [94.157, 63.790]],       # Heater 2
                       [[99.999, 10.559], [121.012, 22.757]],      # Heater 3
                       [[122.941, 24.170], [135.139, 45.183]]])    # Heater 4

# Set reference resistances based on 2nd character of csv filename
if os.path.basename (SENSOR_CSV_FILENAME)[1] == "1":
    refR = np.loadtxt ("csv/b1-ref.csv", delimiter = ",")
elif os.path.basename (SENSOR_CSV_FILENAME)[1] == "2":
    refR = np.loadtxt ("csv/b2-ref.csv", delimiter = ",")

# Calculate sensor temperatures
res = np.loadtxt (SENSOR_CSV_FILENAME, delimiter = ",")
sensorTemps = (res - refR) / (A * refR) + REF_T
temps = sensorTemps.reshape ((-1, 1))

# Interpolation grid
xGrid, yGrid =\
    np.meshgrid (np.linspace (0, 150, int (POINTS_PER_MM * 150),\
                              endpoint = False) + 1 / (2 * POINTS_PER_MM),\
                 np.linspace (0, 100, int (POINTS_PER_MM * 100),\
                              endpoint = False) + 1 / (2 * POINTS_PER_MM))

# Geometry-unaware interpolation to be used for alpha blending later
xy = np.concatenate ((x, y), axis = 1)    # Sorted as S1, S2, ...S64
rbf = RBFInterpolator (xy, temps, kernel = KERNEL, epsilon = EPSILON)
surf = rbf (np.concatenate ((xGrid.reshape ((-1, 1)), yGrid.reshape ((-1, 1))),\
                            axis = 1))
surf = surf.reshape (xGrid.shape)

# Local heater interpolations
for heater in xyHeaters:
    heaterXSens = np.array ([])
    heaterYSens = np.array ([])
    heaterTemps = np.array ([])
    # Find sensors inside heater
    for (xTest, yTest, temp) in zip (x, y, temps):
        if xTest > (heater[0][0] - HEATER_LOOKAHEAD_MM)\
           and xTest < (heater[1][0] + HEATER_LOOKAHEAD_MM)\
           and yTest > (heater[0][1] - HEATER_LOOKAHEAD_MM)\
           and yTest < (heater[1][1] + HEATER_LOOKAHEAD_MM):
            heaterXSens = np.append (heaterXSens, xTest)
            heaterYSens = np.append (heaterYSens, yTest)
            heaterTemps = np.append (heaterTemps, temp)
    heaterXSens = heaterXSens.reshape ((-1, 1))
    heaterYSens = heaterYSens.reshape ((-1, 1))
    heaterTemps = heaterTemps.reshape ((-1, 1))
    heaterXYSens = np.concatenate ((heaterXSens, heaterYSens), axis = 1)
    rbf = RBFInterpolator (heaterXYSens, heaterTemps, kernel = HEATER_KERNEL,\
                           epsilon = EPSILON)
    heaterXGrid, heaterYGrid =\
        np.meshgrid (np.linspace (heater[0][0], heater[1][0],\
                                  int (HEATER_POINTS_PER_MM\
                                       * (heater[1][0] - heater[0][0]) + 1)),\
                     np.linspace (heater[0][1], heater[1][1],\
                                  int (HEATER_POINTS_PER_MM\
                                       * (heater[1][1] - heater[0][1]) + 1)))
    tempSurf = rbf (np.concatenate ((heaterXGrid.reshape ((-1, 1)),\
                                     heaterYGrid.reshape ((-1, 1))), axis = 1))
    tempSurf = tempSurf.reshape (heaterXGrid.shape)
    # Concatenate heater point coordinates and temps with those of the sensors
    x = np.concatenate ((x, heaterXGrid.reshape ((-1, 1))))
    y = np.concatenate ((y, heaterYGrid.reshape ((-1, 1))))
    temps = np.concatenate ((temps, tempSurf.reshape ((-1, 1))))

# Final Interpolation
xy = np.concatenate ((x, y), axis = 1)    # Coordinates of sensors and heaters
rbf = RBFInterpolator (xy, temps, kernel = KERNEL, epsilon = EPSILON)
surfNew = rbf (np.concatenate ((xGrid.reshape ((-1, 1)),\
                                yGrid.reshape ((-1, 1))), axis = 1))
surfNew = surfNew.reshape (xGrid.shape)
# Simple alpha blending
surf = HEATER_GEOMETRY_ALPHA * surfNew + (1 - HEATER_GEOMETRY_ALPHA) * surf

# Fetch camera precalculated fitted curve
with open (FIT_CSV_FILENAME) as csvFile:
    reader = csv.reader (csvFile)
    for row in reader:
        if row and row[0] == os.path.basename (THERMAL_IMG_FILENAME):
            poly = Polynomial (np.asarray (row[1:], dtype = np.float64))
            #print (poly.convert())
            break

# Test points for comparison (in mm)
if TEST_ONLY_SENS:
    xTest = xSens
    yTest = ySens
else:
    xTest = xGrid.flatten ()
    yTest = yGrid.flatten ()

# Test random points
#np.random.seed (0)
#xTest = np.random.rand (2000) * 150.0
#yTest = np.random.rand (2000) * 100.0

# Test sensor variants
# Variant 1
#xTest = np.array ([16.885, 30.559, 71.581, 85.256, 126.278, 139.952])
#yTest = y7[:6]
# Variant 2
#xTest = np.array ([44.233, 55.750])
#yTest = np.array ([y7[0], 10.250])
# Variant 3
#xTest = np.array ([98.930, 112.604])
#yTest = y7[:2]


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

# Temps from heatmap
# No need for y-inversion because of inverted coordinates in yGrid
surfTemps = np.array ([surf[int (y * POINTS_PER_MM)][int (x * POINTS_PER_MM)]\
                       for (x, y) in zip (xTest, yTest)])
#surfTemps = np.array ([t for i, t in enumerate (sensorTemps)\
#                       if not i in rejectIdx])

# Compare surf temperatures with thermal image
absErrors = np.abs (surfTemps - camTemps)
print ("Sensors vs Camera ME:",\
       round (np.mean (surfTemps - camTemps), 3), "*C")
mae = np.mean (absErrors)
print ("Sensors vs Camera MAE:",\
       round (mae, 3), "*C")
print ("Sensors vs Camera Max AE:",\
       round (np.max (absErrors), 3), "*C")
print ("Sensors vs Camera RMSE:",\
       round (np.sqrt (np.mean ((surfTemps - camTemps) ** 2)), 3), "*C")
ptiles = np.round (np.percentile (absErrors, [1, 95]), 3)
print (f"{100-PERCENTILE}, {PERCENTILE}% Error Percentiles: {ptiles[0]},",\
       ptiles[1], "*C")
print ()


# Plot heatmap
fig, ax = plt.subplots ()
heatmap = ax.imshow (surf, origin = "lower", cmap = COLORMAP, vmin = MIN_BAR_T,
                     vmax = MAX_BAR_T, extent = [0, 150, 0, 100])
#plt.title ("PCB Temperature", weight = "bold")
plt.xlabel ("Width (mm)")
plt.ylabel ("Height (mm)")
colorbar = plt.colorbar (heatmap, fraction = 0.03075)
colorbar.ax.zorder = -1
colorbar.set_label (label = "Temperature (°C)")

# Plot board overlay
board = Image.open (BOARD_IMAGE_FILENAME)
plt.imshow (board, alpha = BOARD_OVERLAY_ALPHA, extent = heatmap.get_extent ())

# Plot test points
if xTest.size < 1e4:
    plt.plot (xTest, yTest, ".", color = "white")

# Plot max error test points
if PLOT_MAX_ERRORS > 0:
    if PLOT_MAX_ERRORS > xTest.size:
        PLOT_MAX_ERRORS = xTest.size
    maxErrorIdxs = np.argpartition (abs (surfTemps - camTemps),\
                                    -PLOT_MAX_ERRORS)[-PLOT_MAX_ERRORS:]
    plt.plot (xTest[maxErrorIdxs], yTest[maxErrorIdxs], ".", color = "black")

# Plot annotations (left click plot to add annotation)
markers, = ax.plot([], [], "ro", markersize = 3, markeredgecolor = "black",\
                   zorder = 3)
annotations = []
markerCoords = []
def onclick (event):
    if event.inaxes == ax:
        x, y = event.xdata, event.ydata
        if event.button == 1:    # Left click to add
            xSurf = int (y * POINTS_PER_MM)
            ySurf = int (x * POINTS_PER_MM)
            xMarker = ySurf / POINTS_PER_MM + 1 / (2 * POINTS_PER_MM)
            yMarker = xSurf / POINTS_PER_MM + 1 / (2 * POINTS_PER_MM)
            annotation = ax.annotate\
            (\
                f"({xMarker:.2f}, {yMarker:.2f})\n{surf[xSurf][ySurf]:.1f} °C",\
                xy = (xMarker, yMarker),
                xycoords = "data",\
                xytext = (0.3, 0.4),\
                textcoords = "offset fontsize",\
                bbox = dict\
                (\
                    boxstyle = "round, pad = 0.3",\
                    fc = "white",\
                    alpha = 0.65\
                ),\
                fontsize = 10,\
                zorder = 2\
            )
            xData, yData = markers.get_data ()
            xData = list (xData) + [xMarker]
            yData = list (yData) + [yMarker]
            markers.set_data (xData, yData)
            annotations.append (annotation)
            markerCoords.append ((xMarker, yMarker))
        elif event.button == 3 and markerCoords:    # Right click to remove
            distances = [(np.hypot (x - mx, y - my), i)\
                         for i, (mx, my) in enumerate (markerCoords)]
            dist, closestIdx = min (distances)
            if dist < 5:
                annotations[closestIdx].remove ()
                del annotations[closestIdx]
                del markerCoords[closestIdx]
                xData, yData = zip (*markerCoords) if markerCoords else ([], [])
                markers.set_data (xData, yData)
        fig.canvas.draw_idle ()

fig.canvas.mpl_connect ("button_press_event", onclick)
plt.show ()
