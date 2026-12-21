# ST's pin data for Burrito's two MCUs

- `STM32H563VITx.xml` (flight, LQFP100) and `STM32H563RITx.xml` (comms, LQFP64): each pin's position, type and
  the signals it can carry.
- `IP/GPIO-STM32H56x_gpio_v1_0_Modes.xml`: the alternate-function number of each signal on each pin.

From [STM32_open_pin_data](https://github.com/STMicroelectronics/STM32_open_pin_data), commit 45c0459 ("Subset of
official release STM32CubeMX 6.19.0"), fetched 22 November 2026. BSD 3-Clause licence, kept in `LICENSE`. Unchanged.

Added 9 December 2026 from the same repository's `master` branch, unchanged, for the stock alternates
(`hardware/burrito/alternates.md`, `tools/jlc/pin_check.py`): `STM32H563VGTx.xml` and `STM32H563RGTx.xml` (1 MB
flash; against the VITx and RITx files only the part name and flash size differ) and `STM32H573VITx.xml`.

Added 21 December 2026 from the same repository, unchanged: `STM32H562RGTx.xml`, the comms MCU on the Rev A boards
(D-21Dec.1). Against `STM32H563RITx.xml` the 64 pins keep their names and types; the only signals missing are Ethernet
and FDCAN2, and the flash is 1 MB. Same die (DIE484), same 640 KB of RAM.

`tools/layout/pinswap.py` checks every pin move against them, and capture step 19 takes each moved net's ADC channel
and AF number from them (stage B2, D-22Nov.25).
