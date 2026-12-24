// Nueva York, 7 de diciembre de 2007: una torre de cristal negro de 47 pisos, el andamio de los limpiacristales y los 144 metros hasta el callejón, a escala.
// La torre y el callejón son un esquema (la altura y los pisos, los de verdad); la ciudad de alrededor, inventada con el trazado del Upper East Side. x va a lo
// largo de la fachada; y, hacia fuera (el callejón, de 0 a 8 m); z, hacia arriba, desde el suelo. Metros. Se lanza con maqueta.py.
#define CAMPOS(X) \
    X(ox, 0) X(oy, 60) X(oz, 150) X(cx, 0) X(cy, 0) X(cz, 144) X(fov, 40) X(giro, 0) X(expo, 1) \
    X(px, 0) X(py, 0.80) X(pz, 144)   /* el centro del suelo del andamio */ \
    X(ang, 0)       /* cuánto sube la punta derecha, en grados (90: cuelga de la derecha) */ \
    X(vuelta, 0)    /* y cuánto se ha girado de lado */ \
    X(andamio, 1) \
    X(sue1, -1) X(sue2, -1)   /* segundos desde que se soltó cada cable (negativo: aguanta) */ \
    X(resbala, 0)   /* 0 a 1: cuánto se ha escurrido el cable izquierdo por su grapa */ \
    X(alcides, 1)   /* 0: no está; 1: de pie; 2: agachado, agarrado a los mandos; 3: colgado de ellos */ \
    X(edgar, 1)     /* 0: no está; 1: de pie; 2: agachado (entre 1 y 2, a medio camino, los dos) */ \
    X(vel, 0)       /* m/s hacia abajo: lo que se emborrona la fachada */ \
    X(vecinos, 1)   /* 0: sin los edificios de al lado, para ver la torre entera */ \
    X(polvo, 0)     /* 0 a 1: la polvareda del callejón */ \
    X(bruma, 1)
#include "base.h"

#define PISO 3.0638f      /* 144 m entre 47 pisos */
static V SOL, C_SOL, C_AMB, C_REB; static float TT, VEL, BRUMA; static int VECI;

// ---- El cielo de una mañana de invierno, y el aire. ----
static V horiz(V d) { const float s = fmaxf(0, d.x * SOL.x + d.y * SOL.y); return mix3(v3(0.60f, 0.66f, 0.74f), v3(0.98f, 0.84f, 0.66f), 0.75f * s * s); }
static V cielo(V d) {
    const float z = fmaxf(d.z, 0), s = fmaxf(0, pe(d, SOL)); V c = mix3(horiz(d), v3(0.115f, 0.225f, 0.440f), 1 - powf(1 - z, 3.2f));
    if (d.z > 0.02f) { const float u = d.x / (d.z + 0.16f), v = d.y / (d.z + 0.16f), f = fbm(u * 0.55f + 3, v * 1.6f + TT * 0.01f, 2, 5); c = mix3(c, v3(0.93f, 0.90f, 0.88f), 0.42f * paso(0.50f, 0.78f, f) * paso(0.02f, 0.2f, d.z)); }
    return mas(c, por(v3(1.0f, 0.86f, 0.66f), 0.22f * powf(s, 12) + 2.2f * powf(s, 700)));
}
static V aire(V c, V o, V d, float t) {
    const float H = 170; const float z0 = expf(-fmaxf(o.z, 0) / H), z1 = expf(-fmaxf(o.z + d.z * t, 0) / H), m = fabsf(d.z) > 1e-3f ? H * (z0 - z1) / d.z : z0 * t; return mix3(c, horiz(d), (1 - expf(-0.00105f * m * BRUMA)) * 0.96f);
}
static inline V ambiente(V n) { return mas(mix3(C_REB, C_AMB, 0.5f + 0.5f * n.z), por(C_SOL, 0.06f * fmaxf(0, n.x * SOL.x + n.y * SOL.y))); }

// ---- La ciudad: manzanas de 175 x 60 m, avenidas de 25 y calles de 20. ----
typedef struct { float x0, x1, y0, y1, z0, z1; } Caja;
typedef struct { int n, par; float alto; Caja c[4]; } Edif;
enum { LADRILLO, PARDO, CALIZA, BLANCO, GRIS, VIDRIO, NPAR };
static const float PAR[NPAR][3] = {{.205f, .098f, .068f}, {.150f, .098f, .070f}, {.40f, .355f, .285f}, {.47f, .455f, .42f}, {.27f, .265f, .255f}, {.055f, .068f, .080f}};
#define PX_ 25.0f
#define PY_ 20.0f
enum { I0 = -36, NI = 72, J0 = -45, NJ = 90, HMAX = 150 };
static Edif *CIU;
static inline int resto(int a, int b) { const int r = a % b; return r < 0 ? r + b : r; }
static inline int avenida(int i) { return resto(i + 4, 8) == 0; }
static inline int calle_(int j) { return resto(j, 4) == 2; }
// Los de al lado, uno a uno: la torre va aparte.
static const struct { Caja c; int par; } VEC[] = {
    {{-50, -9.5f, 8, 25, 0, 17.0f}, LADRILLO}, {{-9.2f, 13, 8, 27, 0, 20.5f}, PARDO}, {{13.3f, 50, 8, 22, 0, 14.5f}, LADRILLO}, {{-50, -25, -18, -1, 0, 19}, CALIZA}, {{25, 50, -18, -1, 0, 24}, LADRILLO},
    {{-32, -28, 13, 17, 17.0f, 20.2f}, PARDO}, {{2, 6.5f, 15, 20, 20.5f, 23.8f}, LADRILLO}, {{30, 35, 11, 16, 14.5f, 17.4f}, GRIS}, {{-49, -10, 26, 39, 0, 16}, PARDO}, {{-8, 20, 28, 39, 0, 23}, LADRILLO}, {{21, 50, 24, 39, 0, 18}, CALIZA}};
#define NVE ((int)(sizeof VEC / sizeof VEC[0]))
static const float TANQ[][4] = {{-20, 19, 17, 1.0f}, {24, 17, 14.5f, 0.9f}, {-38, 33, 16, 1.0f}, {8, 34, 23, 1.1f}, {66, 10, 24, 1.0f}, {-64, 70, 26, 1.0f}, {40, 68, 30, 1.1f}, {-88, 28, 24, 1.0f}};   // los depósitos de agua de las azoteas: x, y, la azotea, la talla
#define NTA ((int)(sizeof TANQ / sizeof TANQ[0]))
static void haz_ciudad(void) {
    CIU = calloc((size_t)NI * NJ, sizeof(Edif));
    for (int j = J0; j < J0 + NJ; j++) for (int i = I0; i < I0 + NI; i++) {
        if (avenida(i) || calle_(j) || (i >= -2 && i < 2 && j >= -1 && j < 2)) continue; Edif *b = CIU + (long)(j - J0) * NI + (i - I0);
        #define H(k) azar(i, j, k)
        const int esq = avenida(i - 1) || avenida(i + 1); float h = esq ? 26 + 62 * H(1) * H(1) + (H(2) > 0.80f ? 42 * H(3) : 0) : 13 + 9 * H(1) + (H(2) > 0.90f ? 30 + 55 * H(3) : 0); if (H(4) < 0.04f) h = 5;
        const float g = 0.15f + (H(5) < 0.15f ? 2 : 0); const float x0 = i * PX_ + g, x1 = (i + 1) * PX_ - 0.15f, y0 = j * PY_ + (calle_(j - 1) ? 2.5f : 0.1f) + (H(6) < 0.3f ? 3 * H(7) : 0), y1 = (j + 1) * PY_ - (calle_(j + 1) ? 2.5f : 0.1f) - (H(8) < 0.3f ? 3 * H(9) : 0);
        b->par = h > 48 ? (H(10) < 0.30f ? BLANCO : H(10) < 0.55f ? LADRILLO : H(10) < 0.72f ? CALIZA : H(10) < 0.86f ? GRIS : VIDRIO) : (H(10) < 0.44f ? LADRILLO : H(10) < 0.66f ? PARDO : H(10) < 0.84f ? CALIZA : H(10) < 0.93f ? BLANCO : GRIS);
        Caja *c = b->c; int m = 0; const float w = x1 - x0, l = y1 - y0;
        if (h > 62 && H(11) < 0.6f) { c[m++] = (Caja){x0, x1, y0, y1, 0, h * 0.72f}; c[m++] = (Caja){x0 + w * 0.14f, x1 - w * 0.14f, y0 + l * 0.14f, y1 - l * 0.14f, h * 0.72f, h}; b->alto = h; }
        else { c[m++] = (Caja){x0, x1, y0, y1, 0, h}; b->alto = h; }
        { const float u = x0 + w * (0.16f + 0.40f * H(12)), v = y0 + l * (0.16f + 0.40f * H(13)), s = 3 + 3 * H(14), t = 2.4f + 2 * H(15); c[m++] = (Caja){u, u + s, v, v + s * 0.8f, h, h + t}; b->alto = h + t; }
        if (H(16) < 0.5f) { const float u = x0 + w * (0.62f + 0.2f * H(17)), v = y0 + l * (0.55f + 0.25f * H(18)); c[m++] = (Caja){u, u + 2.4f, v, v + 1.8f, h, h + 1.6f}; }
        b->n = m;
    }
}
static inline int en_caja(V o, V iv, const Caja *b, float *t, int *eje) {
    float a = (b->x0 - o.x) * iv.x, c = (b->x1 - o.x) * iv.x, t0 = fminf(a, c), t1 = fmaxf(a, c); int k = 0;
    a = (b->y0 - o.y) * iv.y; c = (b->y1 - o.y) * iv.y; float x = fminf(a, c); if (x > t0) { t0 = x; k = 1; } t1 = fminf(t1, fmaxf(a, c));
    a = (b->z0 - o.z) * iv.z; c = (b->z1 - o.z) * iv.z; x = fminf(a, c); if (x > t0) { t0 = x; k = 2; } t1 = fminf(t1, fmaxf(a, c));
    if (t0 > t1 || t0 < 0.002f || t0 >= *t) return 0; *t = t0; *eje = k; return 1;
}
static inline V inversa(V d) { return v3(1 / (fabsf(d.x) < 1e-7f ? 1e-7f : d.x), 1 / (fabsf(d.y) < 1e-7f ? 1e-7f : d.y), 1 / (fabsf(d.z) < 1e-7f ? 1e-7f : d.z)); }
static inline V cara(int e, V d) { return e == 0 ? v3(d.x > 0 ? -1 : 1, 0, 0) : e == 1 ? v3(0, d.y > 0 ? -1 : 1, 0) : v3(0, 0, d.z > 0 ? -1 : 1); }
static int en_ciudad(V o, V d, V iv, float *t, V *n, int *par, int *id, int pasos) {
    float t0 = 0, tm = *t; if (o.z > HMAX) { if (d.z > -1e-5f) return 0; t0 = (HMAX - o.z) * iv.z; } else if (d.z > 1e-5f) tm = fminf(tm, (HMAX - o.z) * iv.z);
    if (t0 >= tm) return 0; const float x = (o.x + d.x * t0) / PX_, y = (o.y + d.y * t0) / PY_; int i = (int)floorf(x), j = (int)floorf(y); const int si = d.x > 0 ? 1 : -1, sj = d.y > 0 ? 1 : -1;
    const float dx = PX_ * fabsf(iv.x), dy = PY_ * fabsf(iv.y); float tx = t0 + (d.x > 0 ? i + 1 - x : x - i) * dx, ty = t0 + (d.y > 0 ? j + 1 - y : y - j) * dy, te = t0;
    for (int k = 0; k < pasos; k++) {
        const float ts = fminf(tx, ty);
        if (i >= I0 && i < I0 + NI && j >= J0 && j < J0 + NJ) {
            const Edif *b = CIU + (long)(j - J0) * NI + (i - I0);
            if (b->n && (VECI || j < 0 || j > 15 || i < -8 || i > 7) && fminf(o.z + d.z * te, o.z + d.z * fminf(ts, tm)) < b->alto) { int q = 0, e; float r = tm; for (int m = 0; m < b->n; m++) if (en_caja(o, iv, b->c + m, &r, &e)) { q = 1; *n = cara(e, d); } if (q) { *t = r; *par = b->par; *id = (j + 100) * 977 + i + 100; return 1; } }
        }
        if (ts > tm) return 0; te = ts; if (tx < ty) { i += si; tx += dx; } else { j += sj; ty += dy; }
    }
    return 0;
}
static int en_vecinos(V o, V d, V iv, float *t, V *n, int *par, int *id) {
    int s = 0, e; if (!VECI) return 0; for (int k = 0; k < NVE; k++) if (en_caja(o, iv, &VEC[k].c, t, &e)) { s = 1; *n = cara(e, d); *par = VEC[k].par; *id = 5000 + k; } return s;
}
static int en_tanque(V o, V d, float *t, V *n, int *techo) {   // un cilindro de madera sobre cuatro patas (las patas, en la sombra) con su tejado de cono
    int s = 0; for (int k = 0; k < NTA; k++) {
        if (!VECI) continue; const float e = TANQ[k][3], r = 1.9f * e, z0 = TANQ[k][2] + 2.6f * e, z1 = z0 + 3.6f * e, z2 = z1 + 1.5f * e, x = o.x - TANQ[k][0], y = o.y - TANQ[k][1];
        const float a = d.x * d.x + d.y * d.y, b = x * d.x + y * d.y, c = x * x + y * y - r * r, q = b * b - a * c; if (q > 0) { const float u = (-b - sqrtf(q)) / a, z = o.z + d.z * u; if (u > 0.05f && u < *t && z > z0 && z < z1) { *t = u; *n = v3((x + d.x * u) / r, (y + d.y * u) / r, 0); *techo = 0; s = 1; } }
        const float g = 1.08f * r / (z2 - z1), w = z2 - o.z, A = a - g * g * d.z * d.z, B = b + g * g * d.z * w, C = x * x + y * y - g * g * w * w, Q = B * B - A * C; if (Q > 0) { const float u = (-B - sqrtf(Q)) / A, z = o.z + d.z * u; if (u > 0.05f && u < *t && z > z1 && z < z2) { *t = u; *n = uni(v3(x + d.x * u, y + d.y * u, g * g * (z2 - z))); *techo = 1; s = 1; } }
        for (int p = 0; p < 4; p++) { const float px = TANQ[k][0] + (p & 1 ? 1 : -1) * 1.2f * e, py = TANQ[k][1] + (p & 2 ? 1 : -1) * 1.2f * e; const Caja ca = {px - 0.14f, px + 0.14f, py - 0.14f, py + 0.14f, TANQ[k][2], z0}; int ej; if (en_caja(o, inversa(d), &ca, t, &ej)) { *n = cara(ej, d); *techo = 1; s = 1; } }
    }
    return s;
}
static const Caja TORRE = {-21, 21, -18, 0, 0, 146.4f};
static float sol_en(V p, V n) {   // 1: le da el sol
    if (pe(n, SOL) <= 0) return 0; const V o = mas(p, por(n, 0.06f)), iv = inversa(SOL); float t = 1e9f; int e, a, b; V m; if (en_caja(o, iv, &TORRE, &t, &e)) return 0; t = 1e9f; if (en_vecinos(o, SOL, iv, &t, &m, &a, &b)) return 0; t = 1200; return en_ciudad(o, SOL, iv, &t, &m, &a, &b, 40) ? 0 : 1;
}

// ---- El andamio: suelo, rodapié, barandillas, los dos motores con su marco y las cajas de los mandos. En sus ejes: x a lo largo, y a lo ancho, z arriba. ----
static V PO, PX, PY, PZ; static int HAY; static float LA = 2.45f, AN = 0.36f;
static inline V dentro(V p) { const V q = men(p, PO); return v3(pe(q, PX), pe(q, PY), pe(q, PZ)); }
static inline V fuera_(V q) { return mas(PO, mas(por(PX, q.x), mas(por(PY, q.y), por(PZ, q.z)))); }
static inline V giro_(V q) { return mas(por(PX, q.x), mas(por(PY, q.y), por(PZ, q.z))); }
static inline float cajad(V p, float x, float y, float z, float r) { const V q = v3(fabsf(p.x) - x + r, fabsf(p.y) - y + r, fabsf(p.z) - z + r); return lar(v3(fmaxf(q.x, 0), fmaxf(q.y, 0), fmaxf(q.z, 0))) + fminf(fmaxf(q.x, fmaxf(q.y, q.z)), 0) - r; }
static inline float tubo(float a, float b, float r) { return sqrtf(a * a + b * b) - r; }
enum { ALU, SUELO_, MOTOR, MANDO, BOTON, GOMA };
static float andamio(V q, int *m) {
    const float ax = fabsf(q.x), ay = fabsf(q.y); float d, e; *m = SUELO_; d = cajad(v3(q.x, q.y, q.z + 0.03f), LA, AN, 0.030f, 0.008f);
    e = cajad(v3(q.x, ay - AN, q.z - 0.065f), LA, 0.010f, 0.075f, 0.004f); if (e < d) { d = e; *m = ALU; } e = cajad(v3(ax - LA, q.y, q.z - 0.065f), 0.010f, AN, 0.075f, 0.004f); if (e < d) { d = e; *m = ALU; }
    const float zc = q.z - 0.525f; for (int k = 0; k < 2; k++) { const float h = k ? 0.56f : 1.05f; e = fmaxf(tubo(ay - AN, q.z - h, 0.021f), ax - LA); if (e < d) { d = e; *m = ALU; } e = fmaxf(tubo(ax - LA, q.z - h, 0.021f), ay - AN); if (e < d) { d = e; *m = ALU; } }
    { const float s = 1.225f, u = ax - s * lim(floorf(ax / s + 0.5f), 0, 2); e = fmaxf(tubo(u, ay - AN, 0.021f), fabsf(zc) - 0.525f); if (e < d) { d = e; *m = ALU; } }
    e = fmaxf(tubo(ay - 0.26f, q.z + 0.20f, 0.018f), ax - LA + 0.05f); if (e < d) { d = e; *m = ALU; }   // la celosía de debajo
    { const float s = 0.49f, f = q.x / s, u = (f - floorf(f)) * s, zz = -0.20f + 0.17f * fabsf(2 * u / s - 1); e = fmaxf(fmaxf(tubo(ay - 0.26f, (q.z - zz) * 0.82f, 0.012f), ax - LA + 0.05f), fabsf(q.z + 0.115f) - 0.10f); if (e < d) { d = e; *m = ALU; } }
    e = fmaxf(tubo(ax - 2.14f, ay - 0.24f, 0.024f), fabsf(q.z - 0.95f) - 0.95f); if (e < d) { d = e; *m = ALU; } e = fmaxf(tubo(ax - 2.14f, q.z - 1.90f, 0.026f), ay - 0.26f); if (e < d) { d = e; *m = ALU; }   // el marco por el que pasa el cable
    e = cajad(v3(ax - 2.14f, q.y, q.z - 0.62f), 0.105f, 0.13f, 0.20f, 0.03f); if (e < d) { d = e; *m = MOTOR; } e = fmaxf(tubo(ax - 2.14f, q.z - 0.50f, 0.095f), fabsf(q.y - 0.15f) - 0.16f); if (e < d) { d = e; *m = MOTOR; }
    e = cajad(v3(ax - 1.78f, q.y, q.z - 1.00f), 0.115f, 0.085f, 0.15f, 0.018f); if (e < d) { d = e; *m = MANDO; } e = fmaxf(tubo(ax - 1.78f, q.y, 0.036f), fabsf(q.z - 1.165f) - 0.030f); if (e < d) { d = e; *m = BOTON; }
    e = fmaxf(tubo(q.y, q.z - 1.02f, 0.020f), fmaxf(1.88f - ax, ax - 2.05f)); if (e < d) { d = e; *m = GOMA; }
    return d;
}

// ---- Las dos personas: chaqueta, gorro de lana, guantes y vaqueros. Nunca la cara. ----
static Cuerpo G[2]; static int NGE;
static V codo(V h, V a, float l1, float l2, V hacia) { V e = men(a, h); const float L = lar(e) + 1e-6f, k = fminf(L, (l1 + l2) * 0.998f); e = por(e, 1 / L); const float x = (k * k + l1 * l1 - l2 * l2) / (2 * k), y = sqrtf(fmaxf(l1 * l1 - x * x, 0)); const V p = men(hacia, por(e, pe(hacia, e))); return mas(h, mas(por(e, x), por(uni(p), y))); }
static void persona_en(int tela, V pel, V pec, V cab, V arr, V mi, V md, V ti, V td, V F, V L) {   // en los ejes del andamio
    Cuerpo *c = G + NGE++; memset(c, 0, sizeof *c); c->ropa = 4; c->tela = tela; const V f = giro_(F), l = giro_(L); c->pel = fuera_(pel); c->pec = fuera_(pec); c->cab = fuera_(cab); c->arr = giro_(arr); c->mi = fuera_(mi); c->md = fuera_(md); c->ti = fuera_(ti); c->td = fuera_(td);
    const V ar = uni(men(c->pec, c->pel)), at = mas(por(f, -0.4f), por(ar, -1)); c->ci = codo(mas(c->pec, por(l, 0.175f)), c->mi, 0.29f, 0.27f, mas(at, por(l, 0.7f))); c->cd = codo(mas(c->pec, por(l, -0.175f)), c->md, 0.29f, 0.27f, mas(at, por(l, -0.7f)));
    c->ri = codo(mas(c->pel, por(l, 0.09f)), c->ti, 0.44f, 0.44f, f); c->rd = codo(mas(c->pel, por(l, -0.09f)), c->td, 0.44f, 0.44f, f); c->pi = mas(c->ti, mas(por(uni(f), 0.16f), por(PZ, -0.04f))); c->pd = mas(c->td, mas(por(uni(f), 0.16f), por(PZ, -0.04f))); c->lado = l; ajusta(c);
}
// De cara a sus mandos, cada uno en su punta (s: 1, la de Alcides; -1, la de Edgar), de pie (u = 0), agachado y agarrado a ellos (u = 1) o a medio camino.
static void ante_los_mandos(int tela, float s, float u) {
    u = lim(u, 0, 1);
#define P_(x1, y1, z1, x2, y2, z2) v3(s * ((x1) + ((x2) - (x1)) * u), s * ((y1) + ((y2) - (y1)) * u), (z1) + ((z2) - (z1)) * u)
    persona_en(tela, P_(1.22f, 0, 0.95f, 1.06f, 0, 0.42f), P_(1.27f, 0, 1.42f, 1.37f, 0, 0.78f), P_(1.33f, 0, 1.655f, 1.52f, 0, 0.95f), uni(P_(0.25f, 0, 1, 0.75f, 0, 0.7f)), P_(1.66f, 0.13f, 1.12f, 1.70f, 0.15f, 1.06f),
               P_(1.66f, -0.13f, 1.12f, 1.70f, -0.15f, 1.06f), P_(1.22f, 0.12f, 0.09f, 1.16f, 0.15f, 0.09f), P_(1.18f, -0.12f, 0.09f, 1.02f, -0.15f, 0.09f), v3(s, 0, 0), v3(0, s, 0));
#undef P_
}
static void pon_gente(const Cuadro *q) {
    NGE = 0; if (!HAY) return; const V Z = v3(0, 0, 1); const int a = (int)(q->alcides + 0.5f);
    if (a == 1 || a == 2) ante_los_mandos(0, 1, q->alcides - 1);
    if (a == 3) { const V F = v3(0.25f, 0, -1), L = v3(0, 1, 0); persona_en(0, v3(0.72f, 0, 0.72f), v3(1.18f, 0, 0.80f), v3(1.43f, 0, 0.84f), uni(v3(1, 0, 0.05f)), v3(1.68f, 0.14f, 0.98f), v3(1.68f, -0.14f, 0.98f), v3(0.02f, 0.13f, 0.44f), v3(0.24f, -0.13f, 0.16f), F, L); }   // colgado: el andamio, de punta
    if (q->edgar > 0.5f) ante_los_mandos(1, -1, q->edgar - 1);
    (void)Z;
}
typedef struct { float t; V n; int que, mat, cual; } Toque;   // que: 1 el andamio, 2 una persona
static float PIX;
static int da_andamio(V o, V d, float tm, Toque *h) {   // el rayo, dentro de la caja que lo contiene todo
    if (!HAY) return 0; const V a = v3(pe(men(o, PO), PX), pe(men(o, PO), PY), pe(men(o, PO), PZ)), b = v3(pe(d, PX), pe(d, PY), pe(d, PZ)), iv = inversa(b); static const Caja C = {-2.60f, 2.60f, -0.75f, 0.75f, -0.35f, 2.05f};
    float x0 = (C.x0 - a.x) * iv.x, x1 = (C.x1 - a.x) * iv.x, t0 = fminf(x0, x1), t1 = fmaxf(x0, x1); x0 = (C.y0 - a.y) * iv.y; x1 = (C.y1 - a.y) * iv.y; t0 = fmaxf(t0, fminf(x0, x1)); t1 = fminf(t1, fmaxf(x0, x1)); x0 = (C.z0 - a.z) * iv.z; x1 = (C.z1 - a.z) * iv.z; t0 = fmaxf(t0, fminf(x0, x1)); t1 = fminf(t1, fmaxf(x0, x1));
    t0 = fmaxf(t0, 0.02f); t1 = fminf(t1, tm); if (t0 >= t1) return 0; float t = t0;
    for (int s = 0; s < 190 && t < t1; s++) {
        const V p = mas(o, por(d, t)); int m, k = 0, c = -1; float e = andamio(dentro(p), &m); for (int i = 0; i < NGE; i++) { const float w = lar(men(p, G[i].cen)) - G[i].r; if (w > e) continue; if (w > 0.35f) { if (w < e) e = w; continue; } int z; const float f = persona(p, G + i, &z); if (f < e) { e = f; c = i; k = z; } }
        const float tol = fmaxf(0.0012f, 0.35f * PIX * t);
        if (e < tol) { const float x = fmaxf(0.0025f, 0.5f * PIX * t); V n; int z; h->t = t; if (c >= 0) { const Cuerpo *g = G + c; const float w = persona(p, g, 0); n = uni(v3(persona(v3(p.x + x, p.y, p.z), g, 0) - w, persona(v3(p.x, p.y + x, p.z), g, 0) - w, persona(v3(p.x, p.y, p.z + x), g, 0) - w)); h->que = 2; h->mat = k; h->cual = c; }
            else { const V u = dentro(p); const float w = andamio(u, &z); n = giro_(uni(v3(andamio(v3(u.x + x, u.y, u.z), &z) - w, andamio(v3(u.x, u.y + x, u.z), &z) - w, andamio(v3(u.x, u.y, u.z + x), &z) - w))); h->que = 1; h->mat = m; h->cual = 0; } h->n = n; return 1; }
        t += fmaxf(e * 0.93f, tol);
    }
    return 0;
}

// ---- Los materiales. Las rayas finas se promedian con lo que abarca el píxel, y con lo que corre la fachada mientras el obturador está abierto. ----
static inline float franja(float s, float f, float P, float w) { const float q = w / P, a = (s - f / 2) / P, b = (s + f / 2) / P, fa = floorf(a), fb = floorf(b); return ((fb - fa) * q + fminf(b - fb, q) - fminf(a - fa, q)) / (b - a + 1e-9f); }
static V pared(V p, V n, V d, float t, float pix, int par, int id, float sh) {
    V a = v3(PAR[par][0], PAR[par][1], PAR[par][2]); a = por(a, 0.72f + 0.55f * azar(id, 3, 1)); const V L = mas(por(C_SOL, fmaxf(0, pe(n, SOL)) * sh), por(ambiente(n), 0.42f + 0.58f * paso(-4, 40, p.z)));
    if (n.z > 0.5f) { V g = mix3(v3(0.27f, 0.265f, 0.26f), v3(0.075f, 0.072f, 0.070f), azar(id, 9, 1)); g = por(g, 0.62f + 0.7f * fbm(p.x * 0.35f, p.y * 0.35f, 2 + id, 4)); return mul(g, L); }   // la azotea: grava o tela asfáltica
    const V u = v3(-n.y, n.x, 0); const float dn = fmaxf(fabsf(pe(d, n)), 0.03f), du = pe(d, u), s = p.x * u.x + p.y * u.y, fs = 1.7f * pix * t * sqrtf(1 + du * du / dn / dn), fz = 1.7f * pix * t * sqrtf(1 + d.z * d.z / dn / dn) + VEL / 45;
    const float P = 2.5f + 1.1f * azar(id, 4, 1), w = P * (par == VIDRIO ? 0.86f : 0.42f), F = 3.2f, v = franja(s, fs, P, w) * franja(p.z - 0.9f, fz, F, par == VIDRIO ? 2.5f : 1.7f), m = franja(s + 0.09f, fs, P, w + 0.18f) * franja(p.z - 0.78f, fz, F, (par == VIDRIO ? 2.5f : 1.7f) + 0.22f);
    a = por(a, 0.86f + 0.28f * fbm(s * 0.22f, p.z * 0.10f, id, 4)); if (par < CALIZA && fz < 0.10f) a = por(a, 0.86f + 0.22f * azar((int)floorf(s / 0.21f + 0.5f * ((int)floorf(p.z / 0.075f) & 1)), (int)floorf(p.z / 0.075f), 5));
    const V r = men(d, por(n, 2 * pe(d, n))); V vi = mas(v3(0.012f, 0.013f, 0.015f), por(cielo(v3(r.x, r.y, fabsf(r.z))), 0.05f + 0.55f * powf(1 - dn, 5))); const int gi = (int)floorf(s / P), gz = (int)floorf(p.z / F); if (azar(gi + id, gz, 7) > 0.55f) vi = mix3(vi, mul(v3(0.42f, 0.39f, 0.34f), por(L, 0.6f)), 0.55f * paso(0.9f + 1.7f * azar(gi + id, gz, 8), 2.7f, p.z - gz * F + 0.2f));   // persianas
    V c = mul(a, L); c = mix3(c, mul(v3(0.40f, 0.38f, 0.35f), L), 0.75f * fmaxf(0, m - v)); return mix3(c, vi, v);
}
static V lejos_(V o, V d, int prof);
static V cristal(V p, V n, V d, float t, float pix, float sh, int refleja) {   // la fachada: montantes negros cada metro y medio, una banda opaca por piso y el vidrio ahumado, que refleja la ciudad
    const V u = v3(-n.y, n.x, 0); const float dn = fmaxf(fabsf(pe(d, n)), 0.02f), du = pe(d, u), s = p.x * u.x + p.y * u.y + 100, fs = 1.5f * pix * t * sqrtf(1 + du * du / dn / dn), fz = 1.5f * pix * t * sqrtf(1 + d.z * d.z / dn / dn) + VEL / 42, P = 1.55f, z = p.z;
    const float mo = franja(s, fs, P, 0.075f), ba = franja(z, fz, PISO, 0.92f), ju = fmaxf(franja(z - 0.90f, fz, PISO, 0.055f), franja(z + 0.03f, fz, PISO, 0.055f)); const int gi = (int)floorf(s / P / 2), gz = (int)floorf(z / PISO); const float lejos = paso(0.8f, 3.5f, fmaxf(fs, fz));
    const V L = mas(por(C_SOL, fmaxf(0, pe(n, SOL)) * sh), por(ambiente(n), 0.40f + 0.60f * paso(-6, 60, z)));
    V r = men(d, por(n, 2 * pe(d, n))); r = uni(mas(r, por(v3(azar((int)floorf(s / P), gz, 3) - 0.5f, azar((int)floorf(s / P), gz, 4) - 0.5f, azar((int)floorf(s / P), gz, 5) - 0.5f), 0.010f * (1 - lejos))));   // cada vidrio, con su pequeño desvío
    const float fr = 0.155f + 0.80f * powf(1 - dn, 5); const V re = refleja ? lejos_(mas(p, por(n, 0.02f)), r, 0) : mix3(cielo(v3(r.x, r.y, fabsf(r.z) + 0.02f)), v3(0.13f, 0.12f, 0.115f), 0.5f * paso(0.25f, -0.05f, r.z) + 0.25f * paso(60, 0, z));
    V den = v3(0.013f, 0.014f, 0.015f); { const float e = azar(gi, gz, 11), h = z / PISO - gz; if (e > 0.62f) den = mix3(den, mul(v3(0.40f, 0.36f, 0.30f), por(L, 0.32f)), (1 - 0.8f * lejos) * 0.8f * paso(0.30f + 0.55f * azar(gi, gz, 12), 0.96f, h + 0.18f)); if (azar(gi, gz, 13) > 0.93f) den = mas(den, por(v3(0.30f, 0.19f, 0.09f), 0.8f * (1 - 0.7f * lejos))); }   // cortinas y alguna lámpara
    const V vid = mas(den, mul(v3(0.86f, 0.90f, 0.95f), por(re, fr))), opa = mas(mul(v3(0.026f, 0.025f, 0.025f), L), por(re, 0.6f * fr)), met = mas(mul(v3(0.060f, 0.056f, 0.052f), L), por(cielo(v3(r.x, r.y, fabsf(r.z))), 0.05f)); V c = mix3(vid, opa, ba); c = mix3(c, met, fmaxf(mo, ju)); return mas(c, por(C_SOL, 0.35f * powf(fmaxf(0, pe(r, SOL)), 60) * sh));
}
static V trafico(V c, V L, float a, float s, int id, float medio, float fp) {   // coches y taxis amarillos: a, a través de la calzada; s, a lo largo
    if (fabsf(a) >= medio || fp > 2.2f) return c; const float w = 3.0f, l = 9.5f; const int k = (int)floorf((a + medio) / w); const float ca = (k + 0.5f) * w - medio; if (ca > medio - 1) return c; const int sen = id & 1 ? 1 : -1; const float v = sen * (4 + 4 * azar(id, k, 1)), x = s - v * TT, j = floorf(x / l), h = azar(id * 7 + k, (int)j, 5); if (h > 0.55f) return c;
    const float cx = (j + 0.5f + 0.3f * (azar(id, (int)j, 6) - 0.5f)) * l, e = x - cx, f = fmaxf(fp, 0.05f), cu = lim(0.5f - (fabsf(e) - 2.25f) / f, 0, 1) * lim(0.5f - (fabsf(a - ca) - 0.92f) / f, 0, 1), cr = lim(0.5f - (fabsf(e + 0.1f * sen) - 1.55f) / f, 0, 1) * (1 - lim(0.5f - (fabsf(e + 0.25f * sen) - 0.85f) / f, 0, 1));
    static const float K[5][3] = {{.62f, .62f, .60f}, {.05f, .05f, .055f}, {.10f, .10f, .11f}, {.30f, .31f, .33f}, {.06f, .09f, .17f}}; const int q = (int)(azar(id, (int)j, 8) * 4.99f); V col = h < 0.24f ? v3(0.86f, 0.52f, 0.03f) : v3(K[q][0], K[q][1], K[q][2]); col = mix3(col, v3(0.02f, 0.025f, 0.03f), cr); return mix3(c, mul(col, L), cu);
}
static V suelo(V p, V d, float t, float pix, float sh) {
    const V n = v3(0, 0, 1); const float fp = 1.1f * pix * t / fmaxf(fabsf(d.z), 0.06f); const int i = (int)floorf(p.x / PX_), j = (int)floorf(p.y / PY_); const float g = fbm(p.x * 0.5f, p.y * 0.5f, 3, 5), al = p.y > -0.2f && p.y < 8.2f && fabsf(p.x) < 50 ? 1 : 0;
    const V L = mas(por(C_SOL, SOL.z * sh), por(ambiente(n), al ? 0.42f : 0.72f)); V c = por(v3(0.235f, 0.230f, 0.222f), 0.75f + 0.5f * g);   // acera
    if (!VECI && fabsf(p.x) < 50 && p.y > 8.2f && p.y < 40) {   // sin los vecinos: su planta, más oscura y con el borde marcado, como en el plano de un arquitecto
        for (int k = 0; k < NVE; k++) { const Caja *b = &VEC[k].c; if (b->z0 > 0 || p.x < b->x0 || p.x > b->x1 || p.y < b->y0 || p.y > b->y1) continue; const float e = fminf(fminf(p.x - b->x0, b->x1 - p.x), fminf(p.y - b->y0, b->y1 - p.y)); c = mix3(por(c, 0.50f), v3(0.42f, 0.40f, 0.36f), lim(0.5f - (e - 0.35f) / fmaxf(fp, 0.05f), 0, 1)); break; }
    }
    if (al) {   // el callejón: hormigón viejo con sus losas, grietas, manchas y charcos helados
        c = por(v3(0.215f, 0.205f, 0.195f), 0.55f + 0.9f * g); const float ju = fmaxf(franja(p.x + 100, fp + 0.02f, 3.6f, 0.05f), franja(p.y, fp + 0.02f, 4.0f, 0.05f)); c = por(c, 1 - 0.55f * ju); const float gr = fabsf(fbm(p.x * 0.7f + 9, p.y * 0.7f, 1, 4) - 0.5f); c = por(c, 1 - 0.55f * paso(0.012f, 0.0f, gr) * paso(0.3f, 0.05f, fp)); c = por(c, 1 - 0.45f * paso(0.58f, 0.75f, fbm(p.x * 0.9f, p.y * 0.9f, 21, 4)));
        const float ch = paso(0.655f, 0.69f, fbm(p.x * 0.28f + 4, p.y * 0.42f, 8, 3)); if (ch > 0) { const V r = v3(d.x, d.y, fabsf(d.z)); c = mix3(mul(c, L), por(mix3(cielo(r), v3(0.45f, 0.47f, 0.50f), 0.6f), 0.10f + 0.35f * powf(1 - fabsf(d.z), 3)), 0.8f * ch); return c; }
        if (hypotf(p.x - 3.4f, p.y - 4.1f) < 0.42f) c = por(c, 0.35f + 0.25f * franja(p.x, 0.03f, 0.12f, 0.06f)); return mul(c, L);
    }
    if (avenida(i)) { const float a = p.x - (i + 0.5f) * PX_; if (fabsf(a) < 9.5f) { c = por(v3(0.105f, 0.106f, 0.110f), 0.8f + 0.4f * g); if (fp < 1.5f) { const float l = franja(a + 9.6f, fp, 3.2f, 0.14f) * (franja(p.y, fp, 9, 3)); c = mix3(c, v3(0.62f, 0.60f, 0.56f), 0.6f * l); } return trafico(mul(c, L), L, a, p.y, 40 + i, 9, fp); } }
    else if (calle_(j)) { const float a = p.y - (j + 0.5f) * PY_; if (fabsf(a) < 5.2f) { c = por(v3(0.110f, 0.110f, 0.114f), 0.8f + 0.4f * g); return trafico(mul(c, L), L, a, p.x, 90 + j, 4.6f, fp); } }
    return mul(c, L);
}
static V fondo_(V o, V d, float *tt, int refleja) {   // la ciudad sin el andamio
    const V iv = inversa(d); float t = d.z < -1e-5f ? -o.z / d.z : 1e9f; int que = d.z < -1e-5f ? 1 : 0, e, par = 0, id = 0, te = 0; V n = v3(0, 0, 1), m = n; if (t > 2600) { t = 1e9f; que = 0; } const float pix = PIX;
    if (en_caja(o, iv, &TORRE, &t, &e)) { que = 2; n = cara(e, d); } if (en_vecinos(o, d, iv, &t, &m, &par, &id)) { que = 3; n = m; } if (en_ciudad(o, d, iv, &t, &m, &par, &id, 90)) { que = 3; n = m; } if (en_tanque(o, d, &t, &m, &te)) { que = 4; n = m; }
    *tt = t; if (!que) return cielo(d); const V p = mas(o, por(d, t)); const float sh = sol_en(p, n); V c;
    if (que == 1) c = suelo(p, d, t, pix, sh);
    else if (que == 2) {
        if (n.z > 0.5f) { const float b = fminf(21 - fabsf(p.x), fminf(-p.y, p.y + 18)); c = mul(por(b < 0.45f ? v3(0.30f, 0.29f, 0.28f) : v3(0.20f, 0.195f, 0.19f), 0.6f + 0.7f * fbm(p.x * 0.6f, p.y * 0.6f, 4, 5)), mas(por(C_SOL, SOL.z * sh), ambiente(n))); if (b >= 0.45f) c = por(c, 0.70f); }
        else c = cristal(p, n, d, t, pix, sh, refleja && fabsf(n.y) > 0.5f);
    }
    else if (que == 4) { const V L = mas(por(C_SOL, fmaxf(0, pe(n, SOL)) * sh), ambiente(n)); c = mul(te ? v3(0.085f, 0.075f, 0.068f) : por(v3(0.230f, 0.160f, 0.105f), 0.7f + 0.6f * azar((int)floorf(atan2f(n.x, n.y) * 12), 1, 3)), L); }
    else c = pared(p, n, d, t, pix, par, id, sh);
    return aire(c, o, d, t);
}
static V lejos_(V o, V d, int prof) { (void)prof; float t; return fondo_(o, d, &t, 0); }

static float sombra_(V p, V n) {   // la del andamio y su gente
    float r = 1, t = 0.04f; const V o = mas(p, por(n, 0.012f)); for (int i = 0; i < 26 && t < 3; i++) { const V s = mas(o, por(SOL, t)); int m; float h = andamio(dentro(s), &m); for (int k = 0; k < NGE; k++) { const float w = lar(men(s, G[k].cen)) - G[k].r; if (w < h) h = w > 0.3f ? w : fminf(h, persona(s, G + k, 0)); } if (h < 0.002f) return 0; r = fminf(r, 14 * h / t); t += lim(h, 0.02f, 0.4f); } return lim(r, 0, 1);
}
static V de_andamio(const Toque *h, V p, V d) {
    V n = h->n, a, u = dentro(p); float es = 0.05f, gl = 24;
    if (h->que == 2) {   // la ropa: la chaqueta azul de trabajo, vaqueros, botas, guantes y gorro de lana
        switch (h->mat) { case CASCO: a = h->cual ? v3(0.075f, 0.075f, 0.080f) : v3(0.150f, 0.035f, 0.028f); a = por(a, 0.85f + 0.3f * ruido3(p.x * 120, p.y * 120, p.z * 60)); es = 0; break; case PIEL: a = v3(0.32f, 0.19f, 0.125f); break;
            case CHAQUETA: a = h->cual ? v3(0.105f, 0.120f, 0.130f) : v3(0.040f, 0.085f, 0.185f); a = por(a, 0.80f + 0.45f * ruido3(p.x * 14, p.y * 14, p.z * 20)); break; case PANTALON: a = v3(0.075f, 0.095f, 0.140f); a = por(a, 0.80f + 0.45f * ruido3(p.x * 18, p.y * 18, p.z * 10)); break;
            case GUANTE: a = v3(0.42f, 0.30f, 0.13f); break; case ARNES: a = v3(0.060f, 0.055f, 0.050f); break; default: a = v3(0.115f, 0.075f, 0.045f); }
    } else switch (h->mat) {
        case SUELO_: { const float x = u.x / 0.055f, y = u.y / 0.055f; const int k = ((int)floorf(x) + (int)floorf(y)) & 1; const float fx = x - floorf(x) - 0.5f, fy = y - floorf(y) - 0.5f, l = k ? fabsf(fx + fy) : fabsf(fx - fy); a = por(v3(0.46f, 0.47f, 0.48f), (0.80f + 0.35f * paso(0.22f, 0.12f, l)) * (0.75f + 0.5f * fbm(u.x * 3, u.y * 3, 1, 3))); es = 0.25f; break; }
        case MOTOR: a = v3(0.085f, 0.090f, 0.098f); es = 0.15f; break; case MANDO: a = fabsf(u.z - 1.0f) < 0.05f && fabsf(u.y) > 0.07f ? v3(0.05f, 0.05f, 0.05f) : v3(0.80f, 0.47f, 0.03f); es = 0.10f; break; case BOTON: a = v3(0.62f, 0.035f, 0.025f); es = 0.2f; break; case GOMA: a = v3(0.02f, 0.02f, 0.02f); break;
        default: a = v3(0.50f, 0.51f, 0.53f); es = 0.30f; gl = 40; }
    const float c = pe(n, SOL), sh = c > 0 ? sol_en(p, n) * sombra_(p, n) : 0; int m; float oc = 1; { const V s = mas(u, por(v3(pe(n, PX), pe(n, PY), pe(n, PZ)), 0.10f)); oc = 0.35f + 0.65f * lim(andamio(s, &m) / 0.10f, 0, 1); }
    const V r = men(d, por(n, 2 * pe(d, n))); V k = mul(a, mas(por(C_SOL, fmaxf(0, c) * sh), por(ambiente(n), oc))); const float f = es * (0.25f + 0.75f * powf(1 - fabsf(pe(d, n)), 4)); return mas(k, mas(por(cielo(v3(r.x, r.y, fabsf(r.z))), f * oc), por(C_SOL, es * 1.6f * powf(fmaxf(0, pe(r, SOL)), gl) * sh)));
}

// ---- Los cables, sus vigas en la azotea y las grapas que los sujetan. ----
static void inicia(void) { haz_ciudad(); }
static void cable(const Cuadro *q, float x, float suelto, int k) {   // aguanta: recto, de su viga al motor. Suelto: se viene detrás, haciendo eses.
    const V m = fuera_(v3(x, 0, 0.82f)), an = v3(x, 0.80f, 147.32f), ac = v3(0.50f, 0.51f, 0.53f); const float an_ = 0.013f, mi = 1.7f;
    if (suelto < 0) { if (HAY) linea(m, an, an_, mi, ac); return; }
    if (!HAY) return; V a = m; const V ar = uni(mas(PZ, v3(0, 0, 0.8f))); const float L = 3.3f; for (int i = 1; i <= 26; i++) { const float s = i / 26.0f, w = s * s * 0.55f; const V b = mas(m, mas(por(mix3(PZ, uni(mas(ar, v3(0, 0, 0.6f + 0.1f * q->vel))), paso(0, 0.5f, s)), s * L), v3(w * sinf(9 * s + 7 * suelto + 2 * k), 0.15f * s + 0.8f * w * cosf(7 * s + 8 * suelto + k), 0))); tramo(a, b, an_, mi, ac, i == 1, i == 26); a = b; }
}
static void prepara(Cuadro *q) {
    TT = q->t; VEL = fabsf(q->vel); BRUMA = q->bruma; VECI = q->vecinos > 0.5f; HAY = q->andamio > 0.5f; PIX = 2 * TH / ANCHO; SOL = uni(v3(0.80f, 0.34f, 0.46f)); C_SOL = v3(1.42f, 1.22f, 0.96f); C_AMB = v3(0.250f, 0.300f, 0.385f); C_REB = v3(0.120f, 0.115f, 0.110f);
    const float a = q->ang * 0.0174533f, b = q->vuelta * 0.0174533f; PX = v3(cosf(a) * cosf(b), cosf(a) * sinf(b), sinf(a)); PY = v3(-sinf(b), cosf(b), 0); PZ = cruz(PX, PY); PO = v3(q->px, q->py, q->pz); pon_gente(q);
    for (int k = 0; k < 2; k++) { const float x = k ? 2.14f : -2.14f, s = k ? q->sue2 : q->sue1; const V vi = v3(0.62f, 0.40f, 0.05f), y0 = v3(x, -3.2f, 147.42f), y1 = v3(x, 0.92f, 147.42f); linea(y0, y1, 0.13f, 2, vi); linea(v3(x, -0.35f, 146.4f), v3(x, -0.35f, 147.4f), 0.09f, 1.6f, por(vi, 0.8f)); linea(v3(x, -3.0f, 145.4f), v3(x, -3.0f, 147.4f), 0.09f, 1.6f, por(vi, 0.8f));
        cable(q, x, s, k); if (s < 0) { linea(v3(x, 0.80f, 147.36f), v3(x, 0.80f, 147.24f), 0.055f, 1.5f, v3(0.10f, 0.10f, 0.11f)); if (!k && q->resbala > 0) linea(v3(x, 0.80f, 147.5f), v3(x + 0.12f, 0.75f, 147.5f + 0.9f * (1 - q->resbala)), 0.013f, 1.7f, v3(0.5f, 0.51f, 0.53f)); } }
    punto("izq", v3(-2.14f, 0.80f, 147.32f)); punto("der", v3(2.14f, 0.80f, 147.32f)); punto("andamio", PO); if (NGE) punto("alcides", G[0].pec);
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    (void)pix; float t; V c = fondo_(o, d, &t, 1); Toque h; const float lim_ = fminf(t, 1e8f); if (da_andamio(o, d, lim_, &h)) { t = h.t; c = de_andamio(&h, mas(o, por(d, t)), d); if (t > 20) c = aire(c, o, d, t); }
    if (q->polvo > 0) {   // la polvareda, pegada al suelo del callejón
        const float zt = 7.0f; float t0 = o.z > zt ? (d.z < 0 ? (zt - o.z) / d.z : 1e9f) : 0, t1 = o.z > zt ? t : d.z > 0 ? fminf(t, (zt - o.z) / d.z) : t; t1 = fminf(t1, t0 + 60); float s = 0; if (t0 < t1) for (int i = 0; i < 7; i++) { const V p = mas(o, por(d, t0 + (i + 0.5f) / 7 * (t1 - t0))); s += fmaxf(0, fbm(p.x * 0.35f + 0.25f * TT, p.y * 0.5f, p.z * 0.4f - 0.2f * TT, 3) - 0.36f) * expf(-p.z / 2.6f) * expf(-p.x * p.x / 110) * (p.y > -0.1f && p.y < 8.1f ? 1 : 0) * (t1 - t0) / 7; }
        c = mix3(c, v3(0.40f, 0.385f, 0.36f), (1 - expf(-1.5f * s)) * q->polvo);
    }
    *prof = t; return c;
}
