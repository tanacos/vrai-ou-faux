# -*- coding: utf-8 -*-
"""Pont vers noyau.c : compilation à la première utilisation (gcc, une fois par machine) et fonctions Python."""
import ctypes as C
import hashlib
import os
import subprocess
import tempfile

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))


def _compiler():
    src = os.path.join(ICI, "noyau.c")
    cpu = ""
    try:
        cpu = next((x for x in open("/proc/cpuinfo") if x.startswith("flags")), "")
    except OSError:
        pass
    sig = hashlib.sha1(open(src, "rb").read() + cpu.encode()).hexdigest()[:12]
    so = os.path.join(tempfile.gettempdir(), f"film_noyau_{sig}.so")
    if not os.path.exists(so):
        tmp = so + f".{os.getpid()}"
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fPIC", "-shared", "-o", tmp, src, "-lm"], check=True)
        os.replace(tmp, so)
    return C.CDLL(so)


L = _compiler()
_f = C.POINTER(C.c_float)
_b = C.POINTER(C.c_uint8)
_i = C.POINTER(C.c_int32)
ci, cf = C.c_int, C.c_float
L.poser.argtypes = [_f, ci, ci, _b, ci, ci, _f, cf, _f, ci, ci, ci, ci]
L.maillage.argtypes = [_f, _f, ci, ci, _b, ci, ci, _f, _i, ci, cf, ci]
L.semer.argtypes = [_f, ci, ci, _f, ci, ci]
L.graine.argtypes = [C.c_uint]
L.bruit.argtypes = [_f, ci, ci, cf, cf, cf, cf, cf, ci, cf, ci, cf]
L.rayons.argtypes = [_f, _f, ci, ci, cf, cf, ci, cf, cf]
L.eau.argtypes = [_f, ci, ci, cf, _f, ci, _f, ci]
L.ajouter.argtypes = [_f, ci, ci, _f, ci, ci, _f, ci]
L.voile.argtypes = [_f, ci, ci, _f, ci, ci, _f, cf]
L.fondre.argtypes = [_f, _f, _f, ci]
L.finir.argtypes = [_f, _b, ci, ci, _f, _f, ci, ci, ci, ci]
for _n in ("poser", "maillage", "semer", "graine", "bruit", "rayons", "eau", "ajouter", "voile", "fondre", "finir"):
    getattr(L, _n).restype = None


def pf(a):
    return a.ctypes.data_as(_f)


def f32(x):
    return np.ascontiguousarray(x, np.float32)


def poser(img, tex, M, op=1.0, teinte=(1, 1, 1), mode=0, boucle=False, ymin=None, ymax=None):
    """tex (uint8 RGBA prémultiplié) posée par M (2x3, texel -> pixel image) ; ymin, ymax : lignes de l'image à ne pas dépasser."""
    if op <= 0.002:
        return
    tex = np.ascontiguousarray(tex)                                 # une tranche numpy n'est pas contiguë : le noyau C la lirait de travers
    h, w = tex.shape[:2]
    H, W = img.shape[:2]
    A = np.vstack([np.asarray(M, float), [0, 0, 1]])
    try:
        inv = np.linalg.inv(A)
    except np.linalg.LinAlgError:
        return
    coins = A @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], float)
    y0, y1 = int(np.floor(coins[1].min())), int(np.ceil(coins[1].max())) + 1
    if boucle:
        y0, y1 = min(y0, 0) if abs(A[1, 0]) > 1e-6 else y0, max(y1, H) if abs(A[1, 0]) > 1e-6 else y1
    if ymin is not None:
        y0 = max(y0, int(ymin))
    if ymax is not None:
        y1 = min(y1, int(ymax))
    if y1 <= 0 or y0 >= H or y1 <= y0:
        return
    m = f32(inv[:2].ravel())
    L.poser(pf(img), W, H, tex.ctypes.data_as(_b), w, h, pf(m), op, pf(f32(teinte)), mode, int(boucle), y0, y1)


def maillage(img, tex, sommets, triangles, zb=None, op=1.0, mode=0):
    H, W = img.shape[:2]
    tex = np.ascontiguousarray(tex)
    s, t = f32(sommets), np.ascontiguousarray(triangles, np.int32)
    L.maillage(pf(img), pf(zb) if zb is not None else None, W, H, tex.ctypes.data_as(_b), tex.shape[1], tex.shape[0], pf(s),
               t.ctypes.data_as(_i), len(t), op, mode)


def semer(img, p, forme=0):
    p = f32(p)
    if len(p):
        L.semer(pf(img), img.shape[1], img.shape[0], pf(p), len(p), forme)


def graine(s):
    L.graine(int(s) & 0xFFFFFFFF)


def bruit(w, h, ox=0.0, oy=0.0, ex=0.01, ey=None, z=0.0, octaves=5, gain=0.5, mode=0, warp=0.0):
    out = np.empty((h, w), np.float32)
    L.bruit(pf(out), w, h, ox, oy, ex, ex if ey is None else ey, z, octaves, gain, mode, warp)
    return out


def rayons(src, lx, ly, n=40, portee=0.85, decr=0.965):
    src = f32(src)
    out = np.empty_like(src)
    L.rayons(pf(src), pf(out), src.shape[1], src.shape[0], lx, ly, n, portee, decr)
    return out


def eau(img, yh, ciel, t, lx, reflet=1.0, agitation=1.0, lumiere=(1, .8, .5), fond=(.02, .04, .07), echelle=1.0, derive=0.0,
        largeur=150.0, op=1.0, y1=None):
    ciel = f32(ciel)
    par = f32([t, lx, reflet, agitation, *lumiere, *fond, echelle, derive, largeur, op])
    H, W = img.shape[:2]
    L.eau(pf(img), W, H, yh, pf(ciel), len(ciel), pf(par), H if y1 is None else int(y1))


def ajouter(img, src, gain=(1, 1, 1), ecran=False):
    """src : image réduite (h, w), (h, w, 1) ou (h, w, 3), agrandie et ajoutée à img."""
    if src.ndim == 2:
        src = src[..., None]
    if src.shape[2] == 1:
        src = np.repeat(src, 3, axis=2)
    src = f32(src)
    if np.isscalar(gain):
        gain = (gain,) * 3
    L.ajouter(pf(img), img.shape[1], img.shape[0], pf(src), src.shape[1], src.shape[0], pf(f32(gain)), int(ecran))


def voile(img, masque, col, op=1.0):
    masque = f32(masque)
    L.voile(pf(img), img.shape[1], img.shape[0], pf(masque), masque.shape[1], masque.shape[0], pf(f32(col)), op)


def fondre(a, b, masque):
    L.fondre(pf(a), pf(b), pf(f32(masque)), masque.size)


def finir(img, par, grain, gx=0, gy=0):
    out = np.empty(img.shape, np.uint8)
    L.finir(pf(img), out.ctypes.data_as(_b), img.shape[1], img.shape[0], pf(f32(par)), pf(grain), grain.shape[1], grain.shape[0],
            gx, gy)
    return out
