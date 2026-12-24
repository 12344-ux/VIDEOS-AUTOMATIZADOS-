"""
El vapor que sube de una plancha (un balde de agua caliente, un aliento). Lo llama corriente.py cuando el clip lleva «vapor»:

    {"balde": {"de": "balde", "dur": 2.2, "vapor": {"eje": [[525, 1160, 215, 0.4], [540, 900, 215, 1], …], "v": 430, "fuerza": 0.55}}}

«eje»: por dónde sube, de la boca hacia arriba: x, y, medio ancho y cuánto se ve ahí (0–1), en la plancha a 1080 × 1920. «v», en píxeles por segundo.
El vapor que ya pintó FLUX no se puede arrastrar (llevaría consigo los edificios de detrás): se queda, ondula unos píxeles, como el aire caliente, y por
encima suben otras volutas con su mismo color en cada altura.
"""
import cv2
import numpy as np

W, H, FPS, R = 1080, 1920, 30, 3                                # R: el humo es suave, y se calcula a un tercio


def nube(semilla, n=512, celdas=(4, 8, 16, 32, 64)):
    """Ruido de nubes, de 0 a 1, que se repite sin costura en los dos sentidos."""
    az, s = np.random.default_rng(semilla), 0
    for k, c in enumerate(celdas):
        r = np.tile(az.standard_normal((c, c)).astype(np.float32), (3, 3))
        s = s + 0.55 ** k * cv2.resize(r, (3 * n, 3 * n), interpolation=cv2.INTER_CUBIC)[n:2 * n, n:2 * n]
    a, b = np.percentile(s, (1, 99))
    return np.clip((s - a) / (b - a), 0, 1).astype(np.float32)


def lee(t, u, v):
    """La nube t en (u, v), en vueltas: 1 es el dibujo entero."""
    n = t.shape[0]
    return cv2.remap(t, np.mod(u, 1).astype(np.float32) * n - 0.5, np.mod(v, 1).astype(np.float32) * n - 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def suave(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def humea(img, c):
    v = c['vapor']
    e = np.array(sorted(v['eje'], key=lambda p: p[1]), float)   # de arriba abajo
    V, F, z = v.get('v', 430), v.get('fuerza', 0.55), v.get('talla', 1.0)
    h, w = H // R, W // R
    y, x = np.mgrid[0:h, 0:w].astype(np.float32) * R
    xc, hw, k = (np.interp(y[:, 0], e[:, 1], e[:, i]).astype(np.float32)[:, None] for i in (0, 2, 3))
    k = k * (y[:, :1] <= e[-1, 1])
    u, s = (x - xc) / hw, e[-1, 1] - y
    env = np.clip(1 - u * u, 0, 1) ** 1.4 * k
    # Su color en cada altura: el de lo más claro del vapor que ya hay.
    p = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    lum, col = p.mean(2), np.zeros((h, 3), np.float32)
    for j in range(h):
        m = env[j] > 0.25 * max(env[j].max(), 1e-3)
        if m.sum() > 8:
            m &= lum[j] >= np.percentile(lum[j][m], 70)
            col[j] = p[j][m].mean(0)
    ok = np.where(col.sum(1) > 0)[0]
    col = np.stack([np.interp(np.arange(h), ok, col[ok, i]) for i in range(3)], 1).astype(np.float32)
    col = np.clip(cv2.GaussianBlur(col[:, None], (1, 133), 0, sigmaY=22) * v.get('claro', 1.10), 0, 245)
    col = cv2.resize(np.repeat(col.reshape(h, 1, 3), 4, 1), (W, H), interpolation=cv2.INTER_LINEAR)
    A, B, C = nube(7), nube(11), nube(23)
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    a_todo = lambda m: cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC)
    for n in range(int(round(c['dur'] * FPS))):
        t = c.get('t0', 0) + n / FPS
        o1, o2 = lee(C, x / (640 * z) + 0.03 * t, (s - 0.60 * V * t) / (700 * z)) - 0.5, lee(C, x / (520 * z) + 0.4, (s - 0.45 * V * t) / (560 * z) + 0.3) - 0.5
        n1 = lee(A, (x - xc) / (760 * z) + 0.22 * o1, -(s - V * t) / (900 * z) + 0.16 * o2)
        n2 = lee(B, (x - xc) / (430 * z) + 0.30 * o2, -(s - 1.35 * V * t) / (560 * z) + 0.20 * o1)
        q = 0.62 * n1 + 0.38 * (1 - np.abs(2 * n2 - 1))        # volutas gruesas, y las hebras de sus bordes
        a = a_todo(env * suave(0.40, 0.88, q) * F)[..., None]
        hueco = a_todo(env * (1 - suave(0.25, 0.62, q)))[..., None]
        d = a_todo(env)
        r = cv2.remap(img, gx + 11 * d * a_todo(o1), gy + 13 * d * a_todo(o2), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        r = r * (1 - 0.06 * hueco)
        yield np.clip(r * (1 - a) + col * a, 0, 255).astype(np.uint8)
