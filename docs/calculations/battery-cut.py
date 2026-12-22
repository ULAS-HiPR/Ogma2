"""How long can the battery drop out at J101 before Burrito resets, and how long until it is back?

Lumped model of Burrito's supply chain, explicit steps, nominal data-sheet values. Sources and limits:
docs/reviews/2026-12-22-battery-path.md. Run: python3 docs/calculations/battery-cut.py
Capacitances marked "derated" are estimates, not measurements. The bench settles them.
"""
from dataclasses import dataclass, replace

DT = 1e-6


@dataclass
class Supply:
    vbat: float = 7.4          # V at J101
    i_flight: float = 0.20     # A on FLIGHT_3V3 (assumed; ceiling 0.40)
    i_comms: float = 0.15      # A on COMMS_3V3 (assumed; ceiling 0.30)
    c_in: float = 7.2e-6       # ENERGY_TAP: C1005 10 uF derated, + 0.2 uF
    c_vbat: float = 16e-6      # VBAT_PROTECTED: C1304 22 uF derated, + 0.2 uF
    c_4v: float = 116e-6       # C1305, C1306 and C1805 derated (U1501 is on)
    c_core: float = 1038e-6    # C1403 1000 uF, C1705 derated
    c_flight: float = 48e-6
    c_comms: float = 135e-6
    uvlo_rise: float = 6.63    # 1.2 V x 122.1 / 22.1, SLVSE94G p. 6
    uvlo_fall: float = 6.20    # 1.122 V, same divider
    pgth_fall: float = 5.53    # 1.123 V x 49.2 / 10, p. 8
    t_fast: float = 150e-6     # UVLO turn-on, output still above PGTH, p. 8
    t_slow: float = 1831e-6    # 742 + 49.5 x 22 us, p. 8
    c_dvdt: float = 22e-9      # C1001; ramp 20.8e3 x V x C, p. 18
    buck_on: float = 3.95      # SLVSFS5A p. 7
    buck_off: float = 3.0
    buck_delay: float = 0.7e-3
    buck_ss: float = 5e-3      # to 90 %; 3.5-7 ms
    core_on: float = 3.6       # U1401 EN 1.2 V x 3, SNOSDC0A p. 6
    core_off: float = 3.27     # 1.09 V x 3
    core_delay: float = 3.2e-3 # interpolated from p. 8 for 10 nF at 4 V
    core_slew: float = 200.0   # V/s: 2000 / 10 000 pF, p. 19
    ldo_ss: float = 12.9e-3    # 100 nF x 0.8 V / 6.2 uA, SBVS282 p. 5
    v_reset: float = 3.07      # TPS3808G33, SBVS050N p. 3
    v_release: float = 3.12
    t_release: float = 20e-3   # CT open, 12-28 ms, p. 7


def simulate(s, cut, after):
    """Open J101 at t = 0 for `cut` seconds. Times: resets from the cut, returns from the contact closing."""
    a, b, c, d, f, k = s.vbat, s.vbat - 0.02, 4.0, 3.98, 3.352, 3.352
    fuse, tf, ramp = "on", 0.0, 0.0
    buck, tb, vb = "run", 0.0, 4.0
    core, tc, rc = "on", 0.0, 0.0
    ssf = ssk = 1.0
    held = {"flight": None, "comms": None}
    out = dict(uvlo=None, flight_reset=None, comms_reset=None, fuse_back=None, flight_back=None, comms_back=None)
    in_reset = {"flight": False, "comms": False}
    r_fuse = 0.035 + DT / s.c_in + DT / s.c_vbat  # the added terms keep the explicit steps stable
    for n in range(int((cut + after) / DT)):
        t = n * DT
        i_bat = max(0.0, (s.vbat - a) / (0.06 + DT / s.c_in)) if t >= cut else 0.0
        ok = a > (s.uvlo_fall if fuse in ("on", "ramp") else s.uvlo_rise)
        if not ok:
            if fuse in ("on", "ramp") and out["uvlo"] is None:
                out["uvlo"] = t
            fuse = "off"
        elif fuse == "off":
            fuse, tf = ("fast" if b > s.pgth_fall else "slow"), t
        elif fuse == "fast" and t - tf > s.t_fast:
            fuse = "on"
        elif fuse == "slow" and t - tf > s.t_slow:
            fuse, ramp = "ramp", 0.0
        i_fuse = 0.0
        if fuse == "ramp":
            ramp += DT / (20.8e3 * s.c_dvdt)
            if ramp >= a:
                fuse = "on"
            i_fuse = min(6.0, max(0.0, (min(ramp, a) - b) / r_fuse))
        elif fuse == "on":
            i_fuse = min(6.0, max(0.0, (a - b) / r_fuse))
        if t >= cut and fuse == "on" and out["fuse_back"] is None and b > 0.95 * s.vbat:
            out["fuse_back"] = t - cut
        if b < s.buck_off:
            buck = "off"
        elif buck == "off" and b > s.buck_on:
            buck, tb = "wait", t
        elif buck == "wait" and t - tb > s.buck_delay:
            buck, tb = "start", t
        elif buck == "start":
            vb = 3.6 * (t - tb) / s.buck_ss
            if vb >= 4.0:
                buck = "run"
        i_buck = i_vb = 0.0
        if buck in ("run", "start"):
            goal = min(4.0 if buck == "run" else vb, 0.97 * b)
            i_buck = min(3.4, max(0.0, (goal - c) / 0.05))
            i_vb = min(i_buck, i_buck * max(c, 0.5) / (0.9 * max(b, 1.0)))
        if c < s.core_off:
            core = "off"
        elif core == "off" and c > s.core_on:
            core, tc = "wait", t
        elif core == "wait" and t - tc > s.core_delay:
            core, rc = "ramp", 0.0
        elif core == "ramp":
            rc += s.core_slew * DT
            if rc >= c:
                core = "on"
        goal = c if core == "on" else min(rc, c) if core == "ramp" else 0.0
        i_core = min(5.0, max(0.0, (goal - d - 0.005) / 0.04))
        ssf = 0.0 if d < 1.0 else min(1.0, ssf + DT / s.ldo_ss)
        ssk = 0.0 if c < 1.0 else min(1.0, ssk + DT / s.ldo_ss)
        i_lf = min(1.7, max(0.0, min((3.352 * ssf - f) / (0.01 + DT / s.c_flight), (d - f) / 0.2)))
        i_lk = min(0.45, max(0.0, min((3.352 * ssk - k) / (0.01 + DT / s.c_comms), (c - k) / 0.2)))
        load_f = (0.06 if in_reset["flight"] else s.i_flight) * min(1.0, f)
        load_k = (0.05 if in_reset["comms"] else s.i_comms) * min(1.0, k)
        a = max(0.0, a + DT * (i_bat - i_fuse - 0.0018) / s.c_in)
        b = max(0.0, b + DT * (i_fuse - i_vb - 0.0003) / s.c_vbat)
        c = max(0.0, c + DT * (i_buck - i_core - i_lk) / s.c_4v)
        d = max(0.0, d + DT * (i_core - i_lf - 0.0003) / s.c_core)
        f = max(0.0, f + DT * (i_lf - load_f) / s.c_flight)
        k = max(0.0, k + DT * (i_lk - load_k) / s.c_comms)
        for name, v in (("flight", f), ("comms", k)):
            if v < s.v_reset:
                if out[name + "_reset"] is None:
                    out[name + "_reset"] = t
                in_reset[name], held[name] = True, None
            elif in_reset[name]:
                if v <= s.v_release:
                    held[name] = None
                elif held[name] is None:
                    held[name] = t
                elif t - held[name] > s.t_release:
                    in_reset[name] = False
                    out[name + "_back"] = t - cut
    return out


def longest_cut(s):
    """Longest cut that resets neither MCU."""
    lo, hi = 0.0, 5e-3
    for _ in range(9):
        mid = (lo + hi) / 2
        r = simulate(s, mid, 14e-3)
        if r["flight_reset"] is None and r["comms_reset"] is None:
            lo = mid
        else:
            hi = mid
    return lo


ms = lambda x: "never" if x is None else f"{1e3 * x:.2f}"

if __name__ == "__main__":
    base = Supply()
    print("Longest cut at J101 without a reset, ms")
    for v in (6.8, 7.4, 8.4):
        row = [longest_cut(replace(base, vbat=v, i_flight=i, i_comms=j)) for i, j in ((0.1, 0.05), (0.2, 0.15), (0.4, 0.3))]
        print(f"  {v} V: " + " / ".join(ms(x) for x in row) + "   (flight + comms 100+50 / 200+150 / 400+300 mA)")
    print("Cut at J601 instead, with Churro's 2 x 22 uF still on the lead (30 uF derated):", ms(longest_cut(replace(base, c_in=37e-6))))
    for extra in (100e-6, 220e-6):
        print(f"With {extra * 1e6:.0f} uF more on VBAT_PROTECTED:", ms(longest_cut(replace(base, c_vbat=16e-6 + extra))))
    fast = replace(base, buck_ss=3.5e-3, core_slew=310.0, core_delay=1.6e-3, t_release=12e-3)
    slow = replace(base, buck_ss=7e-3, core_slew=98.0, core_delay=6.5e-3, t_release=28e-3, v_release=3.194)
    print("Cuts at 7.4 V, 200 + 150 mA, ms: resets from the cut, returns from the contact closing")
    for cut in (1e-3, 10e-3, 100e-3, 250e-3):
        for name, s in (("typical", base), ("fast", fast), ("slow", slow)):
            if name != "typical" and cut != 100e-3:
                continue
            r = simulate(s, cut, 95e-3)
            print(f"  {1e3 * cut:.0f} ms, {name}: UVLO {ms(r['uvlo'])}, comms reset {ms(r['comms_reset'])}, flight reset {ms(r['flight_reset'])};"
                  f" U101 back {ms(r['fuse_back'])}, comms NRST up {ms(r['comms_back'])}, flight NRST up {ms(r['flight_back'])}")
