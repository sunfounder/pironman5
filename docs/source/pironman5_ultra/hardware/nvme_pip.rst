.. include:: /index.rst
   :start-after: start_hello_message
   :end-before: end_hello_message



.. _nvme_pip_ultra:

Dual NVMe PIP
==================================

The dual NVMe PIP provides NVMe storage expansion and PCIe external capability, and supports up to **2 PCIe devices**:

.. image:: img/hd_dual_nvme_pip.png
   :width: 600
   :align: center



* **M.2 slot 1 (fixed)**: M.2 M-key interface, supports 1 NVMe SSD (PCIe Gen 2 x1).
* **M.2 slot 2 / standard PCIe (either/or)**: the Raspberry Pi 5 standard PCIe interface **or** an M.2 M-key interface.

    * **M.2**: supports 1 NVMe SSD (PCIe Gen 2 x1).
    * **Raspberry Pi standard PCIe**: comes with an external ribbon cable, and can connect other PCIe HATs such as the AI HAT+ and AI HAT+ 2.

The two options on slot 2 are selected by an onboard switch chip (MUX), which is switched automatically by the Raspberry Pi **PCIe DET** pin.

* The board connects to the Raspberry Pi 5 PCIe interface through a PCIe ribbon cable.
* **STA**: a Status LED indicator.
* **PWR**: a Power LED indicator.

PCIe Channel Structure
--------------------------

.. code-block:: text

   Pi 5 PCIe (Gen2 x1)
     └─ ASM1182e 2-Port PCIe Gen2 Switch
          ├─ Port 1 → M.2 slot 1 (NVMe SSD 1)
          └─ Port 2 → Switch chip (MUX)
               ├─ Output A → M.2 slot 2 (NVMe SSD 2)
               └─ Output B → Raspberry Pi standard PCIe interface

M.2 slot 1 is always available. **M.2 slot 2** and the **Raspberry Pi standard PCIe connector** share the second port through the MUX, so you can use one or the other, never both at the same time.

.. note::

   Both M.2 slots run at PCIe Gen 2 x1, the same link width as the Raspberry Pi 5 PCIe port.

Interface Switching and Combinations
---------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 34 12 54

   * - Situation
     - Mode
     - What happens
   * - A Raspberry Pi standard PCIe HAT is installed (AI HAT+ / AI HAT+ 2)
     - Auto
     - The Raspberry Pi **PCIe DET** pin goes high and forces the MUX to the standard PCIe connector.
   * - No PCIe HAT is installed
     - Auto
     - DET is low, so the MUX stays on M.2 slot 2. This is the default.
   * - A PCIe device that is not Raspberry Pi standard (no DET signal)
     - Manual
     - Disconnect the onboard DET detection pad jumper, then use the 3P pad jumper to select PCIe or M.2 by hand.

The supported combinations are therefore:

.. list-table::
   :header-rows: 1
   :widths: 22 24 54

   * - M.2 slot 1
     - Second port (MUX)
     - Typical use
   * - M.2 SSD
     - M.2 SSD
     - Two NVMe SSDs. This is the default, with the MUX on M.2.
   * - M.2 SSD
     - Raspberry Pi standard PCIe HAT
     - One NVMe SSD plus an AI HAT+ or AI HAT+ 2, switched automatically by DET.

.. note::

   When a PCIe HAT is used, make sure the ribbon cable is connected correctly, and configure the Raspberry Pi PCIe parameters according to the requirements of the HAT.

About the Model
---------------------------

M.2 SSDs come in various types, mainly differentiated by their keying (the notch design on the connector) and the interface they use:

* **M.2 SATA SSDs**: these use the SATA interface, similar to 2.5-inch SATA SSDs but in the smaller M.2 form factor. They are limited by the SATA III maximum speed of around 600 MB/s. These SSDs are compatible with M.2 slots keyed for B and M keys.
* **M.2 NVMe SSDs**: these use the NVMe protocol over PCIe lanes and are significantly faster than M.2 SATA SSDs. They are suitable for applications requiring high read/write speeds. These drives typically require M-keyed slots.

.. image:: img/ssd_key.png

In general, M.2 SATA SSDs are B+M-keyed (they can fit in sockets for B-keyed and M-keyed modules), while M.2 NVMe SSDs for PCIe are M-keyed.

.. image:: img/ssd_model2.png

About the Length
-----------------------

Pironman 5 Ultra supports four (PCIe Gen 2.0 / PCIe Gen 3.0) NVMe M.2 SSD sizes: 2230, 2242, 2260, and 2280. The "22" is the width in millimeters, and the two following numbers are the length.

.. image:: img/m2_ssd_size.png
  :width: 600
