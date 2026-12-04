"""Step 24: U3304 (ADXL375) pin 11 left open (D-4Dec.3).

ADXL375 data sheet, table 5: pin 11 "RESERVED. This pin must be connected to ground or left open." Tied to GND it needs
a trace from under the package, and layout brief 3a puts a keep-out under every LGA with GND reaching the pads by trace;
pin 11 is boxed in by HG_INT1, HG_MISO and MAG_SCL, so it had only the pour. Left open, U3304 takes its keep-out.
Seán, 4 Dec, on "U3304.11 to no-connect?": "Yes."

Edits the symbol in both places it lives, by text, keeping each file's own layout: libraries/Ogma2_Readable_Core.kicad_sym
and the copy cached in 03hg-sensor.kicad_sch. Pin 11 leaves the stacked GND pin for its own no-connect pin, named
RESERVED, under pin 10 on the right edge; the GND pin's name drops the 11. No wire changes: pin 11 shared the GND pin's
end point. Then full-expected-pins.json (U3304.11 free) and the library manifest's hash.

    python3 tools/capture/steps/s24_u3304_pin11.py
"""
import hashlib
import json
import re
from pathlib import Path

HW = Path(__file__).resolve().parents[3]
LIB, SHEET = HW / 'libraries/Ogma2_Readable_Core.kicad_sym', HW / '03hg-sensor.kicad_sch'
AT_OLD, AT_NEW = '(at 0 -30.48 90)', '(at 27.94 -22.86 180)'


def pin_block(text, start, end, number):
    """(start, end) of the one pin block numbered `number` between start and end."""
    hits = [m for m in re.finditer(r'\n(\s+)\(pin \w+ \w+\n.*?\n\1\)', text[start:end], re.S)
            if f'(number "{number}"' in m.group(0)]
    assert len(hits) == 1, (number, len(hits))
    return start + hits[0].start(), start + hits[0].end()


def lib_pin(text, number):
    """Library file layout (two spaces, closing parens run together): the pin block is the lines from its '(pin' to
    the next '(pin' or the end of the unit."""
    i = text.find('(symbol "Readable_U3304_1_1"')
    j = text.find('\n  (symbol "', i)
    unit = text[i:j]
    starts = [m.start() for m in re.finditer(r'\n      \(pin ', unit)] + [len(unit.rstrip(')'))]
    for a, b in zip(starts, starts[1:]):
        if f'(number "{number}"' in unit[a:b]:
            return i + a, i + b
    raise AssertionError(number)


def edit_lib(text):
    a, b = lib_pin(text, '11')
    blk = text[a:b]
    assert blk.count(AT_OLD) == 1 and 'pin passive line' in blk, blk
    new = blk.replace('pin passive line', 'pin no_connect line').replace(AT_OLD, AT_NEW)
    new = new.replace('(name "~"', '(name "RESERVED"')
    new = re.sub(r'\)\n\s+\(hide yes\)\)', ')', new)                   # name and number shown, as pin 10's
    assert 'hide' not in new, new
    text = text[:a] + new + text[b:]
    assert text.count('(name "GND [2,4,5,11]"') == 1
    return text.replace('(name "GND [2,4,5,11]"', '(name "GND [2,4,5]"')


def edit_sheet(text):
    i = text.find('(symbol "Ogma2_Readable_Core:Readable_U3304"')
    j = text.find('\n\t\t(symbol "', i + 10)
    a, b = pin_block(text, i, j, '11')
    blk = text[a:b]
    assert blk.count(AT_OLD) == 1 and 'pin passive line' in blk, blk
    new = blk.replace('pin passive line', 'pin no_connect line').replace(AT_OLD, AT_NEW).replace('(name ""', '(name "RESERVED"')
    text = text[:a] + new + text[b:]
    assert text[i:j + 200].count('(name "GND_[2,4,5,11]"') == 1
    return text[:i] + text[i:j].replace('(name "GND_[2,4,5,11]"', '(name "GND_[2,4,5]"') + text[j:]


if __name__ == '__main__':
    LIB.write_text(edit_lib(LIB.read_text()))
    SHEET.write_text(edit_sheet(SHEET.read_text()))
    exp = json.loads((HW / 'full-expected-pins.json').read_text())
    assert exp['U3304']['11'] == 'GND'
    exp['U3304']['11'] = None
    (HW / 'full-expected-pins.json').write_text(json.dumps(exp, indent=1) + '\n')
    man = HW / 'libraries/board-library-manifest.json'
    m = man.read_text()
    key = '"libraries/Ogma2_Readable_Core.kicad_sym": "'
    k = m.index(key) + len(key)
    m = m[:k] + hashlib.sha256(LIB.read_bytes()).hexdigest() + m[k + 64:]
    man.write_text(m)
    print('step 24: U3304 pin 11 -> no-connect RESERVED at', AT_NEW, '| expected pins and manifest hash updated')
