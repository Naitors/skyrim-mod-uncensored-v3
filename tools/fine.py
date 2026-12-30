"""Finer tools for things worn next to a face, where he will look from a hand's breadth away: smooth curves, thin edges that
taper to nothing, hair that runs the way hair runs. Everything here has true curved normals and texture running along it."""
import math
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from meshlib import MATS

def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def curve(pts, n=24, closed=False):
    "A smooth line through the points given, n of them, evenly along it."
    p = np.array(pts, float); p = np.vstack([p, p[:1]]) if closed else p; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1) ** .7)]
    f = CubicSpline(d, p, bc_type='periodic' if closed else 'natural'); q = f(np.linspace(0, d[-1], 400)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, L[-1], n + bool(closed))
    q = np.stack([np.interp(t, L, q[:, k]) for k in range(3)], 1); return q[:-1] if closed else q
def along(r, n):
    "Radii given at even steps, spread smoothly over n rings."
    r = np.atleast_1d(np.asarray(r, float)); return np.full(n, r[0]) if len(r) == 1 else PchipInterpolator(np.linspace(0, 1, len(r)), r)(np.linspace(0, 1, n))
def _emit(m, mat, P, N, U, closed_u=False, flip=False):
    i, j = np.meshgrid(np.arange(P.shape[0] - 1), np.arange(P.shape[1] - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); a, b, c, d = (i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)
    pick = lambda A: np.concatenate([np.stack([A[a], A[b], A[c]], 1), np.stack([A[a], A[c], A[d]], 1)])
    p, n, u = pick(P), pick(N), pick(U); g = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); ok = np.linalg.norm(g, axis=1) > 1e-5; p, n, u, g = p[ok], n[ok], u[ok], g[ok]
    back = (g * n.mean(1)).sum(1) < 0; p[back] = p[back][:, ::-1]; n[back] = n[back][:, ::-1]; u[back] = u[back][:, ::-1]; m.tris(mat, p, n, u)

def rod(m, mat, path, r, n=8, flat=1., out=None, around=1., sc=None, ends='round', closed=False, v01=False):
    """A smooth rod along a path. r: one radius or several, spread along it. flat: how thick it is for its width, with the thin
    way pointing along out. ends: 'round' or 'open'. v01: the texture runs once from end to end."""
    p = np.array(path, float); k = len(p); w = along(r, k) if np.ndim(r) == 0 or len(np.atleast_1d(r)) != k else np.asarray(r, float); sc = sc or MATS[mat][1]
    T = unit(np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else unit(np.gradient(p, axis=0)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if out is None:
        y = np.zeros_like(p); v = np.cross(T[0], [0, 0, 1.] if abs(T[0, 2]) < .9 else [1., 0, 0])
        for i in range(k): v = unit(v - T[i] * (v @ T[i])); y[i] = v
    else: y = np.broadcast_to(np.asarray(out, float), p.shape); y = unit(y - T * (y * T).sum(1, keepdims=True))
    if ends == 'round' and not closed:  # three more rings at each end, closing like the end of a finger
        a = np.radians([72, 45, 18]); e = lambda i, s: (p[i] + s * T[i] * w[i] * min(flat, 1) * np.sin(a)[:, None], w[i] * np.cos(a), np.repeat(T[i:i + 1] if i >= 0 else T[-1:], 3, 0), np.repeat(y[i:i + 1] if i >= 0 else y[-1:], 3, 0))
        A, B = e(0, -1), e(-1, 1); p = np.vstack([A[0], p, B[0][::-1]]); w = np.r_[A[1], w, B[1][::-1]]; T = np.vstack([A[2], T, B[2]]); y = np.vstack([A[3], y, B[3]]); L = np.r_[[L[0]] * 3, L, [L[-1]] * 3]
    if closed: p, w, T, y = (np.concatenate([q, q[:1]]) for q in (p, w, T, y)); L = np.r_[L, L[-1] + np.linalg.norm(p[-1] - p[-2])]
    x = np.cross(y, T); a = np.linspace(0, 2 * math.pi, n + 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; dr = np.gradient(w, np.maximum(s, np.arange(len(s)) * 1e-6)) if len(p) > 2 else np.zeros(len(p))
    P = p[:, None] + x[:, None] * (np.cos(a)[None, :, None] * w[:, None, None]) + y[:, None] * (np.sin(a)[None, :, None] * w[:, None, None] * flat)
    N = unit(x[:, None] * (np.cos(a)[None, :, None] * flat) + y[:, None] * np.sin(a)[None, :, None] - T[:, None] * np.clip(dr, -3, 3)[:, None, None] * min(flat, 1))
    U = np.stack(np.broadcast_arrays(np.linspace(0, around, n + 1)[None], (L / max(L[-1], 1e-6) if v01 else L / sc)[:, None]), -1); _emit(m, mat, P, N, U); return m
def sheet(m, mat, G, uv=None, wrap=False, thick=0., two=True, sc=None):
    "A curved surface through a grid of points, smooth all over. thick: with a real edge to it."
    G = np.array(G, float); sc = sc or MATS[mat][1]
    if wrap: du = np.roll(G[:, :-1], -1, 1) - np.roll(G[:, :-1], 1, 1); du = np.concatenate([du, du[:, :1]], 1)
    else: du = np.gradient(G, axis=1)
    dv = np.gradient(G, axis=0); N = unit(np.cross(du, dv))
    if uv is None: uv = np.stack([np.cumsum(np.c_[np.zeros(len(G)), np.linalg.norm(np.diff(G, axis=1), axis=2)], 1) / sc, np.cumsum(np.r_[np.zeros((1, G.shape[1])), np.linalg.norm(np.diff(G, axis=0), axis=2)], 0) / sc], -1)
    if thick:
        _emit(m, mat, G + N * thick / 2, N, uv); _emit(m, mat, G - N * thick / 2, -N, uv)
        for i in (0, -1): E = np.stack([G[i] + N[i] * thick / 2, G[i] - N[i] * thick / 2]); _emit(m, mat, E, np.stack([unit(dv[i] * (-1 if i == 0 else 1))] * 2), np.stack([uv[i]] * 2))
        if not wrap:
            for j in (0, -1): E = np.stack([G[:, j] + N[:, j] * thick / 2, G[:, j] - N[:, j] * thick / 2]); _emit(m, mat, E, np.stack([unit(du[:, j] * (-1 if j == 0 else 1))] * 2), np.stack([uv[:, j]] * 2))
    else:
        _emit(m, mat, G, N, uv)
        if two: _emit(m, mat, G, -N, uv)
    return m
def turned(m, mat, prof, n=20, c=(0, 0, 0), R=None, sc=None, k=None):
    "Something off a lathe, with a smooth profile. k: how many rings to round it off with."
    pr = np.array(prof, float); pr = curve(np.c_[pr, np.zeros(len(pr))], k)[:, :2] if k else pr; pr[:, 0] = np.maximum(pr[:, 0], 0); sc = sc or MATS[mat][1]; R = np.eye(3) if R is None else R; a = np.linspace(0, 2 * math.pi, n + 1)
    d = np.gradient(pr, axis=0); nn = unit(np.stack([d[:, 1], -d[:, 0]], 1)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]
    P = np.stack([pr[:, :1] * np.cos(a), pr[:, :1] * np.sin(a), np.repeat(pr[:, 1:], n + 1, 1)], -1); N = np.stack([nn[:, :1] * np.cos(a), nn[:, :1] * np.sin(a), np.repeat(nn[:, 1:], n + 1, 1)], -1)
    U = np.stack(np.broadcast_arrays((a / (2 * math.pi) * max(1, round(2 * math.pi * pr[:, 0].max() / sc)))[None], -L[:, None] / sc), -1); _emit(m, mat, P @ R.T + np.asarray(c, float), N @ R.T, U); return m
def drop(m, mat, c, r, n=10, k=7, s=(1, 1, 1)):
    "A round bead, really round."
    t = np.linspace(0, math.pi, k); a = np.linspace(0, 2 * math.pi, n + 1); D = np.stack([np.sin(t)[:, None] * np.cos(a), np.sin(t)[:, None] * np.sin(a), np.repeat(-np.cos(t)[:, None], n + 1, 1)], -1); s = np.array(s, float)
    _emit(m, mat, D * r * s + np.asarray(c, float), unit(D / s), np.stack(np.broadcast_arrays(a[None] / 6.283, t[:, None] / 3.1416), -1)); return m
def ring(m, mat, c, R_, r, ax=(0, 0, 1), n=18, k=6, squash=1.):
    "A closed ring round an axis."
    z = unit(ax); x = unit(np.cross(z, [1., 0, 0] if abs(z[0]) < .9 else [0, 1., 0])); y = np.cross(z, x); a = np.linspace(0, 2 * math.pi, n + 1)[:-1]
    return rod(m, mat, np.asarray(c, float) + R_ * (np.cos(a)[:, None] * x + squash * np.sin(a)[:, None] * y), r, k, closed=True)
def chain(m, mat, a, b, sag=0., link=1.15, r=.085, seg=8, k=4):
    "Fine links from a to b, each through the last. seg, k: how round a link is, and its wire."
    a, b = np.asarray(a, float), np.asarray(b, float); p = curve([a, (a + b) / 2 - [0, 0, sag], b], 60) if sag else np.linspace(a, b, 60); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(L[-1] / (link * .78)))
    for i, t in enumerate(np.linspace(0, L[-1], n)):
        c = np.array([np.interp(t, L, p[:, k]) for k in range(3)]); e = np.array([np.interp(min(t + .3, L[-1]), L, p[:, k]) - np.interp(max(t - .3, 0), L, p[:, k]) for k in range(3)]); e = unit(e); s = unit(np.cross(e, [1., 0, 0] if i % 2 else [0, 1., .1])); q = np.linspace(0, 6.283, seg + 1)[:-1]
        rod(m, mat, c + np.cos(q)[:, None] * e * link * .5 + np.sin(q)[:, None] * s * link * .3, r, k, closed=True)
def lock(m, mat, pts, r, n=26, flat=.45, out=None, k=7, sc=26.):
    "A lock of hair: flat, soft at both ends, strands running along it."
    p = curve(pts, n); return rod(m, mat, p, r, k, flat=flat, out=out, around=max(1, round(np.max(r) * 1.2)) * .5, sc=sc)
