#!/bin/python

import matplotlib.pyplot as plt
import numpy as np
from cycler import cycler

# Parameters
COPPER_TEMP_COEFFICIENT = 0.393 / 100
ADC_BITS = 12.3
ADC_REF_RESISTANCE = 130
ADC_REF_TEMP_COEFFICIENTS = [5e-6, 10e-6]
ADC_PGA_GAIN = 128
ADC_ROUND = 5
SENSOR_RESISTANCE_REF = 0.5
R_REF_TEMP_REF = 25
R_REF_TEMP_MIN = 0
R_REF_TEMP_MAX = 100
R_REF_TEMP_STEP = 1
SENSOR_TEMP_REF = 20
SENSOR_TEMP_MIN = 0
SENSOR_TEMP_MAX = 120
SENSOR_TEMP_STEP = 1

# Plot colors
defaultCycler = cycler (color = ["g", "b"])
plt.rcParams["axes.prop_cycle"] = defaultCycler

# Plot font sizes
plt.rcParams["font.sans-serif"] = ["Noto Sans"]
plt.rcParams["font.size"] = 18
plt.rcParams["axes.titlesize"] = 22
plt.rcParams["axes.labelsize"] = 20
plt.rcParams["axes.labelweight"] = "medium"
plt.rcParams["legend.fontsize"] = 16
plt.rcParams["figure.titlesize"] = 24

# Reference resistor temperature sweep
for tcr in ADC_REF_TEMP_COEFFICIENTS:
    plotList = []
    for temp in np.arange (R_REF_TEMP_MIN, R_REF_TEMP_MAX + R_REF_TEMP_STEP,
                           R_REF_TEMP_STEP):
        tempList = []
        # Sensor temperature sweep
        for sensorTemp in np.arange  (SENSOR_TEMP_MIN, SENSOR_TEMP_MAX\
                                      + SENSOR_TEMP_STEP, SENSOR_TEMP_STEP):
            sensorResistance = SENSOR_RESISTANCE_REF\
                * (1 + COPPER_TEMP_COEFFICIENT * (sensorTemp - SENSOR_TEMP_REF))
            # Accurate measurement
            adcOut = round (2 ** ADC_BITS * ADC_PGA_GAIN * sensorResistance\
                            / ADC_REF_RESISTANCE, ADC_ROUND)
            resistance = ADC_REF_RESISTANCE * adcOut\
                / (2 ** ADC_BITS * ADC_PGA_GAIN)
            tempOut = (resistance / SENSOR_RESISTANCE_REF - 1)\
                / COPPER_TEMP_COEFFICIENT + SENSOR_TEMP_REF
            # Measurement with Rref drift
            refResistance = ADC_REF_RESISTANCE * (1 + tcr\
                                                  * (temp - R_REF_TEMP_REF))
            adcOut = round (2 ** ADC_BITS * ADC_PGA_GAIN * sensorResistance\
                            / refResistance, ADC_ROUND)
            resistance = ADC_REF_RESISTANCE * adcOut / (2 ** ADC_BITS\
                                                        * ADC_PGA_GAIN)
            tempOutNew = (resistance / SENSOR_RESISTANCE_REF - 1)\
                / COPPER_TEMP_COEFFICIENT + SENSOR_TEMP_REF
            tempList.append (abs (tempOut - tempOutNew))
        plotList.append (max (tempList))
    label = str (round (tcr * 1e6)) + " ppm/°C" 
    plt.plot (np.arange (R_REF_TEMP_MIN, R_REF_TEMP_MAX + R_REF_TEMP_STEP,\
                         R_REF_TEMP_STEP), plotList, label = label)

plt.axhline (y = 0.1, color = "red", linestyle = "--") 
#plt.suptitle ("Temperature Error due to Reference Resistance Drift")
title = "Sensor temperature (min/reference/max): "\
        + str (SENSOR_TEMP_MIN) + "/" + str (SENSOR_TEMP_REF) + "/"\
        + str (SENSOR_TEMP_MAX) + " °C\n"\
        #+ "Sensor resistance: " + str (SENSOR_RESISTANCE_REF) + " Ω\n"\
        #+ "ADC resolution: " + str (ADC_BITS) + " bits"
#plt.title (title)
plt.xlabel ("Reference Resistor Temperature (°C)")
plt.ylabel ("Absolute Error (°C)")
plt.legend (loc = "best", ncols = 1)
plt.grid ()
plt.show ()
