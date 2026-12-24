// Una grieta de la Antártida: dos paredes de hielo que se hunden en lo azul y luego en lo negro, la tapa de nieve que la escondía, con el agujero por donde
// cayó, y un hombre colgado de la cuerda de su trineo (Douglas Mawson, corto 45). Metros: x, de pared a pared; y, a lo largo de la grieta; z, arriba (0, la nieve).
#define CAMPOS(X) \
    X(ox, 0) X(oy, -6) X(oz, -4) X(cx, 0) X(cy, 0) X(cz, -4) X(fov, 40) X(giro, 0) X(expo, 1) \
    X(z, -4.2)       /* a qué altura lleva las manos */ \
    X(vaiven, 0)     /* cuánto se balancea, en grados */ \
    X(rota, 0)       /* hacia dónde mira, en grados */ \
    X(trepa, 0)      /* 0-1: trepa (los brazos se alternan) en vez de colgar; 2: cae, con los brazos y las piernas abiertos */ \
    X(brazada, 0)    /* cuántas brazadas lleva */ \
    X(hombre, 1) X(cuerda, 1) \
    X(largo, 6)      /* los metros de cuerda, de la vara del trineo a su arnés: lo que sobra al trepar cuelga en una vuelta */ \
    X(agujero, 0.55) /* el radio del agujero de la tapa */ \
    X(trozos, -1)    /* segundos desde que se rompe la tapa: los pedazos de nieve que caen */ \
    X(fuerza, 1)     /* cuántos pedazos */ \
    X(luz, 1) X(haz, 1) X(copos, 1) \
    X(sombra, 99)    /* por dónde va, a lo largo de la grieta, la sombra de lo que cruza por encima de la tapa (99: nadie) */ \
    X(fondo, 1)      /* lo que se ve del fondo: 0, negro */
#define HOLGURA 0.03f
#define UMBRAL 0.022f
#include "base.h"

static Cuerpo H; static float RA, SOLX; static V FRENTE; static V GANCHO;
static inline float eje(float y, float z) { return 0.42f * sinf(y * 0.21f + 0.4f) + 0.20f * sinf(y * 0.57f - z * 0.11f) - 0.030f * z * 0.5f; }   // por dónde va la grieta
static inline float medio(float y, float z) {   // la mitad de su ancho
    float h = -z, w = 1.02f + 0.18f * sinf(y * 0.33f + 1.7f) + 0.10f * sinf(z * 0.47f + y * 0.3f); return w * (1 - 0.45f * paso(6, 60, h)) + 0.22f * paso(1.2f, 0, h);
}
static float pared(V p) {   // positivo en el aire de la grieta
    float w = medio(p.y, p.z) - fabsf(p.x - eje(p.y, p.z)), l = p.x > eje(p.y, p.z) ? 3.0f : 11.0f; if (w > 0.75f || w < -0.75f) return w;
    float g = fbm(p.y * 0.55f + l, p.z * 0.42f, l, 3), c = 1 - 2 * fabsf(ruido3(p.y * 1.5f + l, p.z * 0.75f + 0.8f * g, l * 2) - 0.5f);   // bultos anchos y aristas, como astillas de hielo
    return w - 0.62f * (g - 0.45f) - 0.17f * c * c + 0.05f * (fbm(p.y * 4.2f, p.z * 3.1f + l, l, 2) - 0.5f);
}
static inline float nieve(float x, float y) { return 0.10f * (fbm(x * 0.9f + 4, y * 0.5f, 2, 3) - 0.5f) + 0.035f * sinf(x * 5.5f + 2.5f * fbm(x, y * 0.6f, 1, 2)); }
static inline float labio(float a) { return RA * (1 + 0.22f * sinf(a * 3 + 1.2f) + 0.12f * sinf(a * 7 + 0.5f) + 0.07f * sinf(a * 13)); }   // el borde del agujero, roto
static inline float tapa(V p) {   // el puente de nieve, con su agujero
    float r = hypotf(p.x - GANCHO.x, p.y), b = labio(atan2f(p.y, p.x - GANCHO.x)), gr = 0.30f + 0.10f * paso(0, 2, r) + 0.12f * (fbm(p.x * 2.2f, p.y * 2.2f, 6, 3) - 0.5f);
    float s = p.z > -0.1f ? nieve(p.x, p.y) : 0, dz = fmaxf(p.z - s, -(p.z + gr)); return fmaxf(dz, (b + 0.10f * (p.z + 0.2f) - r) * 0.85f);
}
static float escena(V p, int *mat) {
    float d = fmaxf(p.z - (p.z > -0.3f ? nieve(p.x, p.y) : 0), pared(p)); *mat = 0; if (p.z > -1.2f) { float t = tapa(p); if (t < d) { d = t; *mat = 1; } } return d;
}
static const Cuadro *Q_; static float libre(V p) { int m; float e = escena(p, &m) * 0.55f; if (Q_->hombre > 0) e = fminf(e, lar(men(p, H.cen)) - H.r); return p.z > 1.0f ? fminf(p.z - 0.8f, 1) : e; }
static void cuerpo(const Cuadro *q) {
    memset(&H, 0, sizeof H); float a = q->vaiven * 0.0174533f, l = fmaxf(0.2f, -q->z), g = q->rota * 0.0174533f, k = lim(q->trepa, 0, 1), s = sinf(q->brazada * 6.2831853f), cae = lim(q->trepa - 1, 0, 1); k *= 1 - cae;
    V M = mas(GANCHO, v3(l * sinf(a), 0.35f * l * sinf(a * 0.7f), -l * cosf(a))), u = uni(men(GANCHO, M)), F = v3(sinf(g), -cosf(g), 0), L = uni(cruz(u, F)); FRENTE = F = cruz(L, u);   // F: hacia dónde mira; L: su izquierda
    #define Q(x, y_, z_) mas(M, mas(mas(por(L, x), por(F, y_)), por(u, z_)))
    float m1 = 0.13f * k * s, m2 = -m1;   // una mano sube mientras la otra tira
    H.mi = Q(0.03f, 0.0f, 0.06f + m1); H.md = Q(-0.03f, 0.0f, -0.10f + m2); H.cab = Q(0.0f, 0.13f, -0.42f); H.pec = Q(0, 0.14f, -0.70f); H.pel = Q(0, 0.17f - 0.02f * k, -1.20f);
    H.ci = Q(0.20f, 0.10f, -0.34f + 0.4f * m1); H.cd = Q(-0.20f, 0.10f, -0.38f + 0.4f * m2);
    float r1 = 0.16f * k * (0.5f + 0.5f * s), r2 = 0.16f * k * (0.5f - 0.5f * s), o = (1 - k) * 0.07f * sinf(q->brazada * 9 + a * 12);   // colgando, las piernas flojas; trepando, abrazan la cuerda
    H.ri = Q(0.13f - 0.03f * k, 0.30f + 1.6f * r1, -1.60f + 1.3f * r1); H.rd = Q(-0.13f + 0.03f * k, 0.26f + 1.6f * r2, -1.62f + 1.3f * r2);
    H.ti = Q(0.10f - 0.08f * k, 0.10f - 0.10f * k + o, -2.00f + 0.9f * r1); H.td = Q(-0.12f + 0.09f * k, 0.04f - 0.05f * k - o, -2.02f + 0.9f * r2); H.pi = mas(H.ti, mas(por(F, 0.13f), por(u, -0.10f))); H.pd = mas(H.td, mas(por(F, 0.12f), por(u, -0.11f)));
    if (cae > 0) {   // cae: boca arriba, los brazos y las piernas abiertos
        H.mi = mix3(H.mi, Q(0.62f, 0.10f, -0.25f), cae); H.md = mix3(H.md, Q(-0.60f, 0.06f, -0.12f), cae); H.ci = mix3(H.ci, Q(0.42f, 0.12f, -0.52f), cae); H.cd = mix3(H.cd, Q(-0.42f, 0.10f, -0.46f), cae);
        H.ri = mix3(H.ri, Q(0.24f, 0.42f, -1.50f), cae); H.rd = mix3(H.rd, Q(-0.22f, 0.30f, -1.62f), cae); H.ti = mix3(H.ti, Q(0.34f, 0.30f, -1.92f), cae); H.td = mix3(H.td, Q(-0.36f, 0.02f, -1.98f), cae); H.pi = mix3(H.pi, Q(0.38f, 0.45f, -1.98f), cae); H.pd = mix3(H.pd, Q(-0.40f, 0.14f, -2.08f), cae);
    }
    H.lado = L; H.arr = uni(mas(u, por(F, 0.25f - 0.5f * k))); H.ropa = 3; ajusta(&H);
}
static void trozo(V p, float r, float sem) {   // un pedazo de nieve dura: un bloque de cantos rectos, que gira al caer, claro por arriba (los que pasan rozando la cámara, fuera)
    if (lar(men(p, CAM)) < 1.3f) return;
    float x, y, z; if (!pantalla(p, &x, &y, &z)) return; float R = fmaxf(r / z / TH / 2 * ANCHO, 1.0f * ANCHO / 1080.0f); if (R > ANCHO) return;
    const int n = 5 + (int)(sem * 7.3f) % 3; const float l = lim(expf(p.z / 7.0f), 0.05f, 1), th = 6.2831853f / n, ph = sem * 3.1f + (azar((int)(sem * 10), 3, 4) - 0.5f) * 7 * Q_->t, co = cosf(ph), se = sinf(ph), alto = 0.62f + 0.35f * azar((int)(sem * 10), 5, 4);
    float vx[8], vy[8], luz[8]; for (int k = 0; k < n; k++) { float R_ = 0.82f + 0.34f * azar((int)(sem * 10) + k, 7, 4); vx[k] = R_ * cosf(k * th); vy[k] = R_ * sinf(k * th); } vx[n] = vx[0]; vy[n] = vy[0];
    for (int k = 0; k < n; k++) { float ex = vx[k + 1] - vx[k], ey = vy[k + 1] - vy[k], q = 1 / sqrtf(ex * ex + ey * ey + 1e-6f), nx = ey * q, ny = -ex * q; luz[k] = 0.5f - 0.5f * (0.25f * (co * nx - se * ny) + 0.97f * (se * nx + co * ny)); }   // cada canto, según mire arriba o abajo
    for (int j = (int)(y - 1.3f * R - 1); j <= (int)(y + 1.3f * R + 1); j++) for (int i = (int)(x - 1.3f * R - 1); i <= (int)(x + 1.3f * R + 1); i++) {
        if (i < 0 || j < 0 || i >= ANCHO || j >= ALTO) continue; float px = (i + 0.5f - x) / R, py = (j + 0.5f - y) / R, dx = co * px + se * py, dy = (-se * px + co * py) / alto, a = atan2f(dy, dx); if (a < 0) a += 6.2831853f; int k = (int)(a / th); if (k >= n) k = n - 1;
        float ex = vx[k + 1] - vx[k], ey = vy[k + 1] - vy[k], d = hypotf(dx, dy) + 1e-5f, b = (vx[k] * ey - vy[k] * ex) / ((dx * ey - dy * ex) / d) * (1 + 0.22f * (ruido3(cosf(a) * 2.6f + sem, sinf(a) * 2.6f, sem) - 0.5f)), e = d / b, al = lim((1 - e) * R * alto + 0.5f, 0, 1); if (al <= 0) continue;
        float gr = 0.16f * (ruido3(dx * 3.5f + sem, dy * 3.5f, sem) - 0.5f), e2 = hypotf(dx - 0.24f * cosf(sem * 5), dy - 0.24f * sinf(sem * 5)) / b, g = l * (gr + mezcla(0.86f, 0.42f + 0.46f * luz[k], paso(0.42f, 0.66f, e2 + 1.4f * gr)));   // la cara de delante, descentrada
        Trazo *t = LIN + (long)j * ANCHO + i; if (t->a > 0 && t->z < z) continue; t->c = v3(g * 0.84f, g * 0.94f, g); t->a = al; t->z = z - 0.1f;
    }
}
// La cuerda: trenzada, y con un nudo cada dos pies, como la de Mawson (subió de uno en uno). s0: los metros de cuerda que van antes de a, para que los nudos no se muevan de sitio.
static float soga(V a, V b, float s0) {
    const float R0 = 0.012f, CADA = 0.61f; const float L = lar(men(b, a)); float za = pe(men(a, CAM), F_), zb = pe(men(b, CAM), F_); const float ZN = 0.25f; V A = a, B = b; float w0 = 0, w1 = 1; if (za < ZN && zb < ZN) return s0 + L;
    if (za < ZN) { w0 = (ZN - za) / (zb - za); a = mix3(A, B, w0); } else if (zb < ZN) { w1 = 1 - (ZN - zb) / (za - zb); b = mix3(A, B, w1); }
    float ax, ay, az, bx, by, bz; if (!pantalla(a, &ax, &ay, &az) || !pantalla(b, &bx, &by, &bz)) return s0 + L;
    const float K = ANCHO / (2 * TH), dx = bx - ax, dy = by - ay, l2 = dx * dx + dy * dy + 1e-6f, il = 1 / sqrtf(l2), M = 1.0f * ANCHO / 1080.0f; float R = 2.6f * fmaxf(R0 * K / fminf(az, bz), M) + 1.5f;
    int i0 = (int)lim(fminf(ax, bx) - R, 0, ANCHO), i1 = (int)lim(fmaxf(ax, bx) + R, -1, ANCHO - 1), j0 = (int)lim(fminf(ay, by) - R, 0, ALTO), j1 = (int)lim(fmaxf(ay, by) + R, -1, ALTO - 1);
    for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {
        float px = i + 0.5f - ax, py = j + 0.5f - ay, h = lim((px * dx + py * dy) / l2, 0, 1), iz = (1 - h) / az + h / bz, w = w0 + (w1 - w0) * (h / bz) / iz, s = s0 + w * L;   // los metros de cuerda, con su perspectiva
        float u = (s / CADA - floorf(s / CADA + 0.5f)) * CADA, nudo = expf(-u * u / (0.026f * 0.026f)), r = fmaxf(R0 * (1 + 1.15f * nudo) * K * iz, M), ex = px - h * dx, ey = py - h * dy, e = sqrtf(ex * ex + ey * ey), lado = (ex * dy - ey * dx) * il / (r + 1e-3f);
        float al = lim(r + 0.5f - e, 0, 1); if (al <= 0) continue; float hebra = fabsf(sinf(3.14159265f * (s / 0.030f * (1 - 0.35f * nudo) + (0.75f - 1.6f * nudo) * lado))), nit = paso(1.6f, 4.0f, r);   // de lejos, sin hebras: parpadearían
        toca(i, j, al, 1 / iz, por(v3(0.50f, 0.40f, 0.27f), (1.08f - 0.62f * lado * lado) * mezcla(0.80f, 0.42f + 0.62f * sqrtf(hebra), nit)));
    }
    return s0 + L;
}
static void prepara(Cuadro *q) {
    RA = q->agujero; GANCHO = v3(eje(0, 0) + 0.06f, 0, -0.02f); SOLX = GANCHO.x; H.r = 0;
    if (q->hombre > 0) { cuerpo(q); punto("hombre", H.cab); punto("manos", H.mi); punto("pies", H.pd); }
    Q_ = q; previo(libre, 0.02f, 60); punto("borde", GANCHO); punto("abismo", v3(eje(0, -30), 0, -30));
    if (q->cuerda > 0) {   // sube hasta el borde del agujero, donde está el trineo, y por debajo del arnés le cuelga un cabo
        V a = v3(GANCHO.x + 0.05f, -labio(-1.5207f) - 0.15f, 0.08f), n = mas(H.pec, por(FRENTE, 0.17f)); float cae = paso(0, 1, q->trepa - 1);
        V b = q->hombre > 0 ? mix3(H.mi, mix3(a, n, 0.72f), cae) : v3(GANCHO.x, 0, q->z), z = mix3(H.md, mix3(a, n, 0.86f), cae); float l = soga(a, b, 0);   // al caer se le va de las manos y tira del arnés
        if (q->hombre > 0) {   // lo que ya subió cuelga en una vuelta, de la mano de abajo al arnés
            l = soga(b, z, l); float baja = (0.5f - 0.35f * cae) * fmaxf(0, fminf(q->largo - l, 3.4f) - lar(men(n, z))); V r = z; for (int i = 1; i <= 16; i++) {
                float t = i / 16.0f, u = 4 * t * (1 - t); V p = mas(mix3(z, n, t), mas(por(FRENTE, 0.16f * u), v3(0.05f * u * sinf(q->t * 1.7f), 0, -baja * u))); l = soga(r, p, l); r = p;
            }
        }
    }
    if (q->trozos >= 0) for (int i = 0; i < (int)(46 * q->fuerza); i++) {   // los pedazos de la tapa: caen con la gravedad, cada uno con su adelanto
        float t = q->trozos - 0.22f * azar(i, 3, 1); if (t < 0) continue; float a = 6.2831853f * azar(i, 1, 1), r = RA * sqrtf(azar(i, 2, 1)), v = 0.35f * azar(i, 5, 1), ta = 0.03f + 0.15f * powf(azar(i, 4, 1), 3); V p = v3(GANCHO.x + (r + v * t) * cosf(a), (r + v * t) * sinf(a), -0.15f - 0.3f * azar(i, 6, 1) - 0.5f * t - 4.4f * t * t); if (p.z > -60) trozo(p, ta, i * 1.7f);
    }
    if (q->copos > 0) for (int i = 0; i < 240; i++) {   // nieve suelta que cae despacio en la luz
        float x = GANCHO.x + 1.1f * (azar(i, 11, 2) - 0.5f), y = 3.2f * (azar(i, 12, 2) - 0.5f), z = -fmodf(9 * azar(i, 13, 2) + (0.35f + 0.4f * azar(i, 14, 2)) * (q->t + 20), 9); V p = v3(x + 0.08f * sinf(q->t * 1.3f + i), y, z); if (lar(men(p, CAM)) < 0.7f) continue; halo(p, por(v3(0.80f, 0.92f, 1.0f), 0.10f * q->copos * q->luz * expf(z / 5)), 0.006f, 1.3f);
    }
}
static const V COL[NMAT] = {{0.10f, 0.075f, 0.055f}, {0.32f, 0.19f, 0.13f}, {0.36f, 0.29f, 0.18f}, {0.30f, 0.24f, 0.155f}, {0.34f, 0.28f, 0.21f}, {0.20f, 0.13f, 0.08f}, {0.13f, 0.085f, 0.05f}};   // pasamontañas, piel, gabardina, pantalón, botas de piel de reno, manoplas de lobo, arnés
static inline float claridad(V p) {   // la luz que baja por el agujero hasta p
    float dx = p.x - GANCHO.x, dy = p.y, h = fmaxf(0.05f, -p.z), r2 = dx * dx + dy * dy + h * h; return RA * RA * h / sqrtf(r2) / (r2 + 0.5f * RA * RA);
}
static inline V ambiente(float h) {   // la luz que le queda al hielo a h metros: cuanto más hondo, más azul (el hielo se come el rojo primero) y, al final, negro
    return mix3(por(v3(0.36f, 0.66f, 0.90f), 0.55f * expf(-h / 5.0f)), por(v3(0.020f, 0.150f, 0.330f), 1.0f * expf(-(h - 3) / 7.5f)), 0.25f + 0.75f * paso(0, 1, h / 16));
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    float t = salida(d), dm = 0; int mat = 0, mh = 0, da = 0; V p = o; const float FIN = 60; int hay = q->hombre > 0;
    for (int i = 0; i < 170 && t < FIN; i++) {
        p = mas(o, por(d, t)); if (p.z > 1.0f && d.z > 0) { t = FIN; break; }
        dm = escena(p, &mat); float e = dm * (p.z < -0.05f ? 0.62f : 0.55f); da = 0;
        if (hay) { float c = lar(men(p, H.cen)) - H.r; if (c < e) { if (c < 0.05f) { float f = persona(p, &H, &mh); if (f < e) { e = f * 0.8f; dm = f; da = 1; } } else e = fmaxf(c, 0.05f); } }
        if (dm < fmaxf(0.0012f, 0.5f * pix * t)) break; t += fmaxf(e, 0.0015f);
    }
    *prof = t; V c; float haz = 0;
    if (q->haz > 0) for (int i = 0; i < 14; i++) {   // el aire con nieve, encendido en el haz que entra por el agujero
        float s = fminf(t, 14) * (i + azar((int)(d.x * 9000), (int)(d.z * 9000), 3)) / 14; V a = mas(o, por(d, s)); if (a.z > -0.1f) continue; float r = hypotf(a.x - GANCHO.x, a.y), w = RA * (0.9f - 0.10f * a.z); haz += expf(-1.6f * r * r / (w * w)) * expf(a.z / 4.5f) * RA * RA / (w * w);
    }
    V bruma = por(v3(0.62f, 0.84f, 1.0f), 0.055f * haz * q->haz * q->luz * fminf(t, 14) / 14 * 2.2f);
    if (t >= FIN) {
        if (p.z > 1.0f) return mix3(v3(0.80f, 0.86f, 0.92f), v3(0.60f, 0.70f, 0.82f), lim(d.z, 0, 1));   // el cielo, cubierto y blanco
        float h = fmaxf(0, -p.z); return mas(por(mul(v3(0.68f, 0.84f, 0.92f), ambiente(h)), 0.55f * q->luz * mezcla(q->fondo, 1, expf(-h / 14))), bruma);   // lo hondo de la grieta, a lo largo: hielo que se pierde de vista
    }
    const float e = fmaxf(0.004f, 1.0f * pix * t); V n; int m_;
    #define DI(x) (da ? persona(x, &H, NULL) : escena(x, &m_))
    { float dd = DI(p); n = uni(v3(DI(mas(p, v3(e, 0, 0))) - dd, DI(mas(p, v3(0, e, 0))) - dd, DI(mas(p, v3(0, 0, e))) - dd)); }
    float h = fmaxf(0, -p.z), ao = lim(0.35f + 0.65f * DI(mas(p, por(n, 0.35f))) / 0.35f, 0.18f, 1); V lu = uni(men(v3(GANCHO.x, 0, 0.05f), p)); float nl = fmaxf(0, pe(n, lu)), E = 3.4f * claridad(p) * (0.25f + 0.75f * nl) * q->luz;
    if (da) {
        if (mh == CHAQUETA && fminf(lar(men(p, H.mi)), lar(men(p, H.md))) < 0.13f) mh = GUANTE;   // el puño, por dentro de la manopla
        V b = COL[mh]; float ar = 0.85f + 0.4f * (ruido3(p.x * 60, p.y * 60, p.z * 60) - 0.5f), am = expf(-h / 9.0f), fr = powf(1 - fmaxf(0, -pe(n, d)), 3); if (mh == CHAQUETA || mh == PANTALON) b = mix3(b, v3(0.62f, 0.64f, 0.66f), 0.35f * paso(0.25f, 0.9f, n.z + 0.5f * (ruido3(p.x * 14, p.y * 14, p.z * 14) - 0.5f)));   // la nieve pegada en los hombros
        c = por(mul(b, mas(por(v3(1.0f, 0.98f, 0.95f), 2.2f * E), por(v3(0.34f, 0.60f, 0.88f), 0.85f * am * (0.45f + 0.55f * fmaxf(0, n.z)) * q->luz))), ar * ao); c = mas(c, por(v3(0.42f, 0.70f, 0.95f), 0.22f * fr * am * q->luz));
        return mas(c, bruma);
    }
    if (p.z > -0.12f && n.z > 0.25f) {   // la nieve de fuera, a pleno día
        float s = 0.75f + 0.25f * n.z + 0.35f * n.x; return por(v3(0.80f, 0.87f, 0.95f), s * (0.85f + 0.15f * lim((hypotf(p.x - GANCHO.x, p.y) - RA) * 3, 0, 1)));
    }
    float capas = 0.5f + 0.5f * sinf(p.z * 5.5f + 3 * fbm(p.y * 0.4f, p.z * 0.5f, 5, 3)), bur = fbm(p.y * 2.6f + 9, p.z * 2.0f, p.x, 3); V a = mix3(v3(0.55f, 0.76f, 0.88f), v3(0.82f, 0.92f, 0.96f), 0.55f * capas + 0.45f * bur);
    const V amb = ambiente(h);
    if (mat == 1) { float fino = expf(-3.0f * fmaxf(0, hypotf(p.x - GANCHO.x, p.y) - RA)); c = mas(por(mul(a, amb), 1.2f), por(v3(0.45f, 0.74f, 0.95f), (0.16f + 0.60f * fino) * q->luz)); float so = (p.y - q->sombra) / 1.25f, sx = (p.x - GANCHO.x) / 0.42f, gr = fbm(p.x * 1.3f + 3, p.y * 0.8f, 5, 4), sh = 1 - 0.38f * paso(0.1f, 0.7f, so); so *= so; so *= so; sx /= sh; sx *= sx; c = por(c, (0.55f + 0.85f * gr) * (1 - 0.82f * expf(-so - sx * sx))); }   // la tapa, por debajo, deja pasar la luz
    else { c = mul(a, mas(por(v3(0.92f, 0.98f, 1.0f), 1.9f * E), por(amb, (0.55f + 0.45f * fmaxf(0, n.z + 0.4f)) * q->luz))); float br = powf(fmaxf(0, pe(uni(men(lu, d)), n)), 60); c = mas(c, por(v3(0.8f, 0.92f, 1.0f), 0.9f * br * claridad(p) * q->luz)); }
    c = por(c, ao * mezcla(q->fondo, 1, expf(-h / 14))); return mas(c, bruma);
}
static void inicia(void) {}
