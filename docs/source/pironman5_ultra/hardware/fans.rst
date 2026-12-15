.. include:: /index.rst
   :start-after: start_hello_message
   :end-before: end_hello_message



.. _fan_ultra:

Fans
============

Pironman 5 Ultra has **three PWM fans**, all driven by the Raspberry Pi system:

* **CPU turbo fan**: works together with the aluminum heatsink (3010 blower fan) to cool the Raspberry Pi 5 core. No RGB.
* **Front RGB fan x2**: responsible for the whole-case airflow. Each fan has a built-in WS2812 RGB LED.

.. note::

   None of the fans has a tachometer (speed) signal, so the system cannot read the fan speed. This is normal and does not indicate a fault. The Temperature card on the Dashboard may show ``0 RPM`` for the CPU fan.

**Airflow**

The two front RGB fans draw cool air in through the front panel, and the warm air is exhausted through the top and rear vents. The CPU turbo fan pushes the heat away from the aluminum heatsink into the main airflow.

.. image:: ../img/p5_ultra_air.jpg
    :width: 600

Front RGB Fan
-------------------

The two front fans are **4010 axial fans** with a built-in WS2812 RGB LED and a 5-pin connector.

.. image:: img/hd_rgb_fan_dimension.png
    :width: 640
    :align: center

.. list-table:: Front RGB Fan Specifications
   :widths: 38 62

   * - External dimension
     - 40 x 40 x 10 mm
   * - Rated voltage
     - DC 5 V (operating range 3.5 - 5 V)
   * - Rated current
     - 0.115 A (max 0.19 A)
   * - Rated power
     - 0.5 W (max 0.7 W)
   * - Rated speed
     - 4000 ± 10% RPM
   * - Maximum air flow
     - 3.68 CFM (min 3.42)
   * - Maximum static pressure
     - 1.54 mm-H2O (min 1.37)
   * - Noise level
     - 22 dBA (max 25)
   * - Bearing
     - Long-life sleeve (hydraulic)
   * - Lead wire
     - UL1571 AWG 30, 90 ± 5 mm, 1.5-5P connector
   * - PWM input frequency
     - 15 - 30 kHz
   * - Operating temperature
     - -10°C to +60°C
   * - Storage temperature
     - -20°C to +70°C
   * - Life expectancy
     - 30,000 hours at 25°C

At 5 V the fan turns at 4000 RPM at 100% PWM duty, and stops at 0% duty. The speed follows the PWM duty cycle at roughly 25% → 800 RPM, 50% → 2000 RPM and 75% → 3000 RPM.

The two front RGB fans plug into the **RGB FANS** and **BOTTOM** connectors on the RGB module. The module only passes the power and the PWM signal through, so their speed is controlled by the Raspberry Pi system in the same way as the CPU fan. Check that the fan plugs are firmly seated.

The RGB lighting of the front fans is controlled together with the top RGB light strip. See :ref:`rgb_module_ultra` for details.

CPU Turbo Fan
------------------

Pironman 5 Ultra cools the Raspberry Pi 5 with an **aluminum heatsink** combined with a **3010 blower (turbo) fan**. The fan plugs into the **CPU FAN** connector on the RGB module, which carries the Raspberry Pi 5 fan signal, and it follows the standard Raspberry Pi 5 temperature curve:

* **Below 50°C**: fan off (0% speed).
* **At 50°C**: low speed (30% speed).
* **At 60°C**: medium speed (50% speed).
* **At 67.5°C**: high speed (70% speed).
* **At 75°C and above**: full speed (100% speed).

The temperature-to-speed control uses a 5°C hysteresis to prevent frequent speed changes.

.. image:: img/hd_cpu_fan.png
    :width: 400
    :align: center

.. warning::

   * Do not touch the blades while the fan is running, and do not let the power wires wrap around the fan.
   * Do not block or hold the fan still for a long time. The heat generated can burn the fan out.
   * When assembling the cooler, pay attention to the noise caused by resonance or vibration.

To check the fan's current state:

.. code-block:: shell

  cat /sys/class/thermal/cooling_device0/cur_state
