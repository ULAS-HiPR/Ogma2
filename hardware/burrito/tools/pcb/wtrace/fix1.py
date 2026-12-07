from wf import Bd, K
import sys, json
B = Bd(sys.argv[1]); C = []   # checks: (tag, net, layer, w, pts)
def A(tag, net, layer, w, pts): B.add(net, layer, w, pts); C.append((tag, net, layer, w, pts))
def V(tag, net, q): B.via(net, q); C.append((tag, net, None, 0.6, [q]))
# W1 CAN pairs: the + leg's 90° into pin 1 becomes a 45° chamfer
for net, dy in (('CAN2+', 0.0), ('CAN+', 7.4)):
    B.drop(net, 'F.Cu', (8.9, 76.405 + dy), (7.25, 76.405 + dy)); B.drop(net, 'F.Cu', (7.25, 76.405 + dy), (7.25, 75.5 + dy))
    A('W1', net, 'F.Cu', 0.2, [(8.9, 76.405 + dy), (7.55, 76.405 + dy), (7.25, 76.105 + dy), (7.25, 75.5 + dy)])
# W2 low-side FET drains: two straight bars along each pad row, no X
X = {1: 24.0, 2: 12.5, 3: 51.0}      # paddle left edge
for ch, x in X.items():
    n = f'OUTPUT{ch}_LOW'; c = x + 0.5
    for a in ((x - 0.475, 4.75), (x + 1.475, 4.75), (x - 0.475, 5.4), (x + 1.475, 5.4)): B.drop(n, 'F.Cu', a, (c, 5.075))
B.drop('OUTPUT1_LOW', 'F.Cu', (25.6, 4.6), (26.9106, 4.6)); B.drop('OUTPUT1_LOW', 'F.Cu', (26.9106, 4.6), (28.7106, 2.8))
B.drop('OUTPUT1_LOW', 'F.Cu', (26.7, 4.1), (26.7, 2.6)); B.drop('OUTPUT1_LOW', 'F.Cu', (26.7, 2.6), (26.2, 2.1))
A('W2', 'OUTPUT1_LOW', 'F.Cu', 1.0, [(28.7106, 2.8), (26.7606, 4.75), (26.45, 4.75)])
A('W2', 'OUTPUT1_LOW', 'F.Cu', 0.3, [(23.525, 4.75), (25.475, 4.75), (26.45, 4.75)])
A('W2', 'OUTPUT1_LOW', 'F.Cu', 0.3, [(23.525, 5.4), (25.475, 5.4)])
A('W2', 'OUTPUT1_LOW', 'F.Cu', 0.3, [(26.2, 2.1), (26.7606, 2.6606), (26.7606, 4.75)])
# ch2: In2 wide straight to a via beside the FET, 0.3 neck to pin 5
for a, b in (((15.3, 5.4), (14.6282, 4.7282)),): B.drop('OUTPUT2_LOW', 'F.Cu', a, b); B.drop('OUTPUT2_LOW', 'In2.Cu', a, b)
B.drop('OUTPUT2_LOW', 'F.Cu', (14.1, 5.4), (15.3, 5.4)); B.drop('OUTPUT2_LOW', 'In2.Cu', (15.3, 5.4), (18.6, 5.4)); B.dropvia('OUTPUT2_LOW', (14.6282, 4.7282))
A('W2', 'OUTPUT2_LOW', 'In2.Cu', 1.0, [(18.6, 5.4), (14.9, 5.4)]); V('W2', 'OUTPUT2_LOW', (14.9, 5.4))
A('W2', 'OUTPUT2_LOW', 'F.Cu', 0.3, [(12.025, 4.75), (13.975, 4.75)])
A('W2', 'OUTPUT2_LOW', 'F.Cu', 0.3, [(12.025, 5.4), (13.975, 5.4), (14.9, 5.4)])
B.drop('OUTPUT2_LOW', 'F.Cu', (12.0, 4.6), (12.0, 3.8)); A('W2', 'OUTPUT2_LOW', 'F.Cu', 0.3, [(12.5, 4.6), (12.5, 3.8)])
# ch3: as ch1, a 0.3 neck from pin 5 to the 1.0 stub into the old via; R6935's tap meets the neck root
B.drop('OUTPUT3_LOW', 'F.Cu', (52.6, 5.4), (53.8, 5.4)); B.drop('OUTPUT3_LOW', 'F.Cu', (53.9125, 5.5125), (54.1, 5.7)); B.drop('OUTPUT3_LOW', 'F.Cu', (54.1, 5.7), (54.1, 6.15))
A('W2', 'OUTPUT3_LOW', 'F.Cu', 0.3, [(53.45, 5.4), (54.1, 6.05), (54.1, 6.15)])
A('W2', 'OUTPUT3_LOW', 'F.Cu', 0.3, [(50.525, 4.75), (52.475, 4.75)])
A('W2', 'OUTPUT3_LOW', 'F.Cu', 0.3, [(50.525, 5.4), (52.475, 5.4), (53.45, 5.4)])
B.drop('OUTPUT3_LOW', 'F.Cu', (53.7, 5.0), (53.7, 2.6)); A('W2', 'OUTPUT3_LOW', 'F.Cu', 0.3, [(53.7, 2.6), (53.7, 5.15), (53.45, 5.4)])
B.drop('OUTPUT3_LOW', 'F.Cu', (50.4, 4.6), (50.4, 3.9)); B.drop('OUTPUT3_LOW', 'F.Cu', (50.4, 3.9), (50.5, 3.8)); A('W2', 'OUTPUT3_LOW', 'F.Cu', 0.3, [(51.0, 4.6), (51.0, 3.8)])
# W3 high-side switches: one 0.4 bar per pad row, one straight 1.0 input run, ladder widths, taps pin 7 -> divider
X0 = {1: 21.75, 2: 10.25, 3: 48.75}
old_in = {1: [((23.05, 8.2), (22.4, 8.2)), ((22.4, 8.2), (21.75, 8.2)), ((23.3077, 8.0), (23.9, 8.0)), ((23.9, 8.0), (24.2, 8.3)), ((25.1, 8.3), (25.7, 8.3))],
          2: [((10.9, 8.2), (10.25, 8.2)), ((11.55, 8.2), (10.9, 8.2)), ((11.8, 8.0), (12.1, 8.3)), ((12.1, 8.3), (12.8, 8.3)), ((13.6, 8.3), (14.1, 8.8)), ((14.1, 8.8), (14.2, 8.8))],
          3: [((49.4, 8.2), (48.75, 8.2)), ((50.05, 8.2), (49.4, 8.2)), ((50.3059, 8.0), (50.6059, 8.3)), ((50.6059, 8.3), (51.2, 8.3)), ((52.1, 8.3), (52.7, 8.3))]}
old_out = {1: [((21.75, 14.0), (22.4, 14.0)), ((22.4, 14.0), (23.05, 14.0)), ((23.2, 14.7), (23.2, 15.2)), ((23.3071, 15.3071), (23.7, 15.7)), ((23.7, 15.7), (23.7, 16.0)), ((23.2, 13.4), (24.2, 13.4))],
           2: [((10.25, 14.0), (10.9, 14.0)), ((10.9, 14.0), (11.55, 14.0)), ((11.8029, 14.7), (13.5, 14.7)), ((13.7, 14.9), (17.05, 14.9)), ((12.8, 14.2), (12.8, 13.7))],
           3: [((48.75, 14.0), (49.4, 14.0)), ((49.865, 13.7), (49.2, 13.7)), ((49.865, 13.7), (49.9505, 13.7)), ((50.5, 13.5), (51.2, 13.5))]}
for ch, x0 in X0.items():
    for a, b in old_in[ch]: B.drop(f'PYRO{ch}_ENERGY', 'F.Cu', a, b)
    for a, b in old_out[ch]: B.drop(f'OUTPUT{ch}_HIGH', 'F.Cu', a, b)
    A('W3', f'PYRO{ch}_ENERGY', 'F.Cu', 0.4, [(x0, 8.45), (x0 + 1.3, 8.45), (x0 + 2.925, 8.45)])     # pins 10-9-8 bar on to C.1
    A('W3', f'PYRO{ch}_ENERGY', 'F.Cu', 0.8, [(x0 + 2.925, 8.7), (x0 + 4.475, 8.7)])                  # C.1 -> R.2 at the pads' width
    A('W3', f'OUTPUT{ch}_HIGH', 'F.Cu', 0.4, [(x0, 14.0), (x0 + 1.3, 14.0)])
    A('W3', f'OUTPUT{ch}_HIGH', 'F.Cu', 0.3, [(x0 + 1.3, 13.4), (x0 + 2.925, 13.4)])
A('W3', 'OUTPUT1_HIGH', 'F.Cu', 0.4, [(23.05, 14.5), (23.505, 14.955)])                        # neck at pin 7
A('W3', 'OUTPUT1_HIGH', 'F.Cu', 1.0, [(23.505, 14.955), (23.7, 15.15), (23.7, 16.0)])
A('W3', 'OUTPUT2_HIGH', 'F.Cu', 1.0, [(11.55, 14.9), (17.05, 14.9)])
B.save(sys.argv[2]); json.dump(C, open(sys.argv[3], 'w'))
for tag, net, layer, w, pts in C:
    bad = B.check(net, layer, w, pts)
    if bad: print(tag, net, layer, w, pts, bad)
print('adds', len(C), 'log', len(B.log))
