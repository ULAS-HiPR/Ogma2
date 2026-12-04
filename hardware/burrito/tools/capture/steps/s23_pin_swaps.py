"""Step 23: three U201 pins moved so their escapes route (D-4Dec.2).

Seán, 4 Dec, on the drafted moves: "I approve the 3 but I wish to keep TP A9". Standing rule D-23Nov.16: "Do not feel
like you can't change pin functions. If you check and it can work, do it."

After routing (4 Dec), each of these pins had no way out. Three sit on U201's top row between fire pins, and OUTPUT1_LOW
runs just outside that row on L3 and L6 with its 0.5 mm, so no via fits past them; the inside of U201 carries the fire
logic. Each moves to a free pin whose escape routed on a copy of the board, 0 clearance problems, no other net lost:

- ADC_VEHICLE_VBAT PC5 (pad 34, ADC1_INP8) -> PC2 (pad 17, ADC1_INP12): the same converter. FT_a (DS14258 table 14).
  Not a ROM bootloader pin (AN2606 rev 70, table 137).
- CAN2_PEER_LED PE8 (pad 39) -> PC1 (pad 16). FT_ah. The bootloader reads PC1 as SPI2 MOSI, an input while it runs,
  so the LED stays off then; PC1's trace and tamper functions don't matter to an LED (the checker's rule is for fire,
  low-side, arm and latch nets).
- COMMS_RESET_REQUEST PB2 (pad 37) -> PD7 (pad 88). FT_sh: "_s I/O supplied only by VDDIO2" (DS14258 table 13), so
  firmware validates VDDIO2 (PWR IO2SV) before driving it (inferred from STM32U5/L5; RM0481 to confirm). Not a bootloader
  pin; no trace, tamper, RTC_OUT or LSCO output; its neighbours are PD6 (free) and PB3 (TE_SDA).

The three pins they leave get no-connect flags. Edits the flight MCU's sheet in place and the flight pin map, with
step 19's machinery (a no-connect pin takes a wire and label like its neighbours'; a pin left empty takes a flag).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import s19_pin_swaps as S19

D = 'D-4Dec.2'
MOVES = [('ADC_VEHICLE_VBAT', '34', '17'), ('CAN2_PEER_LED', '39', '16'), ('COMMS_RESET_REQUEST', '37', '88')]
LEFT = {
    'ADC_VEHICLE_VBAT': "PC5 sits between fire pins on the top row, with no room for an escape past OUTPUT1_LOW",
    'CAN2_PEER_LED': "PE8 sits between fire pins on the top row, with no room for an escape past OUTPUT1_LOW",
    'COMMS_RESET_REQUEST': "PB2 sits between fire pins on the top row, with no room for an escape past OUTPUT1_LOW",
}
PIN_FACT = {
    ('U201', 'PC1'): 'the ROM bootloader reads it as SPI2 MOSI (AN2606): an input while the bootloader runs',
    ('U201', 'PD7'): 'FT_sh, supplied by VDDIO2 (DS14258 table 13): firmware sets PWR IO2SV before driving it',
}


def build():
    S19.MOVES = {'U201': MOVES}
    S19.D = D
    S19.LEFT = LEFT
    S19.PIN_FACT = {**S19.PIN_FACT, **PIN_FACT}
    new = S19.relabel('U201')
    S19.remap('U201', new, {}, {})
    return new


if __name__ == '__main__':
    new = build()
    print('step 23:', len(MOVES), 'nets moved on U201:', ', '.join(f'{n} {a}->{b}' for n, a, b in MOVES),
          '| pads left empty:', sorted(p for p, n in new.items() if n is None))
