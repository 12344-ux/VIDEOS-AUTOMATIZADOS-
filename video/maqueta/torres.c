// Nueva York, 7 de agosto de 1974: las Torres Gemelas (63,4 m de lado, 42 m entre las dos esquinas más cercanas, el borde de la azotea
// a 411 m), el cable y Philippe Petit, a escala. Alrededor, el bajo Manhattan como esquema: el trazado, la plaza, el relleno del Hudson y
// unos pocos edificios conocidos, más o menos en su sitio; los demás, inventados. x va a lo largo del cable (la torre norte, a la
// izquierda; la sur, a la derecha), y hacia la ciudad (el noreste), z hacia arriba. Metros. Se lanza con maqueta.py.
#define CAMPOS(X) \
    X(ox, 0) X(oy, -100) X(oz, 420) X(cx, 0) X(cy, 0) X(cz, 411) X(fov, 40) X(giro, 0) X(expo, 1) \
    X(noche, 0)     /* 0: las siete de la mañana; 1: de noche */ \
    X(solaz, 24)    /* de dónde viene el sol, en grados desde +x hacia +y */ \
    X(solel, 17)    /* y a qué altura */ \
    X(bruma, 1) \
    X(torres, 1)    /* 0: ya no están */ \
    X(luz, 0)       /* 1: en su sitio, dos haces de luz (el homenaje de cada 11 de septiembre) */ \
    X(hombre, 1)    /* 0: no hay nadie en el cable */ \
    X(talla, 1)     /* para que se le vea de lejos */ \
    X(px, 0)        /* dónde está en el cable, de -21 a 21 */ \
    X(mira, -1)     /* hacia dónde va: -1, a la norte; 1, a la sur */ \
    X(rodilla, 0) X(tumbado, 0) X(baile, 0)   /* 0 a 1: la pose, en vez de andar */ \
    X(cable, 1)     /* el acero: 1, tendido; menos, hasta dónde llega desde la sur */ \
    X(grosor, 6)    /* lo menos que mide el cable en pantalla, en píxeles de 1080 */ \
    X(flecha, -1)   /* 0 a 1: el vuelo de la norte a la sur; -1: no hay flecha ni hilo; 2: ya llegó */ \
    X(cuerda, 0)    /* 0 a 1: la cuerda que va detrás del hilo */ \
    X(amigos, 0) X(policias, 0)
#include "base.h"

#define RA 0.70710678f
static const float LADO = 31.7f, CORTE = 1.9f, HT = 411, GAP = 21, ZC = 411.30f;   // medio lado, esquina cortada, borde de la azotea, media separación, cable
static const float CTE[2] = {-45.59f, 45.59f}, CTN[2] = {45.59f, -45.59f}, HAZ[2] = {414.6f, 413.8f};   // las torres en el plano de las calles: (e, n)
static V SOLM, SOL, C_SOL, C_AMB, C_REB; static float NO, TT;
static inline V calle(V p) { return v3((p.x + p.y) * RA, (p.y - p.x) * RA, p.z); }   // del cable al plano de las calles, girado 45°

// ---- El cielo y la bruma ----
static V horizonte(V d) {   // el color del aire a lo lejos, hacia d
    float s = fmaxf(0, pe(d, SOL)), ab = paso(0.02f, -0.75f, d.z);
    V dia = mix3(v3(0.250f, 0.270f, 0.315f), v3(0.92f, 0.50f, 0.26f), 0.90f * powf(s, 4)); dia = mix3(dia, v3(0.070f, 0.098f, 0.142f), ab);
    V noc = mix3(v3(0.060f, 0.058f, 0.072f), v3(0.050f, 0.040f, 0.036f), ab); return mix3(dia, noc, NO);
}
static V cielo(V d, int nubes) {
    float z = fmaxf(d.z, 0), s = fmaxf(0, pe(d, SOL)), k = 1 - powf(1 - z, 4); V h = horizonte(v3(d.x, d.y, 0));
    V dia = mix3(h, v3(0.042f, 0.078f, 0.150f), k); dia = mas(dia, por(v3(1.0f, 0.52f, 0.22f), 0.30f * powf(s, 24) + 1.6f * powf(s, 420)));
    V noc = mix3(h, v3(0.0065f, 0.0100f, 0.0230f), 1 - powf(1 - z, 6));
    if (nubes) {
        if (NO < 0.98f && d.z > 0.012f) { float u = d.x / (d.z + 0.10f), v = d.y / (d.z + 0.10f), f = fbm(u * 0.9f + 5, v * 2.1f + TT * 0.02f, 3, 5), q = paso(0.46f, 0.74f, f) * paso(0.012f, 0.10f, d.z); dia = mix3(dia, mas(v3(0.135f, 0.135f, 0.155f), por(v3(0.62f, 0.32f, 0.15f), 0.25f + 0.75f * powf(s, 3))), 0.62f * q); }
        if (NO > 0.02f) { float a = atan2f(d.x, d.y) * 260, b = asinf(lim(d.z, -1, 1)) * 260; int i = (int)floorf(a), j = (int)floorf(b); float e = azar(i, j, 9); if (e > 0.984f && d.z > 0.05f) { float x = a - i - 0.5f, y = b - j - 0.5f; noc = mas(noc, por(v3(0.8f, 0.88f, 1.0f), 0.55f * (e - 0.984f) / 0.016f * paso(0.05f, 0.4f, d.z) * expf(-(x * x + y * y) * 30))); } }
    }
    return mix3(dia, noc, NO);
}
static float niebla(const Cuadro *q, V o, V d, float t) {   // cuánto tapa la bruma: más espesa abajo
    const float H = 130, D0 = 0.00125f, D1 = 0.00030f; float z0 = expf(-fmaxf(o.z, 0) / H), z1 = expf(-fmaxf(o.z + d.z * t, 0) / H), m = fabsf(d.z) > 1e-3f ? D0 * H * (z0 - z1) / d.z : D0 * z0 * t;
    return 1 - expf(-(m + D1 * t) * q->bruma);
}
static inline V ambiente(V n) { return mas(mix3(C_REB, C_AMB, 0.5f + 0.5f * n.z), por(C_SOL, 0.10f * fmaxf(0, n.x * SOL.x + n.y * SOL.y))); }

// ---- Las cajas: torres, edificios sueltos y el resto de la ciudad en una cuadrícula ----
typedef struct { float x0, x1, y0, y1, z0, z1; } Caja;
typedef struct { int n, par; float alto; Caja c[5]; } Edif;   // par: de qué es la pared
static inline int en_caja(V o, V iv, const Caja *b, float *t, int *eje) {
    float a = (b->x0 - o.x) * iv.x, c = (b->x1 - o.x) * iv.x, t0 = fminf(a, c), t1 = fmaxf(a, c); int k = 0;
    a = (b->y0 - o.y) * iv.y; c = (b->y1 - o.y) * iv.y; float x = fminf(a, c); if (x > t0) { t0 = x; k = 1; } t1 = fminf(t1, fmaxf(a, c));
    a = (b->z0 - o.z) * iv.z; c = (b->z1 - o.z) * iv.z; x = fminf(a, c); if (x > t0) { t0 = x; k = 2; } t1 = fminf(t1, fmaxf(a, c));
    if (t0 > t1 || t0 < 0.002f || t0 >= *t) return 0; *t = t0; *eje = k; return 1;
}
static int losa(float o, float d, float h, float *a, float *b, int k, int *q) {
    if (fabsf(d) < 1e-7f) return fabsf(o) <= h; float i = 1 / d, x = (-h - o) * i, y = (h - o) * i; if (x > y) { float w = x; x = y; y = w; } if (x > *a) { *a = x; *q = k; } if (y < *b) *b = y; return *a < *b;
}
static int en_torre(V o, V d, int k, float alto, float *ta, float *tb, V *n) {   // un prisma de ocho caras: el cuadrado con las esquinas cortadas
    float x = o.x - CTE[k], y = o.y - CTN[k], a = -1e9f, b = 1e9f; int q = -1; const float hd = (2 * LADO - CORTE) * RA;
    if (!losa(x, d.x, LADO, &a, &b, 0, &q) || !losa(y, d.y, LADO, &a, &b, 1, &q) || !losa((x + y) * RA, (d.x + d.y) * RA, hd, &a, &b, 2, &q) || !losa((x - y) * RA, (d.x - d.y) * RA, hd, &a, &b, 3, &q) || !losa(o.z - alto / 2, d.z, alto / 2, &a, &b, 4, &q)) return 0;
    *ta = a; *tb = b; if (n) { V m = q == 0 ? v3(1, 0, 0) : q == 1 ? v3(0, 1, 0) : q == 2 ? v3(RA, RA, 0) : q == 3 ? v3(RA, -RA, 0) : v3(0, 0, 1); *n = pe(m, d) > 0 ? por(m, -1) : m; } return b > 0.002f;
}
enum { LADRILLO, CALIZA, GRIS, BRONCE, VIDRIO, CLARO, NEGRO, CREMA, COBRE, NPAR };
static const float PAR[NPAR][3] = {{.165f, .112f, .090f}, {.36f, .32f, .265f}, {.27f, .265f, .26f}, {.070f, .058f, .049f}, {.10f, .125f, .15f}, {.32f, .265f, .205f}, {.034f, .034f, .037f}, {.50f, .455f, .375f}, {.15f, .245f, .20f}};
// Los que sí son: los tres bajos del conjunto, el One Liberty Plaza, el Bankers Trust, el 90 de West Street, el de la telefónica y el Woolworth.
static const struct { Caja c; int par; } SUELTOS[] = {
    {{-82, 8, 98, 152, 0, 34}, BRONCE}, {{98, 192, 74, 152, 0, 36}, BRONCE}, {{108, 192, -88, -26, 0, 36}, BRONCE}, {{222, 292, -92, -28, 0, 226}, NEGRO}, {{22, 82, -196, -138, 0, 157}, NEGRO},
    {{-66, -22, -190, -146, 0, 84}, CREMA}, {{-60, -28, -184, -152, 84, 98}, COBRE}, {{-64, 4, 184, 246, 0, 88}, LADRILLO}, {{-48, -12, 196, 232, 88, 152}, LADRILLO},
    {{322, 392, 250, 312, 0, 112}, CREMA}, {{344, 372, 266, 294, 112, 200}, CREMA}, {{348, 368, 270, 290, 200, 226}, CREMA}, {{353, 363, 275, 285, 226, 241}, COBRE}};
#define NSU ((int)(sizeof SUELTOS / sizeof SUELTOS[0]))
#define PE_ 46.0f
#define PN_ 38.0f
#define HMAX 262.0f
enum { I0 = -62, J0 = -64, NI = 136, NJ = 168 };
static Edif *CIU;
enum { AGUA, CIUDAD, ARENA, PLAZA, AVENIDA, MUELLE, LEJOS, PARQUE };
static int zona(float e, float n) {
    if (e > -112 && e < 208 && n > -98 && n < 166) return PLAZA;
    float este = n < 0 ? 1150 + 0.9f * n : 1150 + 0.35f * n;
    if (e > -152 && e < este && n > -930) { if (e < -112) return AVENIDA; if (e > 402 && e < 506 && n > 236 && n < 420) return PARQUE; return CIUDAD; }
    if (e > -345 && e <= -152 && n > -620 && n < 330) return ARENA;
    if (e > -330 && e <= -152 && n >= 330) { float f = n / 92; f -= floorf(f); return f < 0.32f ? MUELLE : AGUA; }
    if (e > este + 640 || e < -1700) return LEJOS;
    return AGUA;
}
static void haz_ciudad(void) {
    CIU = calloc((size_t)NI * NJ, sizeof(Edif));
    for (int j = J0; j < J0 + NJ; j++) for (int i = I0; i < I0 + NI; i++) {
        Edif *b = CIU + (long)(j - J0) * NI + (i - I0); float e = (i + 0.5f) * PE_, n = (j + 0.5f) * PN_; int z = zona(e, n); if (z != CIUDAD && z != LEJOS && z != MUELLE) continue;
        #define H(k) azar(i, j, k)
        float x0 = i * PE_ + (i & 1 ? 0.3f : 8), x1 = (i + 1) * PE_ - (i & 1 ? 8 : 0.3f), y0 = j * PN_ + (j & 1 ? 0.3f : 8), y1 = (j + 1) * PN_ - (j & 1 ? 8 : 0.3f);
        if (x1 > -122 && x0 < 216 && y1 > -108 && y0 < 176) continue; if (z == CIUDAD && x0 < -108) continue;
        int choca = 0; for (int k = 0; k < NSU; k++) { const Caja *c = &SUELTOS[k].c; if (x1 > c->x0 - 6 && x0 < c->x1 + 6 && y1 > c->y0 - 6 && y0 < c->y1 + 6) choca = 1; } if (choca) continue;
        if (z == MUELLE) { b->n = 1; b->par = GRIS; b->c[0] = (Caja){x0 - 8, x1 + 8, j * PN_ + 4, (j + 1) * PN_ - 4, 0, 11}; b->alto = 11; continue; }
        float g1 = expf(-(e - 540) * (e - 540) / 95000 - (n + 330) * (n + 330) / 78000), g2 = expf(-(e - 330) * (e - 330) / 45000 - (n - 330) * (n - 330) / 60000), h = 13 + 36 * H(1) * H(1);
        if (z == LEJOS) h = 8 + 18 * H(1) * H(1) + (H(2) > 0.985f ? 60 : 0); else { h += g1 * (H(2) < 0.42f ? 18 + 60 * H(3) : 70 + 125 * H(3)) + g2 * (H(2) > 0.72f ? 30 + 80 * H(3) : 16 * H(3)); if (H(4) < 0.05f) h = 5; }
        if (H(5) < 0.22f && h < 60) { if (H(6) < 0.5f) x1 -= 9 * H(7); else y1 -= 8 * H(7); }
        b->par = h > 95 ? (int)(H(8) * 5.99f) + 1 : H(8) < 0.36f ? LADRILLO : H(8) < 0.56f ? CLARO : H(8) < 0.76f ? CALIZA : H(8) < 0.93f ? GRIS : VIDRIO; if (b->par > NEGRO) b->par = GRIS;
        float w = x1 - x0, l = y1 - y0; Caja *c = b->c; int m = 0;
        if (h > 62 && H(9) < 0.75f) {   // retranqueos, como mandaba la ordenanza
            float a = 0.42f + 0.2f * H(10), d = 0.70f + 0.15f * H(11), s = 0.10f + 0.05f * H(12); c[m++] = (Caja){x0, x1, y0, y1, 0, h * a};
            c[m++] = (Caja){x0 + w * s, x1 - w * s, y0 + l * s, y1 - l * s, h * a, h * d}; c[m++] = (Caja){x0 + w * 2 * s, x1 - w * 2 * s, y0 + l * 2 * s, y1 - l * 2 * s, h * d, h};
            b->alto = h;
        } else {
            c[m++] = (Caja){x0, x1, y0, y1, 0, h}; float u = x0 + w * (0.18f + 0.4f * H(13)), v = y0 + l * (0.18f + 0.4f * H(14)), t = 3 + 3 * H(15), s = 4 + 5 * H(16); c[m++] = (Caja){u, u + s, v, v + s * (0.7f + 0.6f * H(17)), h, h + t};
            u = x0 + w * (0.62f + 0.2f * H(18)); v = y0 + l * (0.60f + 0.2f * H(19)); c[m++] = (Caja){u, u + 3.2f, v, v + 3.2f, h, h + 5.5f}; b->alto = h + 6;
        }
        b->n = m;
    }
}
static int en_ciudad(V o, V d, V iv, float *t, V *n, const Edif **que, int *cual, int pasos) {
    float t0 = 0, tm = *t; if (o.z > HMAX) { if (d.z > -1e-5f) return 0; t0 = (HMAX - o.z) * iv.z; } else if (d.z > 1e-5f) tm = fminf(tm, (HMAX - o.z) * iv.z);
    if (t0 >= tm) return 0; float x = (o.x + d.x * t0) / PE_, y = (o.y + d.y * t0) / PN_; int i = (int)floorf(x), j = (int)floorf(y), si = d.x > 0 ? 1 : -1, sj = d.y > 0 ? 1 : -1;
    float dx = PE_ * fabsf(iv.x), dy = PN_ * fabsf(iv.y), tx = t0 + (d.x > 0 ? i + 1 - x : x - i) * dx, ty = t0 + (d.y > 0 ? j + 1 - y : y - j) * dy, te = t0;
    for (int k = 0; k < pasos; k++) {
        float ts = fminf(tx, ty);
        if (i >= I0 && i < I0 + NI && j >= J0 && j < J0 + NJ) {
            const Edif *b = CIU + (long)(j - J0) * NI + (i - I0);
            if (b->n && fminf(o.z + d.z * te, o.z + d.z * fminf(ts, tm)) < b->alto) {
                int q = 0, e; float r = tm; for (int m = 0; m < b->n; m++) if (en_caja(o, iv, b->c + m, &r, &e)) { q = 1; *cual = m; *n = e == 0 ? v3(d.x > 0 ? -1 : 1, 0, 0) : e == 1 ? v3(0, d.y > 0 ? -1 : 1, 0) : v3(0, 0, d.z > 0 ? -1 : 1); }
                if (q) { *t = r; *que = b; return 1; }
            }
        }
        if (ts > tm) return 0; te = ts; if (tx < ty) { i += si; tx += dx; } else { j += sj; ty += dy; }
    }
    return 0;
}
static inline V inversa(V d) { return v3(1 / (fabsf(d.x) < 1e-7f ? 1e-7f : d.x), 1 / (fabsf(d.y) < 1e-7f ? 1e-7f : d.y), 1 / (fabsf(d.z) < 1e-7f ? 1e-7f : d.z)); }
static float sol_en(V p, V n, int con) {   // 1: le da el sol; 0: está a la sombra
    if (NO > 0.99f || pe(n, SOL) <= 0) return 0; V o = mas(p, por(n, 0.05f)); float a, b; static V iv; iv = v3(0, 0, 0); (void)iv; V i2 = inversa(SOL);
    if (con) for (int k = 0; k < 2; k++) if (en_torre(o, SOL, k, HT, &a, &b, 0) && b > 0.1f) return 0;
    if (o.z > HMAX) return 1; float t = 1e9f; int e; for (int k = 0; k < NSU; k++) if (en_caja(o, i2, &SUELTOS[k].c, &t, &e)) return 0;
    V m; const Edif *q; t = 900; return en_ciudad(o, SOL, i2, &t, &m, &q, &e, 26) ? 0 : 1;
}

// ---- Los materiales. Las rayas finas se promedian con lo que abarca el píxel: así no hacen aguas de lejos. ----
static inline float franja(float s, float f, float P, float w) {   // qué parte de lo que abarca el píxel (f metros) cae en la franja [0, w) de cada periodo P
    float q = w / P, a = (s - f / 2) / P, b = (s + f / 2) / P, fa = floorf(a), fb = floorf(b); return ((fb - fa) * q + fminf(b - fb, q) - fminf(a - fa, q)) / (b - a + 1e-9f);
}
static V VENT = {1.0f, 0.74f, 0.40f};
static V fachada(V p, V n, V d, float t, float pix, int k, float sh) {   // columnas de aluminio cada metro, con el vidrio metido 28 cm: de lado solo se ve metal
    V u = v3(-n.y, n.x, 0); float s = (p.x - CTE[k]) * u.x + (p.y - CTN[k]) * u.y, dn = fmaxf(fabsf(pe(d, n)), 0.02f), du = pe(d, u), fs = 1.7f * pix * t * sqrtf(1 + du * du / dn / dn), fz = 1.7f * pix * t * sqrtf(1 + d.z * d.z / dn / dn), z = p.z;
    V a = v3(0.385f, 0.405f, 0.425f); float oc = 0.30f + 0.62f * paso(-10, 95, z); V fre = mas(por(C_SOL, fmaxf(0, pe(n, SOL)) * sh), por(ambiente(n), oc));
    if (fabsf(n.x) > 0.1f && fabsf(n.y) > 0.1f) return mul(a, fre);   // la esquina cortada
    { float m = 1 - paso(1.2f, 4.5f, fmaxf(fs, fz)); if (m > 0) a = por(a, 1 + m * 0.16f * (azar((int)floorf(s / 3.048f + 100), (int)floorf(z / 10.98f + 0.5f * ((int)floorf(s / 3.048f + 100) & 1)), 31 + k) - 0.5f)); }
    a = por(a, 0.93f + 0.14f * fbm(s * 0.05f, z * 0.02f, 3 + k, 3));
    float P = z < 21 ? 3.048f : 1.016f, wc = z < 21 ? 0.95f : 0.48f, kk = fminf(0.28f * fabsf(du) / dn, P - wc), c1 = franja(s, fs, P, wc), cv = franja(s - wc - (du > 0 ? 0 : kk), fs, P, P - wc - kk), cl = fmaxf(0, 1 - c1 - cv);
    int maq = (z > 23 && z < 31) || (z > 150 && z < 158) || (z > 274 && z < 282) || (z > 396 && z < 404); float cw = z > 404 ? 0 : maq ? 0 : z < 21 ? 1 : franja(z - 0.95f, fz, 3.66f, 2.05f);
    V lado = por(u, du > 0 ? -1 : 1), li = mas(por(C_SOL, fmaxf(0, pe(lado, SOL)) * sh * 0.6f), por(ambiente(lado), oc * 0.62f)), r = men(d, por(n, 2 * pe(d, n))); float fr = 0.06f + 0.94f * powf(1 - dn, 5);
    V vid = mas(v3(0.012f, 0.014f, 0.017f), por(cielo(v3(r.x, r.y, fabsf(r.z)), 0), 0.55f * fr + 0.05f)), ant = por(mul(a, fre), maq ? 0.22f : 0.50f);
    if (NO > 0.01f && !maq && z < 404) {   // alguna oficina encendida
        int pi = (int)floorf(z / 3.66f), gr = (int)floorf((s + 40) / 5.08f); float e = azar(gr, pi * 3 + k, 17 + (int)(3 * n.x + 5 * n.y)), en = e > 0.80f ? 0.35f + 0.65f * (e - 0.80f) / 0.20f : 0, m = paso(2.5f, 7, fmaxf(fs, fz)); vid = mas(vid, por(VENT, 0.85f * NO * mezcla(en, 0.135f, m)));
    }
    V hu = mix3(ant, vid, cw), c = mas(por(mul(a, fre), c1), mas(por(mul(a, li), cl), por(hu, cv)));
    float es = powf(fmaxf(0, pe(r, SOL)), 22); return mas(c, por(C_SOL, 0.16f * es * sh * (c1 + cl)));
}
static V azotea(V p, int k, float sh, float fp) {   // la terraza: hormigón con manchas, juntas y el carril de los limpiacristales
    float x = p.x - CTE[k], y = p.y - CTN[k], b = LADO - fmaxf(fabsf(x), fabsf(y)); V a = v3(0.30f, 0.295f, 0.285f); a = por(a, 0.62f + 0.62f * fbm(p.x * 0.55f, p.y * 0.55f, 2, 5));
    float j = fmaxf(franja(x, fp + 0.04f, 4, 0.05f), franja(y, fp + 0.04f, 4, 0.05f)); a = por(a, 1 - 0.45f * j); if (p.z < HT + 0.5f) { float c = lim(0.5f - (fabsf(b - 1.9f) - 0.10f) / (fp + 0.02f), 0, 1); a = mix3(a, v3(0.10f, 0.09f, 0.085f), 0.8f * c); if (b < 0.45f) a = v3(0.42f, 0.415f, 0.40f); }
    V n = v3(0, 0, 1); return mul(a, mas(por(C_SOL, SOL.z * sh), ambiente(n)));
}
static V pared(V p, V n, V d, float t, float pix, int par, uint32_t id, float sh) {
    V u = v3(-n.y, n.x, 0), a = v3(PAR[par][0], PAR[par][1], PAR[par][2]); float h1 = azar((int)id, 3, 1); a = por(a, 0.75f + 0.5f * h1); if (n.z > 0.5f) return a;
    float dn = fmaxf(fabsf(pe(d, n)), 0.03f), du = pe(d, u), s = p.x * u.x + p.y * u.y, fs = 1.7f * pix * t * sqrtf(1 + du * du / dn / dn), fz = 1.7f * pix * t * sqrtf(1 + d.z * d.z / dn / dn);
    float P = 2.6f + 1.4f * azar((int)id, 4, 1), w = P * (par == VIDRIO || par == NEGRO ? 0.80f : 0.46f), F = 3.6f, v = franja(s, fs, P, w) * franja(p.z - 0.9f, fz, F, par == VIDRIO ? 2.7f : 1.9f), oc = 0.30f + 0.70f * paso(-6, 46, p.z);
    V L = mas(por(C_SOL, fmaxf(0, pe(n, SOL)) * sh), por(ambiente(n), oc)), r = men(d, por(n, 2 * pe(d, n))), vi = mas(v3(0.010f, 0.012f, 0.015f), por(cielo(v3(r.x, r.y, fabsf(r.z)), 0), 0.05f + 0.5f * powf(1 - dn, 5)));
    V c = mul(a, L);
    if (NO > 0.01f) { int pi = (int)floorf(p.z / F), gr = (int)floorf(s / P); float e = azar(gr + (int)id * 13, pi, 21 + (int)(3 * n.x + 5 * n.y)), en = e > 0.84f ? 0.4f + 0.6f * (e - 0.84f) / 0.16f : 0; vi = mas(vi, por(VENT, 0.75f * NO * mezcla(en, 0.10f, paso(2, 6, fmaxf(fs, fz))))); c = mas(c, por(mul(a, v3(1.0f, 0.58f, 0.24f)), 0.55f * NO * expf(-p.z / 9))); }
    return mix3(c, vi, v);
}
// El tráfico: a, a través de la calzada; s, a lo largo. Coches y taxis amarillos de 4,5 m que avanzan; de noche, sus luces.
static V trafico(V c, V L, float a, float s, int id, float medio, float fp) {
    if (fabsf(a) >= medio || fp > 2.2f) return c; const float w = 3.0f, l = 10.5f; int k = (int)floorf((a + medio) / w); float ca = (k + 0.5f) * w - medio; if (ca > medio - 1) return c; int sen = ca > 0 ? 1 : -1;
    float v = sen * (5 + 5 * azar(id, k, 1)), x = s - v * TT, j = floorf(x / l), h = azar(id * 7 + k, (int)j, 5); if (h > 0.36f) return c; float cx = (j + 0.5f + 0.3f * (azar(id, (int)j, 6) - 0.5f)) * l, e = x - cx, f = fmaxf(fp, 0.05f);
    float cu = lim(0.5f - (fabsf(e) - 2.25f) / f, 0, 1) * lim(0.5f - (fabsf(a - ca) - 0.92f) / f, 0, 1), cr = lim(0.5f - (fabsf(e + 0.1f * sen) - 1.55f) / f, 0, 1) * (1 - lim(0.5f - (fabsf(e + 0.25f * sen) - 0.85f) / f, 0, 1)); static const float K[5][3] = {{.80f, .80f, .77f}, {.10f, .13f, .24f}, {.33f, .06f, .05f}, {.045f, .045f, .05f}, {.22f, .27f, .24f}};
    int q = (int)(azar(id, (int)j, 8) * 4.99f); V col = h < 0.17f ? v3(0.74f, 0.40f, 0.03f) : v3(K[q][0], K[q][1], K[q][2]); col = mix3(col, v3(0.02f, 0.025f, 0.03f), cr); c = mix3(c, mul(col, L), cu);
    if (NO > 0.01f) { float d1 = (e - sen * 3.6f) * (e - sen * 3.6f) * 0.25f + (a - ca) * (a - ca) * 0.9f, d2 = (e + sen * 2.4f) * (e + sen * 2.4f) * 2.5f + (a - ca) * (a - ca) * 1.5f; c = mas(c, por(v3(1.0f, 0.86f, 0.62f), 0.9f * NO * expf(-d1))); c = mas(c, por(v3(1.0f, 0.05f, 0.02f), 0.8f * NO * expf(-d2))); }
    return c;
}
static V suelo(V p, V d, float t, float pix, float sh) {
    int z = zona(p.x, p.y); V n = v3(0, 0, 1); float fp = 1.1f * pix * t / fmaxf(fabsf(d.z), 0.06f);
    if (z == AGUA) {   // el Hudson y el East River
        float f = 1 - paso(1.5f, 9, fp), e = 0.6f, a = p.x * 0.10f, b = p.y * 0.16f, h = fbm(a, b, TT * 0.25f, 4), nx = (fbm(a + e * 0.10f, b, TT * 0.25f, 4) - h) * 0.55f * f, ny = (fbm(a, b + e * 0.16f, TT * 0.25f, 4) - h) * 0.55f * f; n = uni(v3(-nx, -ny, 1));
        V r = men(d, por(n, 2 * pe(d, n))); r.z = fabsf(r.z); float fr = 0.03f + 0.97f * powf(1 - fmaxf(0, -pe(d, n)), 5), g = powf(fmaxf(0, pe(uni(r), SOL)), 60);
        return mas(mix3(mix3(v3(0.030f, 0.050f, 0.056f), v3(0.0020f, 0.0035f, 0.0060f), NO), cielo(uni(r), 0), fr), por(C_SOL, 0.5f * g * sh));
    }
    float g = fbm(p.x * 0.35f, p.y * 0.35f, 4, 4); V a; V L = mas(por(C_SOL, SOL.z * sh), por(ambiente(n), z == PLAZA || z == ARENA || z == AVENIDA ? 0.80f : 0.42f)), far = v3(0, 0, 0);
    float calz = 0; V asf = por(v3(0.075f, 0.075f, 0.080f), 0.75f + 0.5f * g);
    if (z == ARENA) { a = mix3(v3(0.36f, 0.29f, 0.20f), v3(0.24f, 0.20f, 0.15f), paso(0.35f, 0.65f, fbm(p.x * 0.03f, p.y * 0.05f, 8, 5))); a = por(a, 0.8f + 0.4f * g); }
    else if (z == PLAZA) {   // la plaza con sus anillos y la esfera de la fuente
        float x = p.x - 54, y = p.y - 54, r = sqrtf(x * x + y * y), q = atan2f(y, x) * 24 / 6.2832f; a = p.x < -14 && p.y < 10 ? v3(0.235f, 0.205f, 0.17f) : v3(0.40f, 0.385f, 0.36f); a = por(a, 0.82f + 0.36f * g);
        if (r < 47) { a = mix3(a, v3(0.52f, 0.505f, 0.475f), 0.7f); a = por(a, 1 - 0.42f * franja(r, fp + 0.3f, 7.8f, 0.8f)); float w = r * 6.2832f / 24; a = por(a, 1 - 0.40f * franja(q * w, fp + 0.3f, w, 0.7f) * paso(8, 12, r)); }
        if (r < 11.5f) a = mix3(v3(0.05f, 0.09f, 0.10f), v3(0.35f, 0.34f, 0.32f), paso(10.4f, 11.0f, r)); if (r < 3.8f) { float h = sqrtf(1 - r * r / 14.5f); V m = v3(x / 3.8f, y / 3.8f, h); return mul(v3(0.55f, 0.36f, 0.12f), mas(por(C_SOL, fmaxf(0, pe(m, SOL)) * 1.3f), por(ambiente(m), 0.9f))); }
        far = por(v3(1.0f, 0.72f, 0.42f), 0.055f);
    } else if (z == PARQUE) { float q = fbm(p.x * 0.11f, p.y * 0.11f, 6, 4); a = mix3(v3(0.10f, 0.17f, 0.05f), v3(0.035f, 0.075f, 0.025f), paso(0.45f, 0.55f, q)); a = por(a, 0.7f + 0.6f * g); }
    else if (z == MUELLE || z == LEJOS) a = por(v3(0.20f, 0.19f, 0.18f), 0.7f + 0.6f * g);
    else if (z == AVENIDA) { a = asf; calz = 1; float x = p.x + 132; a = mix3(a, v3(0.55f, 0.53f, 0.46f), 0.55f * franja(x + 0.1f, fp, 3, 0.16f) * franja(p.y, fp, 9, 4) * (fabsf(x) < 17 ? 1 : 0)); }
    else {
        float x = p.x / PE_ / 2, y = p.y / PN_ / 2; x = (x - floorf(x + 0.5f)) * 2 * PE_; y = (y - floorf(y + 0.5f)) * 2 * PN_; float cx = fabsf(x), cy = fabsf(y), ac = fminf(cx, cy);   // las calles, cada dos celdas
        a = ac < 5.2f ? asf : ac < 8 ? por(v3(0.29f, 0.28f, 0.265f), 0.8f + 0.4f * g) : por(v3(0.20f, 0.19f, 0.175f), 0.6f + 0.8f * g); if (ac < 5.2f) calz = cx < cy ? 2 : 3;
        far = por(v3(1.0f, 0.58f, 0.24f), 0.50f * expf(-ac * ac / 40)); L = por(L, 1);
        V c = mas(mul(a, L), por(far, NO * (0.55f + 0.45f * cosf((cx < cy ? p.y : p.x) * 6.2832f / 26) * (1 - paso(3, 12, fp))))); if (calz == 2) return trafico(c, L, x, p.y, (int)floorf(p.x / PE_ / 2 + 0.5f), 4.6f, fp); if (calz == 3) return trafico(c, L, y, p.x, 500 + (int)floorf(p.y / PN_ / 2 + 0.5f), 4.6f, fp); return c;
    }
    V c = mas(mul(a, L), por(far, NO)); if (calz == 1) { c = mas(c, por(v3(1.0f, 0.58f, 0.24f), 0.06f * NO)); return trafico(c, L, p.x + 132, p.y, 900, 16, fp); } return c;
}
static V mundo(const Cuadro *q, V o, V d, float pix, float tmax, int con, float *prof) {
    float t = tmax; V n = v3(0, 0, 1), iv = inversa(d); int que = 0, k = 0, e = 0, cual = 0; const Edif *b = 0;   // 1 torre, 2 caseta, 3 suelto, 4 ciudad, 5 suelo
    if (con) for (int i = 0; i < 2; i++) {
        float ta, tb; V m; if (en_torre(o, d, i, HT, &ta, &tb, &m) && ta > 0.002f && ta < t) { t = ta; n = m; que = 1; k = i; }
        const float c = 22; Caja z[3] = {{CTE[i] - c, CTE[i] + c, CTN[i] - c, CTN[i] + c, HT, HAZ[i]}, {CTE[i] - 12, CTE[i] + 9, CTN[i] - 14, CTN[i] + 11, HAZ[i], HAZ[i] + 2.6f}, {CTE[i] + 12.5f, CTE[i] + 17, CTN[i] - 6, CTN[i] + 2, HAZ[i], HAZ[i] + 2.4f}};
        for (int j = 0; j < 3; j++) if (en_caja(o, iv, z + j, &t, &e)) { que = 2; k = i; n = e == 0 ? v3(d.x > 0 ? -1 : 1, 0, 0) : e == 1 ? v3(0, d.y > 0 ? -1 : 1, 0) : v3(0, 0, d.z > 0 ? -1 : 1); }
    }
    if (d.z < -1e-5f) { float g = -o.z * iv.z; if (g > 0 && g < t) { t = g; que = 5; n = v3(0, 0, 1); } }
    if (o.z < HMAX || d.z < 0) {
        for (int i = 0; i < NSU; i++) if (en_caja(o, iv, &SUELTOS[i].c, &t, &e)) { que = 3; k = i; n = e == 0 ? v3(d.x > 0 ? -1 : 1, 0, 0) : e == 1 ? v3(0, d.y > 0 ? -1 : 1, 0) : v3(0, 0, d.z > 0 ? -1 : 1); }
        float r = fminf(t, 3400); if (en_ciudad(o, d, iv, &r, &n, &b, &cual, 170)) { t = r; que = 4; }
    }
    V c; *prof = t;
    if (!que) { if (tmax < 1e8f) return v3(0, 0, 0); c = cielo(d, 1); *prof = 1e9f; }
    else {
        V p = mas(o, por(d, t)); float sh = sol_en(p, n, con), fp = pix * t / fmaxf(0.06f, fabsf(pe(d, n)));
        if (que == 1) c = n.z > 0.5f ? azotea(p, k, sh, fp) : fachada(p, n, d, t, pix, k, sh);
        else if (que == 2) { if (n.z > 0.5f) c = azotea(p, k, sh, fp); else { V u = v3(-n.y, n.x, 0); float s = p.x * u.x + p.y * u.y; V a = por(v3(0.090f, 0.098f, 0.108f), 1 - 0.35f * franja(s, 1.6f * fp, 1.2f, 0.12f)); c = mul(a, mas(por(C_SOL, fmaxf(0, pe(n, SOL)) * sh), ambiente(n))); } }
        else if (que == 5) c = suelo(p, d, t, pix, sh);
        else {
            int par = que == 3 ? SUELTOS[k].par : b->par; uint32_t id = que == 3 ? 7000u + k : (uint32_t)(b - CIU); const Caja *cj = que == 3 ? &SUELTOS[k].c : b->c + cual;
            if (n.z > 0.5f) {   // las azoteas: tela asfáltica, grava o cobre, con su peto
                static const float T[5][3] = {{.105f, .10f, .095f}, {.27f, .255f, .235f}, {.17f, .135f, .115f}, {.36f, .345f, .32f}, {.13f, .19f, .16f}}; int w = par == COBRE ? 4 : (int)(azar((int)id, 8, 2) * 4.4f); V a = v3(T[w][0], T[w][1], T[w][2]);
                a = par == COBRE ? v3(PAR[COBRE][0], PAR[COBRE][1], PAR[COBRE][2]) : por(a, 0.65f + 0.7f * fbm(p.x * 0.6f, p.y * 0.6f, 5, 3)); float br = fminf(fminf(p.x - cj->x0, cj->x1 - p.x), fminf(p.y - cj->y0, cj->y1 - p.y)); a = mix3(a, v3(0.42f, 0.40f, 0.36f), 0.65f * lim(0.5f - (br - 0.5f) / (fp + 0.05f), 0, 1));
                c = mul(a, mas(por(C_SOL, SOL.z * sh), por(ambiente(n), 0.62f + 0.38f * paso(10, 60, p.z))));
            } else c = pared(p, n, d, t, pix, que == 4 && cual > 0 && b->alto < 62 ? GRIS : par, id, sh);
        }
        c = mix3(c, horizonte(d), niebla(q, o, d, t));
    }
    if (q->luz > 0) for (int i = 0; i < 2; i++) {   // los haces: brillan según lo que el rayo recorre dentro
        float ta, tb; if (!en_torre(o, d, i, 2600, &ta, &tb, 0)) continue; ta = fmaxf(ta, 0); tb = fminf(tb, *prof); if (tb <= ta) continue; float z = o.z + d.z * (ta + tb) / 2; c = mas(c, por(v3(0.30f, 0.50f, 1.0f), q->luz * 0.0042f * (tb - ta) * expf(-z / 1100) * paso(-60, 120, z)));
    }
    return c;
}

// ---- Las personas ----
#define MAXG 12
static Cuerpo G[MAXG]; static int NGE;
static V dobla(V h, V a, float l1, float l2, V hacia) {   // la rodilla o el codo, entre la cadera h y el tobillo a
    V e = men(a, h); float L = lar(e) + 1e-6f, k = fminf(L, (l1 + l2) * 0.998f); e = por(e, 1 / L); float x = (k * k + l1 * l1 - l2 * l2) / (2 * k), y = sqrtf(fmaxf(l1 * l1 - x * x, 0)); V p = men(hacia, por(e, pe(hacia, e))); return mas(h, mas(por(e, x), por(uni(p), y)));
}
// De pie en p mirando a f. brazos: 0 caídos, 1 en jarras, 2 tira con arco, 3 en alto, 4 tira de la cuerda.
static float TALLA = 1;   // de Petit, sus amigos y la policía en este cuadro
static void de_pie(V p, V f, int tela, int brazos) {
    if (NGE >= MAXG) return; Cuerpo *c = G + NGE++; memset(c, 0, sizeof *c); c->tela = tela; c->ropa = tela == 2 ? 1 : 2; V l = cruz(v3(0, 0, 1), f);
    #define Q(a, b, h) mas(p, por(mas(por(f, a), mas(por(l, b), v3(0, 0, h))), TALLA))
    c->pel = Q(0, 0, 0.95f); c->pec = Q(0.02f, 0, 1.42f); c->cab = Q(0.04f, 0, 1.655f); c->arr = v3(0, 0, 1); c->lado = l; c->ti = Q(0.03f, 0.12f, 0.09f); c->td = Q(-0.03f, -0.12f, 0.09f); c->pi = Q(0.20f, 0.14f, 0.05f); c->pd = Q(0.14f, -0.15f, 0.05f);
    if (brazos == 1) { c->mi = Q(0.05f, 0.20f, 1.03f); c->md = Q(0.05f, -0.20f, 1.03f); } else if (brazos == 2) { c->mi = Q(0.60f, 0.10f, 1.47f); c->md = Q(0.06f, -0.16f, 1.52f); } else if (brazos == 3) { c->mi = Q(0.28f, 0.26f, 1.82f); c->md = Q(0.28f, -0.26f, 1.82f); }
    else if (brazos == 4) { c->pel = Q(-0.12f, 0, 0.82f); c->pec = Q(-0.30f, 0, 1.26f); c->cab = Q(-0.30f, 0, 1.495f); c->ti = Q(0.26f, 0.12f, 0.09f); c->td = Q(-0.30f, -0.12f, 0.09f); c->pi = Q(0.42f, 0.14f, 0.07f); c->pd = Q(-0.13f, -0.15f, 0.05f); c->mi = Q(0.22f, 0.05f, 1.14f); c->md = Q(0.06f, -0.05f, 1.12f); }
    else { c->mi = Q(0.08f, 0.27f, 0.90f); c->md = Q(0.08f, -0.27f, 0.90f); }
    const float T = TALLA; V hi = mas(c->pec, por(l, 0.175f * T)), hd = mas(c->pec, por(l, -0.175f * T)), at = brazos == 1 ? por(f, -0.5f) : v3(0, 0, -1);
    c->ci = dobla(hi, c->mi, 0.29f * T, 0.27f * T, mas(at, por(l, brazos == 1 ? 1.5f : 0.5f))); c->cd = dobla(hd, c->md, 0.29f * T, 0.27f * T, mas(brazos == 2 ? por(f, -1) : at, por(l, brazos == 1 ? -1.5f : -0.5f)));
    c->ri = dobla(mas(c->pel, por(l, 0.09f * T)), c->ti, 0.44f * T, 0.44f * T, f); c->rd = dobla(mas(c->pel, por(l, -0.09f * T)), c->td, 0.44f * T, 0.44f * T, f);
    if (brazos == 2) {   // el arco, tenso, con la cuerda en la mano derecha
        V m = c->mi, a = Q(0.38f, 0.10f, 2.28f), b = Q(0.38f, 0.10f, 0.72f), h = c->md, w = v3(0.30f, 0.17f, 0.08f); const int N = 8; V u = a; for (int i = 1; i <= N; i++) { float k = (float)i / N; V y = mas(mas(por(a, (1 - k) * (1 - k)), por(mas(m, por(men(m, por(mas(a, b), 0.5f)), 1)), 2 * k * (1 - k))), por(b, k * k)); tramo(u, y, 0.035f * T, 3.0f, w, i == 1, i == N); u = y; }
        linea(a, h, 0.004f, 1.2f, v3(0.5f, 0.5f, 0.48f)); linea(h, b, 0.004f, 1.2f, v3(0.5f, 0.5f, 0.48f));
    }
    c->esc = T; ajusta(c);
}
static float z_cable(const Cuadro *q, float x) {   // comba por su peso y, donde está él, por el suyo
    float u = x / GAP, s = 0.30f * fmaxf(0, 1 - u * u), m = q->px / GAP; if (q->hombre > 0) s += 0.26f * fmaxf(0, 1 - m * m) * (x < q->px ? (x + GAP) / (q->px + GAP + 1e-3f) : (GAP - x) / (GAP - q->px + 1e-3f)); return ZC - fmaxf(s, 0);
}
static void petit(const Cuadro *q) {   // Philippe Petit: anda, se arrodilla, se tumba o baila, siempre con la vara de ocho metros
    Cuerpo *c = G + NGE++; memset(c, 0, sizeof *c); c->ropa = 2; c->tela = 0; const float E = q->talla, w1 = q->rodilla, w2 = q->tumbado, w3 = q->baile, w0 = fmaxf(0, 1 - w1 - w2 - w3), S = q->mira;
    V O = v3(q->px, 0, z_cable(q, q->px)); float fa = q->px * S / 0.96f; fa -= floorf(fa); float pa[2]; V pie[2];
    for (int i = 0; i < 2; i++) { float x = fa + 0.5f * i; x -= floorf(x); if (x < 0.5f) pie[i] = v3(0.26f - x * 0.96f, 0, 0.085f); else { float y = (x - 0.5f) * 2, k = y * y * (3 - 2 * y); pie[i] = v3(-0.22f + 0.48f * k, (i ? -1 : 1) * 0.10f * sinf(3.14159f * y), 0.085f + 0.055f * sinf(3.14159f * y)); } pa[i] = x; } (void)pa;
    float bt = TT * 6.2832f * 1.25f, bs = sinf(bt), va = 0.020f * sinf(TT * 2.3f) + 0.012f * sinf(TT * 4.1f);
    #define MZ(a, b, d, e) mas(mas(por(a, w0), por(b, w1)), mas(por(d, w2), por(e, w3)))
    V pel = MZ(v3(0.0f, 0.4f * va, 0.915f), v3(-0.06f, 0, 0.50f), v3(0.02f, 0, 0.135f), v3(-0.02f, 0.06f, 0.94f + 0.03f * fabsf(bs)));
    V pec = MZ(v3(0.055f, 0.8f * va, 1.375f), v3(0.02f, 0.0f, 0.955f), v3(-0.45f, 0, 0.150f), v3(-0.04f, -0.05f, 1.40f + 0.03f * fabsf(bs)));
    V cab = MZ(v3(0.110f, va, 1.605f), v3(0.05f, 0.0f, 1.195f), v3(-0.705f, 0, 0.215f), v3(-0.03f, -0.08f, 1.635f + 0.03f * fabsf(bs)));
    V arr = MZ(v3(0.20f, 0, 1), v3(0.0f, 0, 1), v3(-1, 0, 0.18f), v3(-0.05f, -0.12f, 1));
    V ti = MZ(pie[0], v3(0.30f, 0.0f, 0.085f), v3(0.86f, 0.01f, 0.110f), v3(0.0f, 0, 0.085f)), td = MZ(pie[1], v3(-0.60f, 0.0f, 0.075f), v3(0.45f, -0.03f, 0.115f), v3(0.50f * bs + 0.12f, -0.16f, 0.42f - 0.10f * bs));
    V di = MZ(v3(0.165f, 0.02f, -0.045f), v3(0.165f, 0.02f, -0.045f), v3(0.07f, 0.03f, 0.155f), v3(0.165f, 0.02f, -0.045f)), dd = MZ(v3(0.165f, -0.02f, -0.045f), v3(-0.10f, 0, -0.03f), v3(0.165f, -0.02f, -0.03f), v3(0.14f, -0.02f, -0.09f));
    V vc = MZ(v3(0.30f, 0, 1.00f), v3(0.24f, 0, 0.645f), v3(-0.10f, 0, 0.315f), v3(0.26f, 0, 1.06f)); float gi = w0 * (0.028f * sinf(TT * 1.9f + 1) + 0.016f * sinf(TT * 3.7f)) + w1 * 0.05f + w3 * 0.16f * sinf(bt * 0.5f);
    #define M_(a) mas(O, v3(E * (a).x * S, E * (a).y * S, E * (a).z))
    V dv = v3(0, cosf(gi), sinf(gi)), mi = mas(vc, por(dv, 0.44f)), md = mas(vc, por(dv, -0.44f)); md = mix3(md, v3(0.14f, -0.46f, 1.46f), w1);   // de rodillas, saluda con la derecha
    V f = v3(1, 0, 0), l = v3(0, 1, 0), hi = mas(pec, por(l, 0.175f)), hd = mas(pec, por(l, -0.175f)), ha = MZ(f, f, v3(0.25f, 0, 1), f), ab = MZ(v3(-0.6f, 0, -0.8f), v3(-0.6f, 0, -0.8f), v3(0, 0, -0.5f), v3(-0.6f, 0, -0.8f));
    V ci = dobla(hi, mi, 0.29f, 0.27f, mas(ab, por(l, 0.8f))), cd = dobla(hd, md, 0.29f, 0.27f, mas(ab, por(l, -0.8f))), ri = dobla(mas(pel, por(l, 0.085f)), ti, 0.43f, 0.42f, ha), rd = dobla(mas(pel, por(l, -0.085f)), td, 0.43f, 0.42f, w1 > 0.5f ? v3(0.3f, 0, -1) : ha);
    c->pel = M_(pel); c->pec = M_(pec); c->cab = M_(cab); c->arr = v3(arr.x * S, arr.y * S, arr.z); c->esc = E; c->lado = v3(0, S, 0); c->ti = M_(ti); c->td = M_(td); V x = mas(ti, di); c->pi = M_(x); x = mas(td, dd); c->pd = M_(x); c->mi = M_(mi); c->md = M_(md); c->ci = M_(ci); c->cd = M_(cd); c->ri = M_(ri); c->rd = M_(rd); ajusta(c);
    V a = O; const int N = 14; V col = mas(por(v3(0.62f, 0.60f, 0.56f), 0.35f + 0.65f * (1 - NO)), v3(0.04f, 0.04f, 0.04f));   // la vara, que se comba por las puntas
    for (int i = 0; i <= N; i++) { float s = -4 + 8.0f * i / N; V y = mas(vc, por(dv, s)); y.z -= 0.32f * s * s / 16; y = M_(y); if (i) tramo(a, y, 0.048f * E, 2.6f, col, i == 1, i == N); a = y; }
    punto("hombre", mas(O, v3(0, 0, E * mezcla(0.95f, 0.3f, w2)))); punto("cabeza", c->cab); punto("pies", O);
}
static V vuelo(float f) { return v3(-GAP - 1.6f + (2 * GAP + 3.4f) * f, 0.1f, 412.55f + 9.6f * f * (1 - f) - 1.05f * f); }
static void prepara(Cuadro *q) {
    TT = q->t; NO = lim(q->noche, 0, 1); NGE = 0; float a = q->solaz * 0.0174533f, e = q->solel * 0.0174533f; SOLM = v3(cosf(a) * cosf(e), sinf(a) * cosf(e), sinf(e)); SOL = calle(SOLM);
    C_SOL = mix3(v3(1.72f, 1.14f, 0.71f), v3(0.030f, 0.040f, 0.065f), NO); C_AMB = mix3(v3(0.175f, 0.225f, 0.315f), v3(0.016f, 0.022f, 0.040f), NO); C_REB = mix3(v3(0.088f, 0.090f, 0.102f), v3(0.018f, 0.014f, 0.012f), NO);
    TALLA = q->talla; if (q->hombre > 0) petit(q);
    const V F = v3(1, 0, 0), B = v3(-1, 0, 0);
    if (q->amigos > 0) { int t = q->flecha < 0; de_pie(v3(-22.7f, 0.25f, HT), F, 1, t || q->flecha < 0.04f ? 2 : 4); de_pie(v3(-24.0f, 1.5f, HT), F, 1, 0); de_pie(v3(22.9f, -0.2f, HT), B, 1, q->flecha < 1 ? 3 : 4); de_pie(v3(24.2f, 1.4f, HT), B, 1, 0); }
    if (q->policias > 0) { de_pie(v3(-22.6f, -0.9f, HT), F, 2, 1); de_pie(v3(-23.3f, 1.0f, HT), F, 2, 0); de_pie(v3(22.7f, 0.9f, HT), B, 2, 1); de_pie(v3(23.5f, -1.0f, HT), B, 2, 0); }
    if (q->cable > 0) {   // el cable, del color de la marca
        V c = mix3(v3(1.50f, 0.215f, 0.022f), v3(1.05f, 0.150f, 0.018f), NO); float x0 = GAP + 3.5f - q->cable * (2 * GAP + 7), h = q->hombre > 0 ? lim(q->px, x0, GAP) : 0; const int N = 26; V p = v3(0, 0, 0);
        for (int i = 0; i <= N; i++) { float x = i <= N / 2 ? mezcla(x0, h, i / (N / 2.0f)) : mezcla(h, GAP + 3.5f, (i - N / 2) / (N / 2.0f)); V y = v3(x, 0, z_cable(q, x)); if (i) tramo(p, y, 0.024f, q->grosor, c, i == 1, i == N); p = y; }
        punto("punta", v3(x0, 0, z_cable(q, x0)));
    }
    if (q->flecha >= 0) {
        float f = fminf(q->flecha, 1), ca = paso(1.0f, 1.6f, q->flecha); V p = vuelo(0), hc = v3(0.95f, 0.93f, 0.88f); const int N = 24;
        if (q->cable < 0.99f && q->cuerda < 0.99f) for (int i = 0; i <= N; i++) { float s = mezcla(q->cuerda, f, (float)i / N); V y = vuelo(s), z = v3(y.x, y.y, 411.9f - 2.4f * 4 * s * (1 - s)); y = mix3(y, z, ca); if (i) tramo(p, y, 0.004f, 2.4f, hc, i == 1, i == N); p = y; }
        if (q->cuerda > 0 && q->cable < 0.99f) { V u = v3(0, 0, 0); for (int i = 0; i <= N; i++) { float s = q->cuerda * i / N, x = -GAP - 1.6f + (2 * GAP + 3.4f) * s; V y = v3(x, 0.1f, 411.75f - 1.7f * 4 * s * (1 - s)); if (i) tramo(u, y, 0.016f, 5.5f, v3(0.80f, 0.66f, 0.42f), i == 1, i == N); u = y; } punto("cuerda", u); }
        if (q->flecha < 1) { V y = vuelo(f), z = vuelo(f + 0.004f), k = uni(men(z, y)); linea(men(y, por(k, 1.25f)), y, 0.03f, 5.0f, v3(1.5f, 1.35f, 1.05f)); halo(y, v3(0.75f, 0.55f, 0.30f), 0.28f, 9); }
        punto("flecha", vuelo(f));
    }
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    float tg = 1e9f; int m = 0, cual = 0;
    for (int g = 0; g < NGE; g++) {
        V c = men(G[g].cen, o); float b = pe(c, d), h = pe(c, c) - b * b; if (h > G[g].r * G[g].r || b < -G[g].r) continue;
        float x = fmaxf(0.02f, b - sqrtf(G[g].r * G[g].r - h)), f = b + sqrtf(G[g].r * G[g].r - h); int mm;
        for (int i = 0; i < 72 && x < f && x < tg; i++) { V p = mas(o, por(d, x)); float e = persona(p, G + g, &mm); if (e < 0.0015f + pix * x * 0.35f) { tg = x; cual = g; m = mm; break; } x += e * 0.85f; }
    }
    V oc = calle(o), dc = calle(d); float t; V c = v3(0, 0, 0);
    if (q->torres < 1) c = mundo(q, oc, dc, pix, tg, 0, &t); if (q->torres > 0) { float t2; V c2 = mundo(q, oc, dc, pix, tg, 1, &t2); c = q->torres < 1 ? mix3(c, c2, q->torres) : c2; if (q->torres > 0.5f) t = t2; }
    if (tg >= t - 1e-3f && tg < 1e8f && t < tg - 1e-3f) { *prof = t; return c; }
    if (tg > 1e8f) { *prof = t; return c; }
    if (t < tg - 1e-3f) { *prof = t; return c; }
    // Una persona: el sol, el cielo y un filo de luz.
    *prof = tg; V p = mas(o, por(d, tg)); const Cuerpo *g = G + cual; const float e = 0.004f;
    V n = uni(v3(persona(mas(p, v3(e, 0, 0)), g, 0) - persona(mas(p, v3(-e, 0, 0)), g, 0), persona(mas(p, v3(0, e, 0)), g, 0) - persona(mas(p, v3(0, -e, 0)), g, 0), persona(mas(p, v3(0, 0, e)), g, 0) - persona(mas(p, v3(0, 0, -e)), g, 0)));
    static const float R_[3][NMAT][3] = {{{.135f, .078f, .042f}, {.55f, .35f, .25f}, {.022f, .022f, .026f}, {.020f, .020f, .024f}, {.018f, .016f, .015f}, {.52f, .33f, .23f}, {.020f, .020f, .024f}},   // Petit: de negro, y pelirrojo
                                         {{.10f, .06f, .035f}, {.50f, .32f, .22f}, {.16f, .19f, .24f}, {.07f, .08f, .11f}, {.05f, .04f, .035f}, {.48f, .30f, .21f}, {.05f, .05f, .06f}},   // sus amigos
                                         {{.022f, .034f, .085f}, {.52f, .33f, .23f}, {.026f, .044f, .115f}, {.018f, .028f, .070f}, {.014f, .013f, .013f}, {.50f, .32f, .22f}, {.012f, .012f, .014f}}};   // la policía
    const float *k = R_[g->tela][m]; V a = v3(k[0], k[1], k[2]); float fp = tg * pix;
    if (m >= PIEL && fp < 0.02f && m != PIEL && m != GUANTE) { V q1 = men(p, g->pel); float h = pe(q1, g->eje), x = pe(q1, g->lado), z = pe(q1, g->fre);
        #define AR(h, x, z) (fbm((h) * 24 + 3 * ruido3((x) * 9, (h) * 7, (z) * 9), (x) * 8, (z) * 8, 3))
        float b0 = AR(h, x, z), d1 = AR(h + 0.008f, x, z) - b0, d2 = AR(h, x + 0.008f, z) - b0; n = uni(men(n, por(mas(por(g->eje, d1), por(g->lado, d2)), 1.7f * (1 - paso(0.006f, 0.02f, fp))))); a = por(a, 0.8f + 0.4f * b0); }
    if (m == CASCO && g->ropa == 2 && fp < 0.02f) a = por(a, 0.55f + 0.9f * fbm(p.x * 60, p.y * 60, p.z * 22, 3));   // el pelo
    float oc_ = 1; for (int i = 1; i <= 3; i++) { float s = 0.035f * i; oc_ -= (s - persona(mas(p, por(n, s)), g, 0)) * (i == 1 ? 7 : i == 2 ? 3.5f : 2); } oc_ = lim(oc_, 0.15f, 1);
    float so = fmaxf(0, pe(n, SOLM)); if (so > 0 && NO < 0.99f) { float x = 0.03f; for (int i = 0; i < 14 && x < 0.9f; i++) { float y = persona(mas(p, por(SOLM, x)), g, 0); if (y < 0.004f) { so = 0; break; } x += fmaxf(y, 0.02f); } }
    float bo = powf(1 - fabsf(pe(n, d)), 3); V nc = calle(n); V L = mas(por(C_SOL, so * 1.15f), por(ambiente(nc), oc_ * (0.8f + 0.2f * n.z)));
    V x = mul(a, L); x = mas(x, por(horizonte(dc), bo * oc_ * 0.30f)); x = mas(x, por(C_SOL, 0.10f * bo * oc_ * fmaxf(0, 0.35f + pe(n, SOLM))));
    if (NO > 0) x = mas(x, por(mul(a, mas(por(v3(0.55f, 0.66f, 0.95f), 0.35f + 0.65f * fmaxf(0, 0.6f * n.z - 0.5f * n.y + 0.3f)), por(v3(1.0f, 0.60f, 0.30f), 0.9f * fmaxf(0, -n.z * 0.7f - 0.3f * n.y)))), 0.55f * NO * oc_));   // la luna y el resplandor de la ciudad
    return mix3(x, horizonte(dc), niebla(q, oc, dc, tg) * 0.8f);
}
static void inicia(void) { haz_ciudad(); }
