"""Hareket bulanikligi denetimi: kare 0, bulaniksiz + goz noktasinin kare basina ekran kaymasi."""
import sys, importlib, shot as S, numpy as np
from snake import *; from shape import *
mod = importlib.import_module('w_home'); sh = mod.Shot_((1920, 1080), 70, 48); out = sys.argv[1]
sh.key_camera([0, 1, 2]); sc = __import__('bpy').context.scene
for f in (0, 1, 2):
    sc.frame_set(f); fr = sh.fr(f / 30); print(f, [np.round(sh.project([at(fr, EYE_H * HL + dx, -.075, .03)])[0], 2).tolist() for dx in (-.05, 0, .05)], np.round(sh.cam_o.matrix_world.translation, 4))
sh.run([0], out + '/home', blur=False, skip=False)
