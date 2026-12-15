.. include:: /index.rst
   :start-after: start_hello_message
   :end-before: end_hello_message



OLED Screen
===================

.. image:: img/hd_oled_front.png
    :width: 300

.. image:: img/hd_oled_back.png
    :width: 300

* **Size**: 0.96''
* **Material**: PM OLED
* **Color**: White light
* **Driver**: SSD1306
* **Voltage**: 3.3V
* **Resolution**: 128*64
* **Display Area**: 21.74x10.86mm
* **Panel Size**: 26.70x19.26x1.42mm
* **Pixel Pitch**: 0.17x0.17mm
* **Pixel Size**: 0.154x0.154mm
* **Viewing Angle**: Full view
* **Operating Temperature**: -20~70°C
* **Communication Method**: IIC/SPI/Parallel
* **Connection Method**: 0.5mm pitch plug-in type FPC

Display Content Settings
--------------------------

After the OLED is installed and the Raspberry Pi restarts, the screen lights up automatically. It has several pages that show different information, including ``mix``, ``performance``, ``ips``, ``disk``, ``battery``, ``input`` and ``rpi_power``.

Press the power button once to wake the screen and switch to the next page, and double-click to return to the previous page.

You can change which pages are shown and in what order with:

.. code-block:: shell

  sudo pironman5 -op

For example, to show only the ``battery``, ``mix`` and ``rpi_power`` pages in that order:

.. code-block:: shell

  sudo pironman5 -op battery,mix,rpi_power

Because a static image displayed for a long time can leave a permanent mark on the panel (burn-in), the screen turns off automatically after a while. To set how long the screen stays on:

.. code-block:: shell

  sudo pironman5 -os 20