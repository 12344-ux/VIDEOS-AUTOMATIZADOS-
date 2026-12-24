"""
La nieve que cae al otro lado de una ventana, y las luces de un árbol que titilan. Lo llama corriente.py cuando el clip lleva «nieva»:

    {"navidad": {"de": "navidad", "dur": 2.0, "nieva": {"ventana": [[118, 146], …], "arbol": [[x, y]…], "luces": 0.35, "fuera": [[[x, y]…]…],
                                                        "limpia": [[[x, y]…]…], "n": 260, "v": [-50, 330]}}}

«ventana»: el cristal, en la plancha a 1080 × 1920. «arbol»: el que hay delante, por su silueta; sus luces suben y bajan lo que diga «luces», cada una a su
compás. «fuera»: lo demás que tapa el cristal. «v»: lo que baja el copo más cercano, en píxeles por segundo; «desenfoca», lo borrosos que son de más
(si la ventana está muy desenfocada). Los copos que ya pintó FLUX están congelados: se
quitan con un filtro de mediana, que en una ciudad desenfocada no se nota, y se le devuelve el grano; «limpia», dónde más los hay (dentro del cuarto).
"""
import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30


def poligono(p, borde=2.0):
    m = np.zeros((H, W), np.float32)
    cv2.fillPoly(m, [np.array(p, np.int32)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), borde)


def cristal(v):
    """Dónde se ve la calle (0–1)."""
    m = poligono(v['ventana'])
    for p in v.get('fuera', []) + ([v['arbol']] if v.get('arbol') else []):
        m *= 1 - poligono(p)
    return m


def titila(img, arbol, fuerza, az):
    """La ganancia de cada luz del árbol, con su propio compás: devuelve una función del tiempo."""
    s = cv2.GaussianBlur(img, (0, 0), 1.5)
    luz = ((s[..., 2] > 215) & (s[..., 2] - s[..., 0] > 25) & (poligono(arbol) > 0.5)).astype(np.uint8)
    k, mapa, dato, _ = cv2.connectedComponentsWithStats(luz)
    for i in range(1, k):
        if not 12 <= dato[i, cv2.CC_STAT_AREA] <= 1500:              # una lámpara o una ventana no titila
            luz[mapa == i] = 0
    if not luz.any():
        return lambda t: None
    _, cerca = cv2.distanceTransformWithLabels(1 - luz, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_CCOMP)
    halo = cv2.GaussianBlur(luz.astype(np.float32), (0, 0), 7)
    halo = np.clip(halo / 0.22, 0, 1)
    fase, vel = az.uniform(0, 2 * np.pi, cerca.max() + 1).astype(np.float32), az.uniform(0.35, 0.95, cerca.max() + 1).astype(np.float32)
    F, V = fase[cerca], vel[cerca]
    return lambda t: (1 + fuerza * halo * np.sin(2 * np.pi * V * t + F))[..., None]


def nieva(img, c):
    v = c['nieva']
    az = np.random.default_rng(v.get('semilla', 5))
    m = cristal(v)
    limpia = cv2.medianBlur(np.clip(img, 0, 255).astype(np.uint8), 11).astype(np.float32) + cv2.GaussianBlur(az.normal(0, 7.0, img.shape).astype(np.float32), (0, 0), 0.8)
    q = m
    for p in v.get('limpia', []):
        q = np.maximum(q, poligono(p, 4))
    for p in v.get('fuera', []):
        q = q * (1 - poligono(p))
    base = img * (1 - q[..., None]) + limpia * q[..., None]
    luces = titila(img, v['arbol'], v['luces'], az) if v.get('luces') else (lambda t: None)
    n, (vx, vy) = v.get('n', 260), v.get('v', [-50, 330])
    x0, y0, x1, y1 = (f([p[i] for p in v['ventana']]) for f, i in ((min, 0), (min, 1), (max, 0), (max, 1)))
    ancho, alto = x1 - x0 + 160, y1 - y0 + 80
    # Tres distancias: muchos copos pequeños y lentos al fondo, y unos pocos grandes, rápidos y algo borrosos delante.
    z = np.concatenate([az.uniform(0.28, 0.45, int(n * 0.60)), az.uniform(0.5, 0.72, int(n * 0.30)), az.uniform(0.85, 1.0, int(n * 0.10))])
    X, Y, S, K = az.uniform(0, ancho, len(z)), az.uniform(0, alto, len(z)), az.uniform(0, 6.28, len(z)), az.uniform(0.75, 1.25, len(z))
    foco = v.get('desenfoca', 0)
    capas = [(z < 0.47, 0.6 + foco * 0.7, 0.42), ((z > 0.47) & (z < 0.8), 0.9 + foco, 0.62), (z > 0.8, 2.0 + foco * 1.6, 0.85)]
    color = np.array(v.get('color', [238, 226, 214]), np.float32)
    for f in range(int(round(c['dur'] * FPS))):
        t = c.get('t0', 0) + f / FPS
        a = np.zeros((H, W), np.float32)
        for que, borra, alfa in capas:
            capa = np.zeros((H, W), np.uint8)
            for i in np.where(que)[0]:
                u, w = vx * z[i] * K[i], vy * z[i] * K[i]
                x = x0 - 80 + (X[i] + u * t + 9 * z[i] * np.sin(1.7 * t + S[i])) % ancho
                y = y0 - 40 + (Y[i] + w * t) % alto
                g = 1.1 + 4.6 * z[i] ** 2 + 2.2 * foco * z[i]
                cv2.line(capa, (int((x - u / 90) * 16), int((y - w / 90) * 16)), (int((x + u / 90) * 16), int((y + w / 90) * 16)), 255, max(1, int(round(g))), cv2.LINE_AA, 4)
            a = np.maximum(a, cv2.GaussianBlur(capa.astype(np.float32) / 255, (0, 0), borra) * alfa)
        a = (a * m)[..., None]
        g = luces(t)
        r = base if g is None else base * g
        yield np.clip(r * (1 - a) + color * a, 0, 255).astype(np.uint8)
