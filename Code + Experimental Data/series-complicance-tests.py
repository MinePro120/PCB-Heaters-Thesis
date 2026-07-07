#!/bin/python

from colorama import Fore as fore, Style as style

# Parameters
COPPER_TEMP_COEFFICIENT = 0.393 / 100
ADC_AVDD = 3.3
ADC_AVSS = 0
ADC_EXCITATION_CURRENT = 4 / 1000
ADC_REF_RESISTANCE = 0.52 / ADC_EXCITATION_CURRENT
ADC_REF_V = ADC_REF_RESISTANCE * ADC_EXCITATION_CURRENT
ADC_PGA_GAIN = 128
SENSOR_RESISTANCE_REF = 0.61
SENSOR_COUNT = 64
SENSOR_INTER_TRACE_R = 0.1
TEMP_REF = 25
TEMP_MAX = 120
GND_RESISTANCE = 2 / 1000
GND_CURRENT = 2

testsTotal = 3
testsPassed = 0
# IDAC compliance test
idacLoadMax = SENSOR_COUNT * (SENSOR_INTER_TRACE_R + SENSOR_RESISTANCE_REF)\
    * (1 + COPPER_TEMP_COEFFICIENT * (TEMP_MAX - TEMP_REF))\
    + ADC_REF_RESISTANCE    # GND resistance omitted
idacVoltageMax = ADC_EXCITATION_CURRENT * idacLoadMax\
    + GND_RESISTANCE * GND_CURRENT
passed = False
if idacVoltageMax < ADC_AVDD - 0.6:
    passed = True
    testsPassed += 1
print ("[1] IDAC compliance test: ", fore.GREEN + "PASSED" if passed\
       else fore.RED + "FAILED", " (", round (idacVoltageMax, 2), " V)",
       style.RESET_ALL, sep = "")

# Differential input voltage test
sensorVoltageMax = ADC_EXCITATION_CURRENT * SENSOR_RESISTANCE_REF\
    * (1 + COPPER_TEMP_COEFFICIENT * (TEMP_MAX - TEMP_REF))
passed = False
if sensorVoltageMax < ADC_REF_V / ADC_PGA_GAIN:
    passed = True
    testsPassed += 1
print ("[2] Differential input voltage test: ", fore.GREEN + "PASSED" if passed\
       else fore.RED + "FAILED", " (", round (sensorVoltageMax * 1000, 2),\
       " mV)", style.RESET_ALL, sep = "")

# Common-mode input voltage test
commonVoltageMax = idacVoltageMax
commonVoltageMin = ADC_EXCITATION_CURRENT * ADC_REF_RESISTANCE\
    + GND_RESISTANCE * GND_CURRENT
passed = False
if commonVoltageMax < ADC_AVDD - 0.15 - 15.5 * sensorVoltageMax\
   and commonVoltageMin > ADC_AVSS + 0.15 + 15.5 * sensorVoltageMax:
    passed = True
    testsPassed += 1
print ("[3] Common-mode input voltage test: ", fore.GREEN + "PASSED" if passed\
       else fore.RED + "FAILED", " (", round (commonVoltageMin, 2), ", ",\
       round (commonVoltageMax, 2), " V)", style.RESET_ALL, sep = "")

# Final report
if not testsTotal - testsPassed:
    print (fore.GREEN)
    print ("[", testsPassed, "/", testsTotal, "] ", "All tests passed!",
           sep = "")
else:
    print (fore.RED)
    print ("[", testsPassed, "/", testsTotal, "] ", "tests passed", sep = "")
