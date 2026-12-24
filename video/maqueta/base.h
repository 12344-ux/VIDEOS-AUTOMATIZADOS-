// Lo común de las maquetas en 3D (cueva.c, torres.c): vectores, ruido, una persona articulada, la curva final y el bucle que
// dibuja los cuadros. Cada motor define CAMPOS (lo que se anima, con su valor de serie), prepara() y color(). Un rayo por muestra,
// en la CPU. Se compila y se lanza con maqueta.py.
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float x, y, z; } V;
static inline V v3(float x, float y, float z) { V r = {x, y, z}; return r; }
static inline V mas(V a, V b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V men(V a, V b) { return v3(a.x - b.x, a.y - b.y, a.z - b.z); }
static inline V por(V a, float k) { return v3(a.x * k, a.y * k, a.z * k); }
static inline V mul(V a, V b) { return v3(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float pe(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cruz(V a, V b) { return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline float lar(V a) { return sqrtf(pe(a, a)); }
static inline V uni(V a) { return por(a, 1.0f / sqrtf(pe(a, a) + 1e-20f)); }
static inline V mix3(V a, V b, float k) { return mas(por(a, 1 - k), por(b, k)); }
static inline float lim(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float paso(float a, float b, float x) { x = lim((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
static inline float mezcla(float a, float b, float k) { return a + (b - a) * k; }
static inline float smin(float a, float b, float k) { float h = lim(0.5f + 0.5f * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h); }

static inline float azar(int x, int y, int z) {
    uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u + (uint32_t)z * 2147483647u;
    h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return (h & 0xffffff) / 16777216.0f;
}
static float ruido3(float x, float y, float z) {
    int i = (int)floorf(x), j = (int)floorf(y), k = (int)floorf(z); x -= i; y -= j; z -= k;
    x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y); z = z * z * (3 - 2 * z);
    float a = azar(i, j, k) * (1 - x) + azar(i + 1, j, k) * x, b = azar(i, j + 1, k) * (1 - x) + azar(i + 1, j + 1, k) * x;
    float c = azar(i, j, k + 1) * (1 - x) + azar(i + 1, j, k + 1) * x, d = azar(i, j + 1, k + 1) * (1 - x) + azar(i + 1, j + 1, k + 1) * x;
    return (a * (1 - y) + b * y) * (1 - z) + (c * (1 - y) + d * y) * z;
}
static float fbm(float x, float y, float z, int n) {
    float s = 0, a = 0.5f, q = 0; for (int i = 0; i < n; i++) { s += a * ruido3(x, y, z); q += a; x = x * 2.03f + 7.1f; y = y * 2.03f + 3.7f; z = z * 2.03f + 1.3f; a *= 0.5f; }
    return s / q;
}
// Distancia a una cápsula de radio ra en a y rb en b.
static inline float cap(V p, V a, V b, float ra, float rb) {
    V ab = men(b, a), ap = men(p, a); float h = lim(pe(ap, ab) / (pe(ab, ab) + 1e-9f), 0, 1);
    return lar(men(ap, por(ab, h))) - (ra + (rb - ra) * h);
}

// ---- Una persona: las articulaciones y, alrededor, un cuerpo con hombros, cintura, manos y botas. ----
typedef struct { V cab, arr, pec, pel, lado, ci, cd, mi, md, ri, rd, ti, td, pi, pd; int ropa, tela; float esc, r; V cen, eje, fre; float alto; } Cuerpo;   // arr: hacia dónde mira la coronilla; lado: su izquierda
enum { CASCO, PIEL, CHAQUETA, PANTALON, BOTA, GUANTE, ARNES, NMAT };
static inline float elip(V p, V c, V u, V v, V w, float a, float b, float d) {   // elipsoide de ejes u, v, w
    V q = men(p, c); float x = pe(q, u) / a, y = pe(q, v) / b, z = pe(q, w) / d, k = sqrtf(x * x + y * y + z * z); return (k - 1) * fminf(a, fminf(b, d)) * (k > 1 ? 1 : 0.8f);
}
static inline float arrugada(V p, V a, V b, float ra, float rb, float s) {   // un brazo o una pierna de cuero grueso, con sus arrugas (solo de cerca: cuestan)
    float d = cap(p, a, b, ra, rb); if (d > 0.05f) return d; V e = uni(men(b, a)), q = men(p, a); float u = pe(q, e); q = men(q, por(e, u));
    return d + 0.026f * (ruido3(u * 24 + 6 * q.x + s, q.y * 12, q.z * 12 + s) - 0.5f) + 0.010f * (ruido3(u * 58 + s, q.x * 24 + q.y * 14, q.z * 24) - 0.5f);
}
static inline float mano(V p, V m, V c, V E) {   // un guante: manopla, palma y pulgar
    V a = uni(men(m, c)), u = uni(cruz(a, E)); float d = smin(cap(p, m, mas(m, por(a, 0.082f)), 0.043f, 0.037f), cap(p, mas(m, por(a, 0.015f)), mas(m, mas(por(a, 0.055f), por(u, 0.056f))), 0.024f, 0.017f), 0.015f);
    return smin(d, cap(p, mas(m, por(a, -0.075f)), mas(m, por(a, 0.004f)), 0.068f, 0.046f), 0.015f);
}
static inline float bota(V p, V t, V q, V r) {   // la caña, por fuera del pantalón, y el pie con su talón
    V d = uni(men(q, t)), n = uni(men(t, r)); float c = cap(p, mix3(t, r, 0.26f), t, 0.090f, 0.066f), f = cap(p, mas(t, mas(por(d, -0.040f), por(n, 0.035f))), mas(q, por(n, 0.012f)), 0.050f, 0.044f);
    return smin(c, f, 0.045f);
}
static void aviador(V p, const Cuerpo *c, float *m) {   // ropa 3: el aviador de 1944, con cazadora y pantalón de cuero grueso, cuello de borrego, el arnés del paracaídas y casco con auriculares
    const V L = c->lado, E = c->eje, F = c->fre; V q = men(p, c->pel); const float al = c->alto, h = pe(q, E) / al, x = pe(q, L), z = pe(q, F), hh = lim(h, -0.12f, 1.02f);
    float an = 0.184f + 0.040f * paso(0.3f, 0.9f, hh) - 0.05f * paso(0.9f, 1.05f, hh), fo = 0.136f + 0.018f * paso(0.25f, 0.75f, hh) - 0.02f * paso(0.88f, 1.05f, hh);
    float dl = (sqrtf(x * x / (an * an) + z * z / (fo * fo)) - 1) * fo, dv = (fabsf(h - 0.47f) - 0.55f) * al, t = fminf(fmaxf(dl, dv + 0.05f), 0) + hypotf(fmaxf(dl, 0), fmaxf(dv + 0.05f, 0)) - 0.012f;
    if (t < 0.05f) t += 0.024f * (ruido3(x * 8, h * al * 23 + 4 * x, z * 8) - 0.5f) + 0.010f * (ruido3(x * 22, h * al * 52, z * 22) - 0.5f);
    V hi = mas(c->pec, por(L, 0.180f)), hd = mas(c->pec, por(L, -0.180f)), ki = mas(c->pel, por(L, 0.095f)), kd = mas(c->pel, por(L, -0.095f));
    t = smin(t, smin(arrugada(p, hi, c->ci, 0.088f, 0.070f, 1), arrugada(p, c->ci, mix3(c->ci, c->mi, 0.78f), 0.070f, 0.056f, 2), 0.03f), 0.04f);
    t = smin(t, smin(arrugada(p, hd, c->cd, 0.088f, 0.070f, 3), arrugada(p, c->cd, mix3(c->cd, c->md, 0.78f), 0.070f, 0.056f, 4), 0.03f), 0.04f);
    m[CHAQUETA] = fminf(t, fmaxf(dl - 0.022f, fabsf(h + 0.02f) * al - 0.030f));   // y la cintura elástica
    float g = smin(arrugada(p, ki, c->ri, 0.112f, 0.084f, 5), arrugada(p, c->ri, mix3(c->ri, c->ti, 0.74f), 0.084f, 0.078f, 6), 0.03f), j = smin(arrugada(p, kd, c->rd, 0.112f, 0.084f, 7), arrugada(p, c->rd, mix3(c->rd, c->td, 0.74f), 0.084f, 0.078f, 8), 0.03f);
    m[PANTALON] = smin(smin(g, j, 0.02f), elip(p, mas(c->pel, por(E, -0.03f)), L, E, F, 0.176f, 0.13f, 0.132f), 0.03f);
    m[BOTA] = fminf(bota(p, c->ti, c->pi, c->ri), bota(p, c->td, c->pd, c->rd)); m[GUANTE] = fminf(mano(p, c->mi, c->ci, E), mano(p, c->md, c->cd, E));
    float ar = fmaxf(fmaxf(dl - 0.020f, fminf(fabsf(fabsf(x) - 0.100f + 0.045f * hh) - 0.021f, fminf(fabsf(h - 0.60f), fabsf(h - 0.17f)) * al - 0.021f)), (fabsf(h - 0.50f) - 0.50f) * al);   // el arnés: dos tirantes, el pecho, la cintura y los muslos
    ar = fminf(ar, fminf(fmaxf(cap(p, ki, c->ri, 0.122f, 0.094f), fabsf(pe(men(p, ki), uni(men(c->ri, ki))) - 0.185f) - 0.017f), fmaxf(cap(p, kd, c->rd, 0.122f, 0.094f), fabsf(pe(men(p, kd), uni(men(c->rd, kd))) - 0.185f) - 0.017f)));
    float cu = cap(p, mas(c->pec, por(E, 0.055f)), mas(c->pec, por(E, 0.105f)), 0.098f, 0.090f); if (cu < 0.05f) cu += 0.022f * (ruido3(p.x * 48, p.y * 48, p.z * 48) - 0.5f); m[ARNES] = fminf(ar, cu);   // y el cuello, de borrego
    V A = c->arr, U = uni(men(F, por(A, pe(F, A)))), W = cruz(A, U); q = men(p, c->cab); float su = pe(q, A), de = pe(q, U), la = pe(q, W);
    float ca = fmaxf(elip(p, mas(c->cab, mas(por(A, 0.010f), por(U, -0.008f))), A, U, W, 0.138f, 0.124f, 0.110f), -fmaxf(fmaxf(0.040f - de, fabsf(su + 0.030f) - 0.072f), fabsf(la) - 0.066f)) - 0.004f * paso(0.010f, 0.003f, fabsf(la));   // con su costura en medio
    for (int i = -1; i < 2; i += 2) ca = smin(ca, elip(p, mas(c->cab, mas(por(W, 0.108f * i), por(A, -0.016f))), A, U, W, 0.050f, 0.050f, 0.034f), 0.006f);
    m[BOTA] = fminf(m[BOTA], fmaxf(ca - 0.005f, fabsf(su - 0.058f) - 0.012f)); m[CASCO] = ca;   // la goma de las gafas
    m[PIEL] = fminf(m[PIEL], cap(p, mas(c->cab, mas(mas(por(A, 0.066f), por(U, 0.108f)), por(W, 0.036f))), mas(c->cab, mas(mas(por(A, 0.066f), por(U, 0.108f)), por(W, -0.036f))), 0.028f, 0.028f));   // la máscara y las gafas, en la frente
}
static float persona_(V p, const Cuerpo *c, int *mat) {
    float m[NMAT]; for (int i = 0; i < NMAT; i++) m[i] = 9;
    const V L = c->lado, E = c->eje, F = c->fre; const float HO = 0.175f, CA = 0.090f;
    V q = men(p, c->pel); float h = pe(q, E) / c->alto, x = pe(q, L), z = pe(q, F);
    // El tronco: una sección ovalada que se ensancha hacia los hombros.
    float hh = lim(h, -0.12f, 1.02f), an = mezcla(0.160f, 0.150f, paso(-0.1f, 0.3f, hh)) + 0.052f * paso(0.3f, 0.9f, hh) - 0.05f * paso(0.9f, 1.05f, hh), fo = 0.108f + 0.022f * paso(0.25f, 0.75f, hh) - 0.02f * paso(0.88f, 1.05f, hh);
    float k = sqrtf(x * x / (an * an) + z * z / (fo * fo)), dl = (k - 1) * fo, dv = (fabsf(h - 0.45f) - 0.57f) * c->alto;
    float t = fminf(fmaxf(dl, dv + 0.05f), 0) + sqrtf(fmaxf(dl, 0) * fmaxf(dl, 0) + fmaxf(dv + 0.05f, 0) * fmaxf(dv + 0.05f, 0)) - 0.012f;
    V hi = mas(c->pec, por(L, HO)), hd = mas(c->pec, por(L, -HO)), ki = mas(c->pel, por(L, CA)), kd = mas(c->pel, por(L, -CA));
    t = smin(t, smin(cap(p, hi, c->ci, 0.070f, 0.052f), cap(p, c->ci, c->mi, 0.052f, 0.036f), 0.03f), 0.045f);
    t = smin(t, smin(cap(p, hd, c->cd, 0.070f, 0.052f), cap(p, c->cd, c->md, 0.052f, 0.036f), 0.03f), 0.045f);
    t = smin(t, cap(p, mas(c->pec, por(E, 0.05f)), mas(c->pec, por(E, 0.10f)), 0.068f, 0.058f), 0.03f);   // el cuello de la cazadora
    m[CHAQUETA] = t; m[ARNES] = fabsf(h + 0.02f) < 0.055f ? t - 0.007f : 9;
    float g = smin(cap(p, ki, c->ri, 0.094f, 0.064f), cap(p, c->ri, c->ti, 0.064f, 0.050f), 0.03f), j = smin(cap(p, kd, c->rd, 0.094f, 0.064f), cap(p, c->rd, c->td, 0.064f, 0.050f), 0.03f);
    m[PANTALON] = smin(smin(g, j, 0.02f), elip(p, mas(c->pel, por(E, -0.03f)), L, E, F, 0.160f, 0.12f, 0.115f), 0.03f);
    m[ARNES] = fminf(m[ARNES], fminf(fabsf(cap(p, ki, c->ri, 0.099f, 0.069f)) + 2.2f * fabsf(lar(men(p, ki)) - 0.14f), fabsf(cap(p, kd, c->rd, 0.099f, 0.069f)) + 2.2f * fabsf(lar(men(p, kd)) - 0.14f)) - 0.022f);
    m[BOTA] = fminf(smin(cap(p, c->ti, c->pi, 0.056f, 0.044f), cap(p, mix3(c->ti, c->ri, 0.32f), c->ti, 0.060f, 0.055f), 0.03f), smin(cap(p, c->td, c->pd, 0.056f, 0.044f), cap(p, mix3(c->td, c->rd, 0.32f), c->td, 0.060f, 0.055f), 0.03f));
    V a = uni(men(c->mi, c->ci)), b = uni(men(c->md, c->cd));
    m[GUANTE] = fminf(cap(p, c->mi, mas(c->mi, por(a, 0.075f)), 0.040f, 0.030f), cap(p, c->md, mas(c->md, por(b, 0.075f)), 0.040f, 0.030f));
    V A = c->arr, U = uni(men(F, por(A, pe(F, A)))), W = cruz(A, U);   // U: hacia dónde mira la cara
    q = men(p, c->cab); float ar = pe(q, A), de = pe(q, U), la = pe(q, W);
    m[PIEL] = fminf(elip(p, c->cab, A, U, W, 0.122f, 0.100f, 0.084f), cap(p, c->cab, mas(c->pec, por(E, 0.08f)), 0.054f, 0.056f));
    if (c->ropa == 2) {   // sin casco: el pelo, con melena hasta la nuca
        float me = 0.012f * (ruido3(la * 34, de * 34, ar * 16) - 0.5f) + 0.006f * (ruido3(la * 90, de * 90, ar * 40) - 0.5f);
        m[CASCO] = smin(fmaxf(elip(p, mas(c->cab, mas(por(A, 0.018f), por(U, -0.014f))), A, U, W, 0.130f, 0.116f, 0.104f), -(ar - 0.55f * de + 0.045f)), cap(p, mas(c->cab, mas(por(A, 0.0f), por(U, -0.040f))), mas(c->cab, mas(por(A, -0.105f), por(U, -0.030f))), 0.090f, 0.066f), 0.03f) + me;
    }
    else if (c->ropa == 4) {   // un gorro de lana, con su vuelta; por la nuca, algo de pelo
        const float pu = 0.0035f * sinf(atan2f(la, de) * 34), so = ar - 0.42f * de;
        m[CASCO] = smin(fmaxf(elip(p, mas(c->cab, mas(por(A, 0.026f), por(U, -0.010f))), A, U, W, 0.128f, 0.116f, 0.102f), -(so + 0.008f)), fmaxf(elip(p, mas(c->cab, mas(por(A, 0.018f), por(U, -0.010f))), A, U, W, 0.128f, 0.126f, 0.112f), fabsf(so - 0.018f) - 0.028f), 0.008f) + pu;
    }
    else {
        float ca = fmaxf(elip(p, mas(c->cab, por(A, 0.022f)), A, U, W, 0.128f, 0.142f, 0.122f), 0.018f - ar), al = fmaxf(sqrtf(de * de / 1.25f + la * la) - 0.150f, fabsf(ar - 0.022f) - 0.008f);
        V f = men(q, mas(por(A, 0.062f), por(U, 0.138f))); float ma = fmaxf(fabsf(pe(f, A)) - 0.026f, fmaxf(fabsf(pe(f, U)) - 0.022f, fabsf(pe(f, W)) - 0.034f));
        m[CASCO] = fminf(smin(ca, al, 0.012f), ma);
    }
    if (c->ropa == 3) { float d = m[0]; for (int i = 1; i < NMAT; i++) d = fminf(d, m[i]); if (d > 0.12f) { if (mat) *mat = CHAQUETA; return d - 0.055f; } aviador(p, c, m); }
    int n = 0; for (int i = 1; i < NMAT; i++) if (m[i] < m[n]) n = i;
    if (mat) *mat = n; return m[n];
}
static float persona(V p, const Cuerpo *c, int *mat) {   // las articulaciones ya van a su talla (esc; 0 o 1, la natural); el grosor del cuerpo, aquí
    if (c->esc <= 0 || c->esc == 1) return persona_(p, c, mat); Cuerpo n = *c; const float k = 1 / c->esc; V *q[] = {&n.cab, &n.pec, &n.pel, &n.ci, &n.cd, &n.mi, &n.md, &n.ri, &n.rd, &n.ti, &n.td, &n.pi, &n.pd};
    for (int i = 0; i < 13; i++) *q[i] = por(men(*q[i], c->cen), k); n.alto *= k; return persona_(por(men(p, c->cen), k), &n, mat) * c->esc;
}
static void ajusta(Cuerpo *c) {   // los ejes del tronco y la esfera que lo contiene todo
    V e = men(c->pec, c->pel); c->alto = lar(e); c->eje = por(e, 1 / c->alto); c->lado = uni(men(c->lado, por(c->eje, pe(c->lado, c->eje)))); c->fre = cruz(c->lado, c->eje); c->arr = uni(c->arr);
    c->cen = por(mas(c->pec, c->pel), 0.5f); float r = 0; const V *q[] = {&c->cab, &c->mi, &c->md, &c->ti, &c->td, &c->pi, &c->pd, &c->ri, &c->rd};
    for (int i = 0; i < 9; i++) r = fmaxf(r, lar(men(*q[i], c->cen))); c->r = r + 0.2f * fmaxf(1, c->esc);
}
static float gente(V p, const Cuerpo *g, int n, int *cual, int *mat) {
    float d = 1e9f; for (int i = 0; i < n; i++) {
        float e = lar(men(p, g[i].cen)) - g[i].r; if (e > d) continue;
        if (e > 0.6f) { if (e < d) { d = e; if (cual) *cual = i; } continue; }
        int m; float f = persona(p, g + i, &m); if (f < d) { d = f; if (cual) *cual = i; if (mat) *mat = m; }
    }
    return d;
}

// ---- El cuadro: un número por cada campo de CAMPOS(X). ----
typedef struct { float t;
#define X(n, d) float n;
    CAMPOS(X)
#undef X
} Cuadro;
static const char *NOM[] = {
#define X(n, d) #n,
    CAMPOS(X)
#undef X
};
static const float DEF[] = {
#define X(n, d) d,
    CAMPOS(X)
#undef X
};
#define NC ((int)(sizeof DEF / sizeof DEF[0]))

static int ANCHO, ALTO;
static V CAM, F_, D_, U_; static float TH;
static FILE *PTS;   // los puntos con nombre que se mueven: «cuadro nombre x y z»
static int NCUADRO;
static void punto(const char *n, V p) { if (PTS) fprintf(PTS, "%d %s %.4f %.4f %.4f\n", NCUADRO, n, p.x, p.y, p.z); }

#ifndef HOLGURA
#define HOLGURA 0.45f   // cuánto puede quedar un trazo por detrás de una superficie y verse aún (un motor lo baja si algo debe taparlo de cerca)
#endif
#ifndef UMBRAL
#define UMBRAL 0.014f   // cuánto se distinguen dos puntos vecinos para darles más muestras
#endif
// Una pasada previa, un rayo por cada bloque de 8 x 8: hasta dónde está libre el camino para todo el bloque (la llama prepara()). color() empieza en salida(d):
// en una grieta vista a lo largo ahorra casi todos los pasos. «libre» da la distancia segura, sin pasarse, de un punto a lo más cercano.
static float *PRE; static int PRW, PRH;
static void previo(float (*libre)(V), float desde, float lejos) {
    PRW = ANCHO / 8 + 1; PRH = ALTO / 8 + 1; if (!PRE) PRE = malloc(4L * PRW * PRH); const float k = 8 * 0.74f * 2 * TH / ANCHO;
    #pragma omp parallel for schedule(dynamic, 4)
    for (int j = 0; j < PRH; j++) for (int i = 0; i < PRW; i++) {
        V d = uni(mas(F_, mas(por(D_, (2 * (i * 8 + 4.0f) / ANCHO - 1) * TH), por(U_, (1 - 2 * (j * 8 + 4.0f) / ALTO) * TH * ALTO / ANCHO)))); float t = desde;
        for (int n = 0; n < 200 && t < lejos; n++) { float e = libre(mas(CAM, por(d, t))) - k * t; if (e < 0.003f) break; t += e; }
        PRE[j * PRW + i] = t * 0.99f;
    }
}
static float salida(V d) {
    float z = pe(d, F_); int i = (int)((pe(d, D_) / z / TH + 1) * 0.0625f * ANCHO), j = (int)((1 - pe(d, U_) / z / (TH * ALTO / ANCHO)) * 0.0625f * ALTO); return PRE[(j < 0 ? 0 : j >= PRH ? PRH - 1 : j) * PRW + (i < 0 ? 0 : i >= PRW ? PRW - 1 : i)];
}

static void prepara(Cuadro *q);
static V color(const Cuadro *q, V o, V d, float pix, float *prof);   // prof: a qué distancia da el rayo
#ifdef DIBUJA
static void dibuja(const Cuadro *q, V *luz, float pix);   // el motor que dibuja el cuadro entero de una vez (nucleo.c, que le quita el grano antes de la curva final)
#endif

// Los halos de las luces: se pintan aparte, en pantalla, y se suman antes de la curva final.
static V *HALO;
static void halo(V p, V c, float r_m, float minimo) {   // r_m: radio en metros (minimo, en píxeles)
    V v = men(p, CAM); float z = pe(v, F_); if (z < 0.1f) return;
    float sx = (pe(v, D_) / z / TH + 1) / 2 * ANCHO, sy = (1 - pe(v, U_) / z / (TH * ALTO / ANCHO)) / 2 * ALTO, r = fmaxf(r_m / z / TH / 2 * ANCHO, minimo * ANCHO / 1080.0f);
    int R = (int)(4 * r) + 1;
    for (int j = (int)sy - R; j <= (int)sy + R; j++) if (j >= 0 && j < ALTO) for (int i = (int)sx - R; i <= (int)sx + R; i++) if (i >= 0 && i < ANCHO) {
        float dx = (i + 0.5f - sx) / r, dy = (j + 0.5f - sy) / r, e = dx * dx + dy * dy, k = 0.75f * expf(-3 * e) + 0.25f * expf(-0.55f * e) * (1 - paso(9, 16, e));
        V *h = HALO + (long)j * ANCHO + i; *h = mas(*h, por(c, k));
    }
}
// Lo fino (una cuerda, un cable, una polea) se pinta también en pantalla, con su ancho en metros y un mínimo en píxeles, y se compone
// después si nada lo tapa: así no parpadea de lejos.
typedef struct { V c; float a, z; } Trazo;
static Trazo *LIN;
static void toca(int i, int j, float a, float z, V c) {
    if (a <= 0 || i < 0 || j < 0 || i >= ANCHO || j >= ALTO) return; Trazo *l = LIN + (long)j * ANCHO + i;
    if (l->a <= 0) { l->c = c; l->a = a; l->z = z; return; }
    float k = a >= l->a ? 1 : a / l->a; l->c = mix3(l->c, c, 0.5f * k); l->a = fmaxf(l->a, a); l->z = fminf(l->z, z);
}
static int pantalla(V p, float *x, float *y, float *z) {
    V v = men(p, CAM); *z = pe(v, F_); if (*z < 0.05f) return 0;
    *x = (pe(v, D_) / *z / TH + 1) / 2 * ANCHO; *y = (1 - pe(v, U_) / *z / (TH * ALTO / ANCHO)) / 2 * ALTO; return 1;
}
// Un tramo de una línea quebrada: ini y fin dicen si remata en redondo (entre tramos, no). Lo que queda detrás de la cámara se recorta.
static void tramo2(V a, V b, float ancho, float anchob, float minimo, V c, int ini, int fin) {   // más ancho en una punta que en la otra (un ala)
    float za = pe(men(a, CAM), F_), zb = pe(men(b, CAM), F_); const float ZN = 0.25f; if (za < ZN && zb < ZN) return;
    if (za < ZN) a = mix3(a, b, (ZN - za) / (zb - za)); else if (zb < ZN) b = mix3(b, a, (ZN - zb) / (za - zb));
    float ax, ay, az, bx, by, bz; if (!pantalla(a, &ax, &ay, &az) || !pantalla(b, &bx, &by, &bz)) return;
    float m = minimo * ANCHO / 1080.0f, ra = fmaxf(ancho / az / TH / 2 * ANCHO, m) / 2, rb = fmaxf(anchob / bz / TH / 2 * ANCHO, m) / 2, R = fmaxf(ra, rb) + 1.5f, dx = bx - ax, dy = by - ay, l2 = dx * dx + dy * dy + 1e-6f;
    int i0 = (int)lim(fminf(ax, bx) - R, 0, ANCHO), i1 = (int)lim(fmaxf(ax, bx) + R, -1, ANCHO - 1), j0 = (int)lim(fminf(ay, by) - R, 0, ALTO), j1 = (int)lim(fmaxf(ay, by) + R, -1, ALTO - 1);
    for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {
        float px = i + 0.5f - ax, py = j + 0.5f - ay, h = (px * dx + py * dy) / l2; if ((!ini && h < 0) || (!fin && h >= 1)) continue; h = lim(h, 0, 1);
        float ex = px - h * dx, ey = py - h * dy, r = ra + (rb - ra) * h, e = sqrtf(ex * ex + ey * ey), s = fminf(e / (r + 1e-3f), 1);
        toca(i, j, lim(r + 0.5f - e, 0, 1), 1 / ((1 - h) / az + h / bz), por(c, 1.12f - 0.50f * s * s));
    }
}
static void tramo(V a, V b, float ancho, float minimo, V c, int ini, int fin) { tramo2(a, b, ancho, ancho, minimo, c, ini, fin); }
static void linea(V a, V b, float ancho, float minimo, V c) { tramo(a, b, ancho, minimo, c, 1, 1); }
static void bola(V p, float r) {   // una polea: disco de acero con su cubo
    float x, y, z; if (!pantalla(p, &x, &y, &z)) return; float R = fmaxf(r / z / TH / 2 * ANCHO, 2.2f * ANCHO / 1080.0f);
    for (int j = (int)(y - R - 1); j <= (int)(y + R + 1); j++) for (int i = (int)(x - R - 1); i <= (int)(x + R + 1); i++) {
        float dx = (i + 0.5f - x) / R, dy = (j + 0.5f - y) / R, e = sqrtf(dx * dx + dy * dy), g = 0.35f + 0.55f * lim(0.5f - 0.5f * (dx + dy), 0, 1); if (e < 0.35f) g *= 0.35f; else if (e < 0.5f) g *= 1.5f;
        float a = lim((1 - e) * R + 0.5f, 0, 1); if (a > 0) { Trazo *l; if (i < 0 || j < 0 || i >= ANCHO || j >= ALTO) continue; l = LIN + (long)j * ANCHO + i; l->c = mix3(l->a > 0 ? l->c : v3(g, g, g), v3(g, g * 1.02f, g * 1.08f), a); l->a = fmaxf(l->a, a); l->z = z - 0.05f; }
    }
}
static inline float curva(float x) { x = fmaxf(0, x); return lim((x * (2.51f * x + 0.03f)) / (x * (2.43f * x + 0.59f) + 0.14f), 0, 1); }
static V muestra(const Cuadro *q, int i, int j, int k, int M, float pix) {
    static const float JX[4] = {0.125f, 0.625f, 0.375f, 0.875f}, JY[4] = {0.625f, 0.125f, 0.875f, 0.375f};
    float jx = M == 1 ? 0.5f : JX[k], jy = M == 1 ? 0.5f : JY[k], a = (2 * (i + jx) / ANCHO - 1) * TH, b = (1 - 2 * (j + jy) / ALTO) * TH * ALTO / ANCHO;
    V d = uni(mas(F_, mas(por(D_, a), por(U_, b)))); float t = 1e9f; V c = color(q, CAM, d, pix, &t); const Trazo *l = LIN + (long)j * ANCHO + i;
    if (l->a > 0 && l->z < t * pe(d, F_) + HOLGURA) c = mix3(c, l->c, l->a);
    c = por(mas(c, HALO[(long)j * ANCHO + i]), q->expo);
    return v3(curva(c.x), curva(c.y), curva(c.z));
}
static int borde(const V *luz, int i, int j) {
    const float *a = &luz[(long)j * ANCHO + i].x;
    for (int dj = -1; dj <= 1; dj++) for (int di = -1; di <= 1; di++) {
        int x = i + di, y = j + dj; if (x < 0 || y < 0 || x >= ANCHO || y >= ALTO) continue;
        const float *b = &luz[(long)y * ANCHO + x].x;
        for (int k = 0; k < 3; k++) if (fabsf(sqrtf(a[k]) - sqrtf(b[k])) > UMBRAL) return 1;
    }
    return 0;
}
static void inicia(void);
int main(int na, char **ar) {
    if (na == 2 && !strcmp(ar[1], "--campos")) { for (int i = 0; i < NC; i++) printf("%s %g\n", NOM[i], DEF[i]); return 0; }
    if (na < 5) { fprintf(stderr, "%s ancho alto muestras puntos.txt < cuadros.txt > cuadros.rgb\n", ar[0]); return 1; }
    ANCHO = atoi(ar[1]); ALTO = atoi(ar[2]); int M = atoi(ar[3]); PTS = fopen(ar[4], "w");
    inicia();
    long N = (long)ANCHO * ALTO; uint8_t *im = malloc(N * 3); V *luz = malloc(N * sizeof(V)); HALO = malloc(N * sizeof(V)); LIN = malloc(N * sizeof(Trazo));
    Cuadro q; float *v = &q.t;
    while (scanf("%f", v) == 1) {
        for (int i = 1; i <= NC; i++) if (scanf("%f", v + i) != 1) return 1;
        CAM = v3(q.ox, q.oy, q.oz); F_ = uni(men(v3(q.cx, q.cy, q.cz), CAM)); D_ = uni(cruz(F_, fabsf(F_.z) > 0.999f ? v3(0, 1, 0) : v3(0, 0, 1))); U_ = cruz(D_, F_);
        if (q.giro != 0) { float c = cosf(q.giro * 0.0174533f), s = sinf(q.giro * 0.0174533f); V d = mas(por(D_, c), por(U_, s)); U_ = mas(por(U_, c), por(D_, -s)); D_ = d; }
        TH = tanf(q.fov * 0.00872665f); float pix = 2 * TH / ANCHO;
        memset(HALO, 0, N * sizeof(V)); memset(LIN, 0, N * sizeof(Trazo)); prepara(&q);
#ifdef DIBUJA
        dibuja(&q, luz, pix); (void)muestra; (void)borde; (void)M;
        #pragma omp parallel for
        for (long k = 0; k < N; k++) { V c = por(mas(luz[k], HALO[k]), q.expo); const float *w = &c.x; for (int e = 0; e < 3; e++) im[3 * k + e] = (uint8_t)lim(powf(curva(w[e]), 1 / 2.2f) * 255 + 1.6f * (azar((int)(k % ANCHO), (int)(k / ANCHO), NCUADRO * 3 + e) - 0.5f) + 0.5f, 0, 255); }
#else
        for (int pasada = 0; pasada < 2; pasada++) {
            #pragma omp parallel for schedule(dynamic, 6)
            for (int j = 0; j < ALTO; j++) for (int i = 0; i < ANCHO; i++) {
                V *z = luz + (long)j * ANCHO + i, c = *z; int n = 1;
                if (pasada == 0) *z = muestra(&q, i, j, 0, M, pix);
                else {
                    if (M > 1 && borde(luz, i, j)) for (; n < M; n++) c = mas(c, muestra(&q, i, j, n, M, pix));
                    uint8_t *o = im + 3 * ((long)j * ANCHO + i); const float *w = &c.x;
                    for (int k = 0; k < 3; k++) o[k] = (uint8_t)lim(powf(w[k] / n, 1 / 2.2f) * 255 + 1.6f * (azar(i, j, NCUADRO * 3 + k) - 0.5f) + 0.5f, 0, 255);
                }
            }
        }
#endif
        fwrite(im, 1, N * 3, stdout); fflush(stdout); NCUADRO++;
    }
    if (PTS) fclose(PTS);
    return 0;
}
