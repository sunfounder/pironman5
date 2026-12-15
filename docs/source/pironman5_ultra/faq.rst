.. include:: /index.rst
   :start-after: start_hello_message
   :end-before: end_hello_message

FAQ
============


.. |link_safe_shutdown| replace:: :ref:`safe_shutdown_ultra`
.. |link_set_up_pironman5| replace:: :ref:`set_up_pironman5_ultra`
.. |link_compatible_systems| replace:: :ref:`compatible_systems_ultra`
.. |link_view_control_dashboard| replace:: :ref:`view_control_dashboard_ultra`
.. |link_view_control_commands| replace:: :ref:`view_control_commands_ultra`
.. |link_update_bootloader| replace:: :ref:`update_bootloader_ultra`
.. |link_install_the_os| replace:: :ref:`install_the_os_ultra`
.. |link_configure_boot_ssd| replace:: :ref:`configure_boot_ssd_ultra`
.. |link_copy_sd_to_nvme| replace:: :ref:`copy_sd_to_nvme_ultra`

Quick Troubleshooting
-------------------------------

* Power button not working → :ref:`faq_power_button_not_work_ultra`
* OLED screen not working → :ref:`faq_oled_ultra`
* RGB lighting not working → :ref:`faq_rgb_ultra`
* Fans not working (CPU fan or front fans) → :ref:`faq_fan_ultra`
* Dashboard shows no data → :ref:`faq_dashboard_ultra`
* Battery not detected or not charging → :ref:`faq_battery_ultra`
* Device does not power off after shutdown → :ref:`faq_power_off_ultra`
* NVMe SSD not detected → :ref:`faq_nvme_ultra`
* NVMe SSD detected but causes system restart → :ref:`faq_nvme_link_down_ultra`


1. Hardware
-------------------------------


.. _compatible_systems_ultra:

Compatible Systems
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Systems that passed testing on the Raspberry Pi 5:

.. list-table::
   :header-rows: 1
   :widths: 60 30

   * - Operating System
     - Compatibility
   * - Raspberry Pi OS (bookworm 64-bit desktop / lite)
     - Fully compatible
   * - Ubuntu
     - Fully compatible
   * - Kali Linux
     - Fully compatible

.. note::

   Pironman 5 Ultra and the PiPower 5 module only support **64-bit operating systems**. 32-bit systems are not supported.

Power Button
^^^^^^^^^^^^^^^^^^^^^^^^^^^^


.. start_faq_power_button

The power button extends the original Raspberry Pi 5 power button and behaves similarly.

* Briefly press: Power on / wake OLED / switch OLED pages.
* Hold for 2 seconds: Safe shutdown (requires |link_safe_shutdown|).
* Hold for 5 seconds: Force shutdown.

.. image:: img/power_button.png
    :width: 400
    :align: center

.. end_faq_power_button


.. _faq_power_button_not_work_ultra:

Power Button Not Working?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_power_button_not_work
   :end-before: end_faq_power_button_not_work


.. _faq_battery_ultra:

Battery Not Detected or Not Charging?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

#. Check that the battery connector is fully inserted into the PiPower 5 module and that the polarity is correct. Never force the connector in reversed.

#. Check the battery status with:

   .. code-block:: shell

      pipower5 -a

   Look at the **Battery** block. If ``percentage`` stays at ``0 %`` or ``voltage`` is ``0 mV``, the battery is not detected.

#. Make sure the PiPower 5 service is running:

   .. code-block:: shell

      sudo systemctl status pironman5.service

#. If the battery is detected but not charging, check the **Charge SEL** DIP switch setting and the power supply. The charge power is limited by the power supply capability. See :ref:`pipower5_ultra`.

#. If the battery is unable to supply the Raspberry Pi for a long time under high load, set the shutdown percentage to ``100%`` so the Raspberry Pi shuts down immediately when external power is lost.

#. If the issue still persists, please send us the following log file:

   .. code-block:: shell

      cat /var/log/pironman5/pironman5.log


.. _faq_power_off_ultra:

Device Does Not Power Off After Raspberry Pi Shutdown?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

PiPower 5 cuts the power only after the Raspberry Pi reports that it has shut down. If the device stays powered on after shutdown:

#. Make sure the ``SDSIG`` jumper on the PiPower 5 module is connected to ``PI3V3``.

#. Configure the Raspberry Pi shutdown behaviour as described in :ref:`safe_shutdown_ultra`.

#. Note that the **Default On** jumper keeps the device powered whenever external power is present. Cutting the output after shutdown still requires the two steps above.


2. Cooling and Fans
-------------------------------

.. _faq_fan_ultra:

Fans Not Working?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Pironman 5 Ultra has three PWM fans: one CPU turbo fan and two front RGB fans. All three are controlled by the Raspberry Pi system and follow the standard Raspberry Pi 5 temperature curve:

* **Below 50°C**: off (0%)
* **50°C and above**: low speed (30%)
* **60°C and above**: medium speed (50%)
* **67.5°C and above**: high speed (70%)
* **75°C and above**: full speed (100%)

#. Check whether the temperature has reached the activation threshold: the fans do not start below 50°C. Check the current CPU temperature with:

   .. code-block:: shell

      vcgencmd measure_temp

   To confirm that the fans work, set them to **Always On** in the Dashboard, or check the current PWM state with:

   .. code-block:: shell

      cat /sys/class/thermal/cooling_device0/cur_state

#. Make sure the service is running normally: ``sudo systemctl status pironman5.service``, and check the log ``cat /var/log/pironman5/pironman5.log`` for errors.

#. If the RGB lighting works but the fans do not spin, the RGB data path is fine and the problem is in the fan power or PWM signal. The front fans plug into the **RGB FANS** and **BOTTOM** connectors of the RGB module and the CPU fan into its **CPU FAN** connector, so check that every plug is firmly seated and that the fan power wires (red +5V / black GND) are intact.

#. Note that the fans have only a control signal and no speed signal, so the system cannot read the fan speed. This is normal and does not indicate a fault.

If you need to test the CPU fan by hand, you can drive the fan PWM pin directly:

.. code-block:: shell

   pinctrl FAN_PWM op dl   # fan on (low active)
   pinctrl FAN_PWM op dh   # fan off (high active)
   pinctrl FAN_PWM a0      # back to automatic mode

The CPU fan thresholds can also be changed in ``/boot/firmware/config.txt``:

.. code-block:: text

   dtparam=cooling_fan=on
   dtparam=fan_temp0=40000
   dtparam=fan_temp0_hyst=10000
   dtparam=fan_temp0_speed=125


3. OLED and RGB
-------------------------------


.. _faq_oled_ultra:


OLED Screen Not Working?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^


.. start_faq_oled

If the OLED screen is not displaying or displaying incorrectly, follow these troubleshooting steps:

#. Ensure the FPC cable of the OLED screen is securely connected. 

#. Confirm that the Raspberry Pi is running a supported operating system.

   See |link_compatible_systems|.

#. When the OLED screen is powered on for the first time, it may only display pixel blocks. You need to follow the instructions in |link_set_up_pironman5| to complete the configuration before it can display proper information.

#. Use the following command to check if the OLED I2C address ``0x3C`` is detected:

   .. code-block:: shell

      sudo i2cdetect -y 1

   * If the I2C address ``0x3C`` is detected, restart the Pironman 5 service:

     .. code-block:: shell

        sudo systemctl restart pironman5.service

   * If the address is not detected, enable I2C:

     .. code-block:: shell

        sudo nano /boot/firmware/config.txt

     Add:

     .. code-block:: shell

        dtparam=i2c_arm=on

     Save the file and reboot the Raspberry Pi.

#. If the issue still persists, please send us the following log file:

   .. code-block:: shell

      cat /var/log/pironman5/pironman5.log

.. end_faq_oled

.. _faq_rgb_ultra:

RGB Lighting Not Working?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

#. Remember that the RGB module runs its own default breathing effect. If the light strip and the front fans light up as soon as the device is powered on, the hardware is fine and only the software configuration is missing.

#. Check that the RGB light strip connector and both fan connectors are firmly seated on the RGB module, and that the module's FPC cable to the Raspberry Pi is fully inserted.

#. Confirm that the service is running and check the log:

   .. code-block:: shell

      sudo systemctl status pironman5.service
      cat /var/log/pironman5/pironman5.log

#. Confirm that the RGB function is enabled:

   .. code-block:: shell

      sudo pironman5 -re true

#. Confirm that the Raspberry Pi is running a supported operating system.

   See |link_compatible_systems|.

#. If the issue still persists, please send us the following log file:

   .. code-block:: shell

      cat /var/log/pironman5/pironman5.log


.. _faq_customize_oled_ultra:

How to Customize the OLED Display?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_customize_oled
   :end-before: end_faq_customize_oled


4. Dashboard and Software
-------------------------------


.. _faq_dashboard_ultra:

The Dashboard Shows No Data
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_dashboard
   :end-before: end_faq_dashboard

How to Disable the Web Dashboard
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_disable_dashboard
   :end-before: end_faq_disable_dashboard


How to Uninstall and Reinstall the Pironman 5 Software
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_reinstall_pironman5
   :end-before: end_faq_reinstall_pironman5


How to Control Components Using the ``pironman5`` Command
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_pironman5_command
   :end-before: end_faq_pironman5_command


5. Boot and Storage
-------------------------------

If I set up OMV, can I still use Pironman 5 Ultra's functions?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Yes. OpenMediaVault is set up on the Raspberry Pi system. Please follow the steps of :ref:`set_up_pironman5_ultra` to continue the configuration.


PI5 Fails to Boot (Red LED)?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_pi5_boot_fail
   :end-before: end_faq_pi5_boot_fail

.. _faq_nvme_ultra:

NVMe SSD Not Detected?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

#. Confirm that your NVMe SSD is compatible. Refer to the :ref:`compatible NVMe SSD list <compitable_nvme_ssd_ultra>` for verified, stable, and compatible drives.

#. Ensure the PCIe ribbon cable connecting the dual NVMe PIP module to the Raspberry Pi 5 is securely attached.

#. Confirm that your SSD is properly secured to the M.2 slot.

#. Check the status of the NVMe PIP module LEDs. After powering on the device, observe the indicators:

   * **PWR LED**: should be lit.
   * **STA LED**: should blink to indicate normal operation.

   .. image:: img/nvme_pip_leds.png

   * If the **PWR LED** is on but the **STA LED** is not blinking, the NVMe SSD is not recognized by the Raspberry Pi.


#. If the SSD is installed in the second slot, remember that the second M.2 slot and the Raspberry Pi standard PCIe interface are **either/or**. If a PCIe HAT is connected, the MUX switches to the PCIe interface and the second M.2 slot is not available. See :ref:`nvme_pip_ultra`.

#. Confirm that your NVMe SSD has a properly installed operating system. Refer to :ref:`install_the_os_ultra`.

#. If the issue still persists, please send us the following log file:

   .. code-block:: shell

      cat /var/log/pironman5/pironman5.log


.. _faq_nvme_link_down_ultra:

NVMe SSD Detected but Causes System Restart on Read/Write?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_nvme_link_down
   :end-before: end_faq_nvme_link_down


How to Change the Raspberry Pi Boot Order Using Commands
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_boot_order_command
   :end-before: end_faq_boot_order_command


How to Modify the Boot Order with Raspberry Pi Imager
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_boot_order_imager
   :end-before: end_faq_boot_order_imager

How to Copy the System from the SD Card to an NVMe SSD
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_copy_sd_to_nvme
   :end-before: end_faq_copy_sd_to_nvme

6. Advanced Usage
-------------------------------

Can I use the Raspberry Pi AI HAT+ with Pironman 5 Ultra?
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Yes. Unlike other models in the series, Pironman 5 Ultra provides a Raspberry Pi standard PCIe interface. Connect the AI HAT+ / AI HAT+ 2 to the PCIe interface and the **DET** pin switches the MUX automatically. See :ref:`nvme_pip_ultra` and :ref:`ai_hat_ultra`.

How to Remove the Protective Film
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. include:: ../pironman5/faq.rst
   :start-after: start_faq_remove_film
   :end-before: end_faq_remove_film
