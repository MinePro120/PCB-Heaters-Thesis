  ### Embedded Planar Copper RTD Array for Accurate PCB Thermal Mapping
  ____
  Code used to reconstruct PCB thermal maps, using data from an array of PCB-based, planar RTDs. Also includes helper scripts.
  The contents of this repository are explained below:
  * #### Code
    * **`camera-fit.py`**: calculates the polynomial fits used to extract the temperatures from the thermal camera images, based on pixel values.
    * **`characterization.py`**: performs linear regressions for each sensor, calculating the fit RMSEs and the TCRs of the sensors.
    * **`filter-designer.py`**: calculates the common-mode/differential corner frequencies of the PGA and reference filters (first-order RC) using the Zero-Value Time constant (ZVT) method.
    * **`heatmap-geometry.py`**: the main script that performs the geometry-aware thermal map reconstruction.
    * **`noise.py`**: calculates the mean noise/temperature resolution, based on the characterization data.
    * **`ratiometric-error.py`**: calculates the absolute temperature error due to the drift of the reference resistance.
    * **`ratiometric-resolution.py`**: calculates the temperature resolution of the system for varying ADC noise-free resolution and sensor reference resistance.
    * **`rbf-kernels-comparison.py`**: compares the available RBF kernels based on the RMSE.
    * **`self-heating.py`**: plots the temperature of sensor 55 over time to evaluate the self-heating error.
    * **`series-compliance-tests.py`**: tests whether the PGA/ADC/IDAC operate within their limits.
    * **`transient-response.py`**: plots the transient responses of all sensor variants and calculates the max slopes.
  * #### Data
    * **`csv/`**: CSV files with the data necessary for the above scripts. "b1" denotes PCB (version) 1 and "b2" denotes PCB 2.
      * **`b1/2-high/medium/low.csv`**: sensor resistances for the 3 case studies (1: high, 2: medium, 3: low)
      * **`b1/2-ref.csv`**: sensor reference resistances (at 31 ℃)
      * **`b1/2-self-heat.csv`**: sensor resistances at room temperature (20.9 ℃), used by `self-heating.py` to evaluate the self-heating error
      * **`b1/2-trans-var-2/3.csv`**: sensor resistances from the transient response experiments, for all sensor variants
      * **`b1/2-trans-var-2/3-tc.csv`**: thermocouple temperature measurements from the above transient experiments
      * **`camera-calib.csv`**: pixel coordinates-temperature pairs, obtained using the *Xtherm Infrared* app and the captured thermal images
      * **`camera-fits.csv`**: polynomial fit coefficients for every thermal image, calculated by the `camera-fit.py` script
      * **`char-data.csv`**: sensor resistances at (approximately) 30, 40, 50, 60, 70 and 80 ℃ used to characterize the sensors by the `characterization.py` script
    * **`images/`**: thermal images and masks for every case study