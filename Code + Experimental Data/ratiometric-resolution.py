#!/bin/python

import matplotlib.pyplot as plt
import numpy as np

# Parameters
COPPER_TEMP_COEFFICIENT = 0.393 / 100
ADC_REF_RESISTANCE = 130
ADC_BITS_REF = 12.0
ADC_BITS_MIN = 10
ADC_BITS_MAX = 24
ADC_BITS_STEP = 1
ADC_PGA_GAIN = 128
ADC_ROUND = 5    # Set to 1 or None to simulate real ADC quantization
SENSOR_RESISTANCE_REF = 0.61
SENSOR_RESISTANCE_MIN = 0.1
SENSOR_RESISTANCE_MAX = 1.0
SENSOR_RESISTANCE_STEP = 0.05
TEMP_REF = 20
TEMP_MIN = 0
TEMP_MAX = 120
TEMP_STEP = 1

# Plot font sizes
plt.rcParams["font.sans-serif"] = ["Noto Sans"]
plt.rcParams["font.size"] = 18
plt.rcParams["axes.titlesize"] = 22
plt.rcParams["axes.labelsize"] = 20
plt.rcParams["axes.labelweight"] = "medium"
plt.rcParams["figure.titlesize"] = 24

# Remember, TCR ("A") changes with reference temperature. Also, the same
# difference in resistance always corresponds to the same difference in
# temperature (for the same sensor). No need to test multiple temperatures.

# Bits sweep in reference temperature
plotList = []
for bits in range (ADC_BITS_MIN, ADC_BITS_MAX + ADC_BITS_STEP,
                   ADC_BITS_STEP):
    adcOut = round (2 ** bits * ADC_PGA_GAIN * SENSOR_RESISTANCE_REF\
                    / ADC_REF_RESISTANCE, ADC_ROUND)
    sensorResistance = ADC_REF_RESISTANCE * adcOut / (2 ** bits * ADC_PGA_GAIN)
    newResistance = ADC_REF_RESISTANCE * (adcOut + 1)\
        / (2 ** bits * ADC_PGA_GAIN)    # R = Rref [1 + α(T – Tref)]
    tempDiff = (newResistance - sensorResistance)\
        / (COPPER_TEMP_COEFFICIENT * SENSOR_RESISTANCE_REF)
    plotList.append (tempDiff)

# Plot 1
plt.figure ()
plt.plot (range (ADC_BITS_MIN, ADC_BITS_MAX + ADC_BITS_STEP, ADC_BITS_STEP),\
          plotList, marker = "o", color = "g")
plt.yscale ("log")
plt.axhline (y = 0.1, color = "red", linestyle = "--")
#plt.suptitle ("Temperature Sensor Resolution")
title = "Sensor reference resistance: " + str (SENSOR_RESISTANCE_REF) + " Ω\n"\
    + "Sensor temperature (min/reference/max): " + str (TEMP_MIN) + "/"\
    + str (TEMP_REF) + "/" + str (TEMP_MAX) + " °C\n"\
    + "ADC reference resistance: " + str (ADC_REF_RESISTANCE) + " Ω\n"\
    + "PGA gain: " + str (ADC_PGA_GAIN)
#plt.title (title)
plt.xlabel ("ADC NFR (bit)")
plt.ylabel ("Resolution (°C)")
plt.grid ()
#plt.show ()

# Sensor (reference) resistance sweep
plotList = []
for sensorRes in np.arange (SENSOR_RESISTANCE_MIN, SENSOR_RESISTANCE_MAX\
                            + SENSOR_RESISTANCE_STEP, SENSOR_RESISTANCE_STEP):
    adcOut = round (2 ** ADC_BITS_REF * ADC_PGA_GAIN * sensorRes\
                    / ADC_REF_RESISTANCE, ADC_ROUND)
    newResistance = ADC_REF_RESISTANCE * (adcOut + 1)\
        / (2 ** ADC_BITS_REF * ADC_PGA_GAIN)    # R = Rref [1 + α(T – Tref)]
    tempDiff = (newResistance - sensorRes)\
        / (COPPER_TEMP_COEFFICIENT * sensorRes)
    plotList.append (tempDiff)

# Plot 2
plt.figure ()
plt.plot (np.arange (SENSOR_RESISTANCE_MIN, SENSOR_RESISTANCE_MAX
                     + SENSOR_RESISTANCE_STEP, SENSOR_RESISTANCE_STEP),\
          plotList, marker = "s", color = "b")
plt.axhline (y = 0.1, color = "red", linestyle = "--")
#plt.suptitle ("Temperature Sensor Resolution")
title = "Sensor temperature (min/reference/max): " + str (TEMP_MIN) + "/"\
    + str (TEMP_REF) + "/" + str (TEMP_MAX) + " °C\n"\
    + "ADC noise-free resolution: " + str (ADC_BITS_REF) + " bits\n"\
    + "ADC reference resistance: " + str (ADC_REF_RESISTANCE) + " Ω\n"\
    + "PGA gain: " + str (ADC_PGA_GAIN)
#plt.title (title)
plt.xlabel ("Sensor Reference Resistance (Ω)")
plt.ylabel ("Resolution (°C)")
plt.grid ()
plt.show ()
