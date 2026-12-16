"""F401's 3D model: a plain box for the Littelfuse NANO2 451/453 fuse, which KiCad's library has no model for.
6.10 x 2.69 mm from the data sheet's drawing (the footprint's fab outline agrees); the height, 2.69 mm, is the
drawing's other 2.69 figure (inferred). Centred on the footprint origin, sitting on the board. Needs OCP
(pip install cadquery-ocp). Run: python3 hardware/churro/tools/make_fuse_model.py
hardware/churro/libraries/3d/Fuse.3dshapes/Fuse_Littelfuse-NANO2-451_453.step"""
import sys
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.gp import gp_Pnt
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.Interface import Interface_Static
L, W, H = 6.10, 2.69, 2.69
box = BRepPrimAPI_MakeBox(gp_Pnt(-L / 2, -W / 2, 0), L, W, H).Shape()
Interface_Static.SetCVal_s('write.step.schema', 'AP214')
w = STEPControl_Writer()
w.Transfer(box, STEPControl_AsIs)
assert w.Write(sys.argv[1]) == 1
