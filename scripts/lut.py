"""Bakes Blender's AgX High Contrast view into a 3D LUT for the finishing pass: blender -b -P scripts/lut.py -- lut.npy"""
import bpy, sys, os, numpy as np
import PyOpenColorIO as ocio
cfg = ocio.Config.CreateFromFile(os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles', 'colormanagement', 'config.ocio'))
n = 48; ax = np.exp2(np.linspace(-11, 6, n)) - 2 ** -11                      # log-spaced linear light
r, g, b = np.meshgrid(ax, ax, ax, indexing='ij'); a = np.stack([r, g, b], -1).astype(np.float32).reshape(-1, 3).copy()
src = 'Linear Rec.709'; t = ocio.DisplayViewTransform(src=src, display='sRGB', view='AgX')
gp = ocio.GroupTransform([ocio.LegacyViewingPipeline().getDisplayViewTransform()] if False else [])
v = ocio.LegacyViewingPipeline(); v.setDisplayViewTransform(t); v.setLooksOverrideEnabled(True); v.setLooksOverride('AgX - High Contrast')
cpu = v.getProcessor(cfg).getDefaultCPUProcessor(); cpu.applyRGB(a)
np.save(sys.argv[-1], a.reshape(n, n, n, 3)); print('LUT', a.min(), a.max(), a.reshape(n, n, n, 3)[n // 2, n // 2, n // 2])
