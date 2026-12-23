// Un lugar real en 3D: su relieve (mallas de alturas), su color visto desde un satélite y, encima, lo que esos datos no traen: la piel de
// las paredes (texturas pegadas de frente a cada cara), el bosque, el mar y las nubes. x va al este, y al norte, z hacia arriba; metros. Los
// datos los prepara el guion de cada lugar (28-honnold/capitan.py, 29-chau/isla.py) en una carpeta con su paisaje.txt, que maqueta.py
// pasa en MAQUETA_DATOS («datos» en el JSON de los planos):
//   malla  archivo ancho alto x0 y0 paso    alturas (float32), la fila 0 al norte; la primera es la fina y las demás, para lo lejano
//   clase / tinte  archivo                  del tamaño de la primera malla (uint8): 0 suelo, 1 árbol, 2 agua; el tinte de cada árbol y su altura
//   suelo  archivo ancho alto x0 y0 paso    el color del suelo (RGB)
//   cara   archivo ancho alto rumbo x y z metros    una textura de pared: hacia dónde mira, dónde cae su centro y cuánto mide de ancho
//   grano  archivo ancho alto metros        el detalle de cerca, repetido
//   pegada nombre archivo ancho alto rumbo x y z metros    una plancha con transparencia (RGBA) puesta de frente en ese punto
//                                            (si su nombre empieza por _, solo de cerca: se desvanece entre 7 y 26 m)
//   mar    nivel
//   verdes r g b r g b                      de qué color a qué color van los árboles
#define CAMPOS(X) \
    X(ox, 0) X(oy, -2000) X(oz, 1800) X(cx, 0) X(cy, 0) X(cz, 1700) X(fov, 40) X(giro, 0) X(expo, 1) \
    X(solaz, 235)   /* de dónde viene el sol, como en una brújula */ \
    X(solel, 28)    /* y a qué altura, en grados */ \
    X(sol, 1) X(cielo, 1)   /* cuánto ilumina cada uno */ \
    X(noche, 0)     /* 1: de noche; la luna, donde el sol */ \
    X(bruma, 1)     /* el aire */ \
    X(niebla, 0)    /* la del fondo del valle */ \
    X(nubes, 0)     /* 0 a 1: cuánto cubren */ \
    X(nubez, 900) X(nubex, 0) X(nubey, 0)   /* a qué altura van y cuánto se han corrido */ \
    X(lampara, 0) X(lx, 0) X(ly, 0) X(lz, 0) X(halo_, 1)   /* la linterna de alguien en la pared: su fuerza y dónde está */ \
    X(pega, 1)      /* 0: sin las planchas pegadas */ \
    X(bosque, 1) X(piel, 1) X(relieve, 1)   /* cuánto manda cada cosa, para las pruebas */ \
    X(bocax, 0) X(bocay, 0) X(bocaz, 0)     /* la boca de un volcán */ \
    X(pluma, 0) X(plumag, 1) X(plumac, 1)   /* su columna de ceniza: hasta qué altura sobre la boca, cuánto de gruesa y de oscura */ \
    X(flujo, 0) X(flurum, 190) X(fluancho, 0.30)   /* la nube ardiente: cuántos metros ha corrido desde la boca, hacia dónde (brújula) y cuánto se abre */ \
    X(brasa, 0)     /* lo encendido de su pie */ \
    X(tizne, 0)     /* 0 a 1: la ceniza tapa el cielo */ \
    X(cenizal, 0)   /* 0 a 1: la ceniza caída sobre la tierra */
#include "base.h"

// ---- Las mallas de alturas: cada nivel guarda lo más alto de sus celdas, y el rayo se salta de un paso todo lo que queda por debajo. ----
typedef struct { int w, h, nl; float x0, y0, p, inv; float *z; int lw[15], lh[15]; float *mx[15]; } Malla;
static Malla MA[3]; static int NMA;
static uint8_t *CLASE, *TINTE, *VISTA; static int VW, VH;   // VISTA: cuánto cielo ve cada punto, a un cuarto de tamaño
typedef struct { int n, w[13], h[13], k; uint8_t *p[13]; } Tex;   // con sus reducciones a la mitad, para lo lejano
static Tex SUELO, GRANO; static float SX, SY, SP, GM; static V MARCO;   // MARCO: el color de la esquina del mapa, el del mar de más allá
typedef struct { Tex t; V n, u, c; float m; char nombre[24]; } Cara;
static Cara CARA[4], PEGA[4]; static int NCA, NPE; static float MAR = -1e9f, LIN8[256]; static V VER[2] = {{0.022f, 0.047f, 0.018f}, {0.052f, 0.070f, 0.026f}}; static V FOR;   // FOR: el color medio del bosque visto desde el satélite

static void arma(Malla *m) {
    m->inv = 1 / m->p; int w = m->w - 1, h = m->h - 1; m->nl = 0;
    for (;;) {
        int L = m->nl++; m->lw[L] = w; m->lh[L] = h; m->mx[L] = malloc(sizeof(float) * (size_t)w * h);
        #pragma omp parallel for
        for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) {
            float a;
            if (L == 0) { const float *z = m->z + (size_t)j * m->w + i; a = fmaxf(fmaxf(z[0], z[1]), fmaxf(z[m->w], z[m->w + 1])); }
            else {
                const float *q = m->mx[L - 1]; int W = m->lw[L - 1], H = m->lh[L - 1], x = 2 * i, y = 2 * j, x1 = x + 1 < W ? x + 1 : x, y1 = y + 1 < H ? y + 1 : y;
                a = fmaxf(fmaxf(q[(size_t)y * W + x], q[(size_t)y * W + x1]), fmaxf(q[(size_t)y1 * W + x], q[(size_t)y1 * W + x1]));
            }
            m->mx[L][(size_t)j * w + i] = a;
        }
        if (w == 1 && h == 1) break; w = (w + 1) / 2; h = (h + 1) / 2;
    }
}
static inline float alt(const Malla *m, float gx, float gy) {   // la altura en un punto (en celdas)
    gx = lim(gx, 0, m->w - 1.001f); gy = lim(gy, 0, m->h - 1.001f); int i = (int)gx, j = (int)gy; float u = gx - i, v = gy - j; const float *z = m->z + (size_t)j * m->w + i;
    return (z[0] * (1 - u) + z[1] * u) * (1 - v) + (z[m->w] * (1 - u) + z[m->w + 1] * u) * v;
}
static inline V normal(const Malla *m, V p, float e) {   // la pendiente, medida en e celdas a cada lado
    float gx = (p.x - m->x0) * m->inv, gy = (m->y0 - p.y) * m->inv, k = 1 / (2 * e * m->p);
    return uni(v3((alt(m, gx - e, gy) - alt(m, gx + e, gy)) * k, (alt(m, gx, gy + e) - alt(m, gx, gy - e)) * k, 1));
}
// Dónde da el rayo (o, d) entre t0 y t1; 0 si no da.
static int traza(const Malla *m, V o, V d, float t0, float t1, float *th) {
    float ox = (o.x - m->x0) * m->inv, oy = (m->y0 - o.y) * m->inv, dx = d.x * m->inv, dy = -d.y * m->inv, ix = fabsf(dx) > 1e-9f ? 1 / dx : 1e18f, iy = fabsf(dy) > 1e-9f ? 1 / dy : 1e18f;
    float a = -ox * ix, b = (m->w - 1 - ox) * ix, t = fmaxf(t0, fminf(a, b)), te = fminf(t1, fmaxf(a, b)); a = -oy * iy; b = (m->h - 1 - oy) * iy; t = fmaxf(t, fminf(a, b)); te = fminf(te, fmaxf(a, b));
    if (d.z < -1e-6f) t = fmaxf(t, (m->mx[m->nl - 1][0] - o.z) / d.z); else if (o.z + d.z * t > m->mx[m->nl - 1][0]) return 0;
    int L = m->nl > 6 ? m->nl - 5 : 0; const float eps = 1e-3f * m->p;
    for (int n = 0; t < te && n < 4000; n++) {
        const float s = (float)(1 << L); float gx = ox + dx * (t + eps), gy = oy + dy * (t + eps); int i = (int)(gx / s), j = (int)(gy / s);
        i = i < 0 ? 0 : i >= m->lw[L] ? m->lw[L] - 1 : i; j = j < 0 ? 0 : j >= m->lh[L] ? m->lh[L] - 1 : j;
        float tx = ((dx > 0 ? i + 1 : i) * s - ox) * ix, ty = ((dy > 0 ? j + 1 : j) * s - oy) * iy, ts = fminf(fminf(fabsf(dx) > 1e-9f ? tx : 1e18f, fabsf(dy) > 1e-9f ? ty : 1e18f), te);
        if (ts <= t) ts = t + eps;
        float zm = fminf(o.z + d.z * t, o.z + d.z * ts);
        if (zm > m->mx[L][(size_t)j * m->lw[L] + i]) { t = ts; if (L < m->nl - 1) { int ii = (int)((ox + dx * (t + eps)) / s), jj = (int)((oy + dy * (t + eps)) / s); if ((ii >> 1) != (i >> 1) || (jj >> 1) != (j >> 1)) L++; } continue; }
        if (L) { L--; continue; }
        const float *z = m->z + (size_t)j * m->w + i; float A = z[0], B = z[1] - z[0], C = z[m->w] - z[0], D = z[m->w + 1] - z[1] - z[m->w] + z[0];
        float u = ox + dx * t - i, v = oy + dy * t - j, zz = o.z + d.z * t;   // f(s) = altura − rayo, de segundo grado
        float q2 = D * dx * dy, q1 = B * dx + C * dy + D * (u * dy + v * dx) - d.z, q0 = A + B * u + C * v + D * u * v - zz, l = ts - t, r = -1;
        if (q0 >= 0) r = 0;
        else if (fabsf(q2) < 1e-9f) { if (fabsf(q1) > 1e-12f) r = -q0 / q1; }
        else { float di = q1 * q1 - 4 * q2 * q0; if (di >= 0) { di = sqrtf(di); float k = -0.5f * (q1 + (q1 > 0 ? di : -di)), r1 = k / q2, r2 = fabsf(k) > 1e-20f ? q0 / k : -1; if (r1 > r2) { float w = r1; r1 = r2; r2 = w; } r = r1 >= 0 ? r1 : r2; } }
        if (r >= 0 && r <= l + eps) { *th = t + r; return 1; }
        t = ts;
    }
    return 0;
}
static int choca(V o, V d, float t0, float t1, float *th, int *cual) {   // la malla más cercana en la que da
    int si = 0; for (int i = 0; i < NMA; i++) { float t; if (traza(MA + i, o, d, t0, si ? *th : t1, &t)) { *th = t; *cual = i; si = 1; } } return si;
}

// ---- Texturas ----
static void reduce(Tex *t) {
    for (t->n = 1; t->n < 13 && (t->w[t->n - 1] > 1 || t->h[t->n - 1] > 1); t->n++) {
        int L = t->n, W = t->w[L - 1], H = t->h[L - 1], w = W > 1 ? W / 2 : 1, h = H > 1 ? H / 2 : 1, k = t->k; t->w[L] = w; t->h[L] = h; t->p[L] = malloc((size_t)w * h * k); const uint8_t *a = t->p[L - 1];
        #pragma omp parallel for
        for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) for (int c = 0; c < k; c++) {
            int x = 2 * i, y = 2 * j, x1 = x + 1 < W ? x + 1 : x, y1 = y + 1 < H ? y + 1 : y;
            float s = 0; const int q[4][2] = {{x, y}, {x1, y}, {x, y1}, {x1, y1}}; for (int n = 0; n < 4; n++) { float f = a[((size_t)q[n][1] * W + q[n][0]) * k + c]; s += f * f; }
            t->p[L][((size_t)j * w + i) * k + c] = (uint8_t)(sqrtf(s / 4) + 0.5f);
        }
    }
}
static inline int espejo(int i, int n) { i %= 2 * n; if (i < 0) i += 2 * n; return i < n ? i : 2 * n - 1 - i; }
static void nivel(const Tex *t, int L, float u, float v, float *r, int rep) {   // u, v de 0 a 1
    int w = t->w[L], h = t->h[L], k = t->k; float x = u * w - 0.5f, y = v * h - 0.5f; int i = (int)floorf(x), j = (int)floorf(y); x -= i; y -= j;
    int i0, i1, j0, j1; if (rep) { i0 = espejo(i, w); i1 = espejo(i + 1, w); j0 = espejo(j, h); j1 = espejo(j + 1, h); } else { i0 = i < 0 ? 0 : i >= w ? w - 1 : i; i1 = i + 1 < 0 ? 0 : i + 1 >= w ? w - 1 : i + 1; j0 = j < 0 ? 0 : j >= h ? h - 1 : j; j1 = j + 1 < 0 ? 0 : j + 1 >= h ? h - 1 : j + 1; }
    const uint8_t *a = t->p[L] + ((size_t)j0 * w + i0) * k, *b = t->p[L] + ((size_t)j0 * w + i1) * k, *c = t->p[L] + ((size_t)j1 * w + i0) * k, *d = t->p[L] + ((size_t)j1 * w + i1) * k;
    for (int n = 0; n < k; n++) { float f = (LIN8[a[n]] * (1 - x) + LIN8[b[n]] * x) * (1 - y) + (LIN8[c[n]] * (1 - x) + LIN8[d[n]] * x) * y; r[n] = f; }
}
static void toma(const Tex *t, float u, float v, float lod, float *r, int rep) {
    lod = lim(lod, 0, t->n - 1.001f); int L = (int)lod; float f = lod - L, b[4]; nivel(t, L, u, v, r, rep); if (f > 0.02f) { nivel(t, L + 1, u, v, b, rep); for (int n = 0; n < t->k; n++) r[n] += (b[n] - r[n]) * f; }
}
static inline float luz3(const float *c) { return 0.25f * c[0] + 0.60f * c[1] + 0.15f * c[2]; }

// ---- La luz, el cielo, el aire y las nubes ----
static V SOL, C_SOL, C_CIE, C_LUC, C_HOR, C_SUE, LAMP; static float NO, TT, ALBA;   // C_LUC: lo que el cielo ilumina, menos azul que él
static V cielo(V d) {
    float z = fmaxf(d.z, 0), s = fmaxf(0, pe(d, SOL)); V h = mix3(C_HOR, por(v3(1.0f, 0.52f, 0.26f), 0.55f), ALBA * 0.8f * powf(s, 3));
    V c = mix3(h, C_CIE, 1 - powf(1 - z, 5));
    c = mas(c, por(C_SOL, (1 - NO) * (0.020f * powf(s, 12) + 0.06f * powf(s, 200)) + NO * (0.10f * powf(s, 900) + 6.0f * paso(0.99991f, 0.99996f, s))));
    if (NO > 0.02f && d.z > 0.02f) { float a = atan2f(d.x, d.y) * 210, b = asinf(lim(d.z, -1, 1)) * 210; int i = (int)floorf(a), j = (int)floorf(b); float e = azar(i, j, 9); if (e > 0.975f) { float x = a - i - 0.5f, y = b - j - 0.5f; c = mas(c, por(v3(0.8f, 0.88f, 1.0f), NO * 0.30f * (e - 0.975f) / 0.025f * paso(0.02f, 0.2f, d.z) * expf(-(x * x + y * y) * 22))); } }
    return c;
}
#define NN 2048
static float *NUB;   // el dibujo de las nubes, sin decidir aún cuánto cubren, en una rejilla de 24 m: calcularlo en cada paso de cada rayo era lo que más tardaba
static float dibujo_nubes(float x, float y) { x /= 2600; y /= 2600; return 0.62f * fbm(x + 3.1f, y + 8.7f, 1.5f, 4) + 0.38f * fbm(x * 3.1f, y * 3.1f, 4.5f, 5); }
static void siembra(void) {
    NUB = malloc(sizeof(float) * NN * NN);
    #pragma omp parallel for schedule(dynamic, 16)
    for (int j = 0; j < NN; j++) for (int i = 0; i < NN; i++) NUB[(size_t)j * NN + i] = dibujo_nubes((i - NN / 2) * 24.0f, (j - NN / 2) * 24.0f);
}
static float denso(float x, float y, const Cuadro *q) {   // cuánta nube hay encima de un punto (0 a 1)
    x -= q->nubex; y -= q->nubey; float u = x / 24 + NN / 2, v = y / 24 + NN / 2, f;
    if (NUB && u >= 0 && v >= 0 && u < NN - 1.01f && v < NN - 1.01f) { int i = (int)u, j = (int)v; const float *z = NUB + (size_t)j * NN + i; u -= i; v -= j; f = (z[0] * (1 - u) + z[1] * u) * (1 - v) + (z[NN] * (1 - u) + z[NN + 1] * u) * v; }
    else f = dibujo_nubes(x, y);
    return paso(0.72f - 0.42f * q->nubes, 0.90f - 0.42f * q->nubes, f);
}
static V aire(const Cuadro *q, V c, V o, V d, float t) {   // lo lejano se va al color del cielo, y la niebla se queda abajo
    const float H = 1500, D0 = 0.000055f; float z0 = expf(-fmaxf(o.z, 0) / H), z1 = expf(-fmaxf(o.z + d.z * t, 0) / H), m = fabsf(d.z) > 1e-3f ? D0 * H * (z0 - z1) / d.z : D0 * z0 * t, s = fmaxf(0, pe(d, SOL)), cerca = expf(-fmaxf(t - 30000, 0) / 60000);   // lo más lejano, del color del horizonte: si no, donde acaba el mar se ve una raya
    V h = mix3(mix3(C_HOR, C_CIE, 0.35f * cerca), por(v3(1.0f, 0.58f, 0.32f), 0.50f), (1 - NO) * ALBA * 0.8f * powf(s, 3)); m *= q->bruma;
    V k = v3(expf(-m * 0.72f), expf(-m), expf(-m * 1.45f)); c = v3(c.x * k.x + h.x * (1 - k.x), c.y * k.y + h.y * (1 - k.y), c.z * k.z + h.z * (1 - k.z));
    if (q->niebla > 0) { const float B = 1235, G = 85, E = 0.0011f; float a = expf(-fmaxf(o.z - B, -60) / G), b = expf(-fmaxf(o.z + d.z * t - B, -60) / G), n = fabsf(d.z) > 1e-3f ? E * G * (b - a) / -d.z : E * a * t; c = mix3(c, mas(por(C_HOR, 0.75f), por(C_SOL, 0.035f)), 1 - expf(-fmaxf(n, 0) * q->niebla)); }
    return c;
}
// ---- La ceniza: la columna de la boca y la nube que baja pegada a la ladera. Cada forma dice cuántos metros por dentro está un punto (negativo,
// fuera); encima, bultos de coliflor. El rayo salta lo que queda lejos y solo mira despacio el borde. ----
static V BOCA, FLU; static float FAMP;
static float suelo_en(float x, float y) {
    for (int i = 0; i < NMA; i++) { const Malla *m = MA + i; float gx = (x - m->x0) * m->inv, gy = (m->y0 - y) * m->inv; if (gx > 1 && gy > 1 && gx < m->w - 2 && gy < m->h - 2) return fmaxf(alt(m, gx, gy), fmaxf(MAR, -50)); }
    return 0;
}
static float f_flujo(const Cuadro *q, V p) {
    if (q->flujo <= 0) return -1e6f; float x = p.x - BOCA.x, y = p.y - BOCA.y, s = x * FLU.x + y * FLU.y, c = fabsf(x * FLU.y - y * FLU.x), e = q->flujo - s, W = 420 + q->fluancho * fmaxf(s, 0), k = c / W;
    float f = fminf(fminf(e, s + 420), W - c), H0 = 330 + 0.115f * q->flujo; if (f < -FAMP) return f; if (f <= 0) return fminf(f, 40 - (p.z - suelo_en(p.x, p.y)));
    float L = 900, n = fminf(e / L, 1), m = fminf((s + 420) / 700, 1), H = H0 * (0.72f + 0.28f * paso(0, 2600, e)) * sqrtf(1 - (1 - n) * (1 - n)) * sqrtf(1 - (1 - m) * (1 - m)) * sqrtf(1 - k * k * k * k); return H - (p.z - suelo_en(p.x, p.y));
}
static float f_pluma(const Cuadro *q, V p) {
    if (q->pluma <= 0) return -1e6f; const float z0 = p.z - BOCA.z, z = lim(z0, 0, q->pluma), k = z / q->pluma, k2 = k * k, ax = -0.10f * z - z * z * 2.2e-5f, ay = -0.03f * z;   // el alisio la inclina hacia el oeste
    float R = q->plumag * (170 + 0.20f * z + z * z * 1.6e-5f) * sqrtf(fmaxf(1 - k2 * k2 * k2, 0)), f = R - hypotf(p.x - BOCA.x - ax, p.y - BOCA.y - ay); return fminf(f, fminf(z0 + 150, q->pluma - z0));
}
static float bultos(V p, int n) {   // redondos por fuera y con surcos: una coliflor
    float s = 0, a = 0.5f, q = 0; { const float u = ruido3(p.x * 0.7f + 11, p.y * 0.7f, p.z * 0.7f), v = ruido3(p.x * 0.7f, p.y * 0.7f + 17, p.z * 0.7f); p.x += 0.9f * (u - 0.5f); p.y += 0.9f * (v - 0.5f); }
    for (int i = 0; i < n; i++) { s += a * fabsf(2 * ruido3(p.x, p.y, p.z) - 1); q += a; p = v3(p.x * 2.13f + 5.3f, p.y * 2.13f + 1.7f, p.z * 2.13f + 9.1f); a *= 0.50f; } return s / q;
}
static float ceniza_en(const Cuadro *q, V p, int n, int *cual) {   // metros por dentro, ya con sus bultos
    float a = f_flujo(q, p), b = f_pluma(q, p); if (a < -FAMP && b < -FAMP) return fmaxf(a, b);
    if (a >= b) { *cual = 0; float av = 0.80f * q->flujo; V r = v3((p.x - FLU.x * av) / 410, (p.y - FLU.y * av) / 410, (p.z - 30 * TT) / 360); return a + FAMP * (2.3f * bultos(r, n) - 1.2f); }
    *cual = 1; float z = fmaxf(p.z - BOCA.z, 0), e = 1 / (260 + 0.22f * z), k = fminf(1.6f, (110 + 0.13f * z) / FAMP); V r = v3((p.x - BOCA.x) * e, (p.y - BOCA.y) * e, 4.0f * logf(1 + z / 1000) - TT * 0.42f); return b + FAMP * k * (2.2f * bultos(r, n) - 1.2f);
}
static float tapa_sol(const Cuadro *q, V p) {   // la sombra que echa la ceniza sobre la tierra
    if (q->flujo <= 0 && q->pluma <= 0) return 1; float m = -1e6f; for (int i = 0; i < 6; i++) { static const float D[6] = {60, 260, 600, 1100, 1900, 3000}; V r = mas(p, por(SOL, D[i])); m = fmaxf(m, fmaxf(f_flujo(q, r), f_pluma(q, r))); } return 1 - 0.85f * paso(-120, 160, m);
}
static V ceniza(const Cuadro *q, V o, V d, float t, V c) {
    if (q->flujo <= 0 && q->pluma <= 0) return c;
    // La caja que lo contiene todo.
    float A = fmaxf(q->flujo, 0), W = 330 + q->fluancho * A + 300, ex = BOCA.x + FLU.x * (A + 300), ey = BOCA.y + FLU.y * (A + 300), Rp = q->pluma > 0 ? q->plumag * (170 + 0.27f * q->pluma) + 0.10f * q->pluma + q->pluma * q->pluma * 2.2e-5f + 400 : 0, m = fmaxf(W, Rp);
    V a = v3(fminf(BOCA.x, ex) - m, fminf(BOCA.y, ey) - m, 0), b = v3(fmaxf(BOCA.x, ex) + m, fmaxf(BOCA.y, ey) + m, BOCA.z + fmaxf(q->pluma, 1200) + 300); float t0 = 0, t1 = fminf(t, 40000);
    for (int i = 0; i < 3; i++) { float O = (&o.x)[i], D = (&d.x)[i], u = ((&a.x)[i] - O) / (fabsf(D) > 1e-9f ? D : 1e-9f), v = ((&b.x)[i] - O) / (fabsf(D) > 1e-9f ? D : 1e-9f); t0 = fmaxf(t0, fminf(u, v)); t1 = fminf(t1, fmaxf(u, v)); }
    if (t1 <= t0) return c;
    float T = 1, s = t0 + 25 * azar((int)(d.x * 9e4f), (int)(d.y * 9e4f), (int)(d.z * 9e4f)), t2 = -1; V S = v3(0, 0, 0);
    for (int n = 0; s < t1 && n < 260 && T > 0.02f; n++) {
        V p = mas(o, por(d, s)); int cual = 0; float g = ceniza_en(q, p, 5, &cual);
        if (g <= 0) { s += fmaxf(14, -g * 0.45f); continue; }
        const float ds = 24; if (t2 < 0) t2 = s; int o2; float l1 = ceniza_en(q, mas(p, por(SOL, 55)), 3, &o2), l2 = fmaxf(f_flujo(q, mas(p, por(SOL, 330))), f_pluma(q, mas(p, por(SOL, 330)))), k = 1 - expf(-fminf(g / 45, 1) * ds * 0.040f);
        float li = lim(0.42f - (l1 - g) / 105, 0.03f, 1) * (0.35f + 0.65f * expf(-fmaxf(l2, 0) / 260)), h = cual ? 400 : p.z - suelo_en(p.x, p.y), al = cual ? 0.30f / q->plumac : 0.135f;
        V alb = cual ? v3(al, al * 0.965f, al * 0.92f) : v3(al * 1.04f, al * 0.94f, al * 0.84f), lz = mas(por(C_SOL, 0.42f * li), por(C_LUC, 0.55f + 0.75f * paso(0, 900, h) * li)); V em = v3(0, 0, 0);
        if (q->brasa > 0 && !cual) { float e = q->flujo - ((p.x - BOCA.x) * FLU.x + (p.y - BOCA.y) * FLU.y), av = 0.80f * q->flujo, r = fbm((p.x - FLU.x * av) / 260, (p.y - FLU.y * av) / 260, p.z / 170 - TT * 0.7f, 3), v = q->brasa * expf(-fmaxf(h, 0) / 105) * (0.18f + 0.82f * expf(-e / 900)) * paso(0.48f, 0.74f, r); em = v3(3.0f * v, 0.74f * v, 0.10f * v); }
        S = mas(S, por(mas(mul(alb, lz), em), T * k)); T *= 1 - k; s += ds;
    }
    if (T > 0.999f) return c; return mas(por(c, T), por(aire(q, por(S, 1 / (1 - T)), o, d, t2), 1 - T));
}
static int sombra(V p, V n, V l) { float t; int c; return choca(mas(p, mas(por(n, 0.25f + 0.55f * (1 - n.z)), por(l, 0.15f))), l, 0.05f, 6000, &t, &c); }
static inline float visto(V p) {   // la parte de cielo que ve un punto de la malla fina
    if (!VISTA) return 0.8f; float x = (p.x - MA[0].x0) * MA[0].inv / 4, y = (MA[0].y0 - p.y) * MA[0].inv / 4; if (x < 0 || y < 0 || x >= VW - 1 || y >= VH - 1) return 0.8f;
    int i = (int)x, j = (int)y; float u = x - i, v = y - j; const uint8_t *a = VISTA + (size_t)j * VW + i; return ((a[0] * (1 - u) + a[1] * u) * (1 - v) + (a[VW] * (1 - u) + a[VW + 1] * u) * v) / 255.0f;
}
// La piel de una pared: la textura de la cara que mira hacia donde mira la roca, con el grano de cerca y su propio relieve.
static void trama(const Tex *t, float u, float v, float lod, float *r, float *gu, float *gv) {   // el color y cuánto cambia (en claro/oscuro) a los lados
    float e = fmaxf(exp2f(fmaxf(lod, 0)), 1) / t->w[0], e2 = e * t->w[0] / t->h[0], a[4], b[4]; lod = fmaxf(lod, 0); toma(t, u, v, lod, r, 1); float k = 1 / (0.05f + luz3(r));
    toma(t, u - e, v, lod, a, 1); toma(t, u + e, v, lod, b, 1); *gu = (luz3(b) - luz3(a)) * k; toma(t, u, v - e2, lod, a, 1); toma(t, u, v + e2, lod, b, 1); *gv = (luz3(a) - luz3(b)) * k;
}
static V piel(const Cuadro *q, V p, V *n, float pie) {
    static float MG[4]; if (GRANO.n && MG[0] == 0) toma(&GRANO, 0.5f, 0.5f, 12, MG, 1);
    V c = v3(0, 0, 0), nn = *n, T = v3(0, 0, 0); float sp = 0, nh = sqrtf(n->x * n->x + n->y * n->y) + 1e-6f, gu = 0, gv = 0, P[4], mp = 0, r[4], a, b;
    for (int i = 0; i < NCA; i++) { P[i] = powf(fmaxf(0.02f, (n->x * CARA[i].n.x + n->y * CARA[i].n.y) / nh), 9); mp = fmaxf(mp, P[i]); }
    for (int i = 0; i < NCA; i++) {
        const Cara *f = CARA + i; const float w = P[i]; if (w < 0.06f * mp) continue;
        V x = men(p, f->c); float h = pe(x, f->u); trama(&f->t, 0.5f + h / f->m, 0.5f - x.z / (f->m * f->t.h[0] / f->t.w[0]), log2f(fmaxf(pie * f->t.w[0] / f->m, 0.01f)), r, &a, &b); V s = v3(r[0], r[1], r[2]); gu += w * a; gv += w * b;
        // El grano, en los ejes de esa cara; y a menos de unos metros, otra vez nueve veces más pequeño: el granito se parece a sí mismo.
        for (int k = 0; k < 2 && GRANO.n; k++) {
            float g = k ? 1 - paso(0.010f, 0.060f, pie) : 1, m = k ? GM / 9 : GM; if (g < 0.01f) break;
            trama(&GRANO, h / m + 0.37f * k, -p.z / (m * GRANO.h[0] / GRANO.w[0]) + 0.21f * k, log2f(fmaxf(pie * GRANO.w[0] / m, 0.01f)), r, &a, &b);
            s = mul(s, v3(1 + g * (r[0] / MG[0] - 1), 1 + g * (r[1] / MG[1] - 1), 1 + g * (r[2] / MG[2] - 1))); g *= k ? 0.3f : 0.2f + 0.8f * paso(0.010f, 0.060f, pie); gu += w * g * a; gv += w * g * b;
        }
        c = mas(c, por(s, w)); T = mas(T, por(f->u, w)); sp += w;
    }
    if (sp < 1e-12f) return v3(0.30f, 0.29f, 0.27f);
    c = por(c, 1 / sp); gu /= sp; gv /= sp; T = uni(T);
    // Lo oscuro de la textura es hondo: inclina la normal (de cerca, menos: el grano de la foto no es relieve).
    float k = 1.1f * q->relieve * (0.45f + 0.55f * paso(0.10f, 0.55f, pie)); *n = uni(mas(nn, mas(por(T, -k * lim(gu, -0.8f, 0.8f)), v3(0, 0, -k * lim(gv, -0.8f, 0.8f))))); return c;
}
static V tierra(V p, float pie) {   // el color del suelo, visto desde el satélite
    float r[4]; toma(&SUELO, (p.x - SX) / (SP * SUELO.w[0]), (SY - p.y) / (SP * SUELO.h[0]), log2f(fmaxf(pie / SP, 0.01f)), r, 0); return v3(r[0], r[1], r[2]);
}
static V agua(const Cuadro *q, V o, V d, float t, float pix) {
    V p = mas(o, por(d, t)); float pie = t * pix / fmaxf(fabsf(d.z), 0.05f); V base = p.x < SX || p.y > SY || p.x > SX + SP * SUELO.w[0] || p.y < SY - SP * SUELO.h[0] ? MARCO : tierra(p, pie), n = v3(0, 0, 1); float r = 0.10f;
    for (int i = 0; i < 5; i++) {   // olas: cada octava se apaga cuando ya no cabe en un píxel, y lo que se apaga ensancha el brillo
        static const float LAM[5] = {46, 21, 9.5f, 4.2f, 1.9f}, AM[5] = {0.020f, 0.030f, 0.042f, 0.050f, 0.055f}; float l = LAM[i], k = 1 - paso(0.20f, 0.75f, pie / l), v = 1.25f * sqrtf(l);
        if (k > 0) { float x = p.x / l + 0.31f * i, y = p.y / l, w = TT * v / l, a = ruido3(x + w * 0.8f, y - w * 0.4f, 3.7f * i), bx = ruido3(x + w * 0.8f + 0.25f, y - w * 0.4f, 3.7f * i), by = ruido3(x + w * 0.8f, y - w * 0.4f + 0.25f, 3.7f * i); n.x -= 4 * AM[i] * k * (bx - a) * 2.2f; n.y -= 4 * AM[i] * k * (by - a) * 2.2f; }
        r += (1 - k) * AM[i] * 0.9f;
    }
    n = uni(n); float co = fmaxf(0.02f, -pe(d, n)), F = 0.02f + 0.98f * powf(1 - co, 5) * 0.85f; V R = men(d, por(n, 2 * pe(d, n))); if (R.z < 0.02f) R.z = 0.02f; R = uni(R);
    float s = sombra(p, v3(0, 0, 1), SOL) ? 0 : 1; if (q->nubes > 0) s *= 1 - 0.8f * denso(p.x + SOL.x / SOL.z * q->nubez, p.y + SOL.y / SOL.z * q->nubez, q);
    s *= tapa_sol(q, p);
    V H = uni(men(SOL, d)); float hh = fmaxf(0, pe(H, n)), e2 = r * r, k = e2 / (3.14159f * powf(hh * hh * (e2 - 1) + 1, 2));
    V c = mul(base, mas(por(C_SOL, 0.92f * s * fmaxf(SOL.z, 0) / 3.14159f), por(C_CIE, 0.80f))); c = mas(por(c, 1 - F), por(cielo(R), F)); return mas(c, por(C_SOL, s * fminf(k, 60) * 0.0065f));
}
static V suelo(const Cuadro *q, V o, V d, float t, int cual, float pix) {
    V p = mas(o, por(d, t)); const Malla *m = MA + cual; float pie = t * pix; V n = normal(m, p, fmaxf(0.75f, 0.7f * pie * m->inv)), g = n, c; int cl = 0; float ti = 0.5f, ao = 0.8f;
    if (cual == 0) { int i = (int)((p.x - m->x0) * m->inv + 0.5f), j = (int)((m->y0 - p.y) * m->inv + 0.5f); if (CLASE && i >= 0 && j >= 0 && i < m->w && j < m->h) { cl = CLASE[(size_t)j * m->w + i]; ti = TINTE[(size_t)j * m->w + i] / 255.0f; } ao = visto(p); }
    if (cl == 1) {   // un árbol: más oscuro abajo, con las ramas
        float h = ti * 4 - floorf(ti * 4), k = floorf(ti * 4) / 3, l = paso(2.5f, 11, pie); h = mezcla(h, 0.70f, l); k = mezcla(k, 0.5f, 0.8f * l); float r = ruido3(p.x * 0.9f, p.y * 0.9f, p.z * 0.5f) - 0.5f;
        n = uni(mas(n, por(v3(r, ruido3(p.y * 0.9f, p.z * 0.5f, p.x * 0.9f) - 0.5f, r), 0.55f * (1 - paso(0.6f, 3.0f, pie)))));
        c = por(mix3(VER[0], VER[1], k), 1 + 0.7f * r); ao *= 0.30f + 0.70f * h;
        V b = tierra(p, fmaxf(pie, 28)); c = mul(c, v3(mezcla(1, lim(b.x / FOR.x, 0.5f, 1.7f), 0.75f), mezcla(1, lim(b.y / FOR.y, 0.5f, 1.7f), 0.75f), mezcla(1, lim(b.z / FOR.z, 0.5f, 1.7f), 0.75f)));   // y las manchas de verdad
    } else {
        c = tierra(p, fmaxf(pie, 2)); float f = 0.80f + 0.40f * fbm(p.x * 0.11f, p.y * 0.11f, p.z * 0.05f, 4); c = por(c, f);
        float w = (1 - paso(0.60f, 0.82f, n.z)) * q->piel; if (w > 0.01f && NCA) { V k = n, r = piel(q, p, &k, pie); c = mix3(c, r, w); n = uni(mix3(n, k, w)); }
        if (cl == 2) { V R = v3(d.x, d.y, fabsf(d.z)); c = mas(por(c, 0.5f), por(cielo(R), 0.0f)); }
    }
    float nl = pe(n, SOL), gl = pe(g, SOL), s = nl > 0 && gl > -0.05f && !sombra(p, g, SOL) ? 1 : 0; if (s > 0 && q->nubes > 0) s *= 1 - 0.8f * denso(p.x + SOL.x / fmaxf(SOL.z, 0.1f) * (q->nubez - p.z), p.y + SOL.y / fmaxf(SOL.z, 0.1f) * (q->nubez - p.z), q);
    if (s > 0) s *= tapa_sol(q, p);
    if (q->cenizal > 0) { float g = lim(q->cenizal * (0.55f + 0.75f * paso(0, 900, p.z)) * (0.55f + 0.9f * fbm(p.x * 0.004f, p.y * 0.004f, 2.5f, 4)), 0, 0.94f), v = 0.16f + 0.10f * ruido3(p.x * 0.02f, p.y * 0.02f, 1.5f); c = mix3(c, v3(v, v * 0.97f, v * 0.92f), g); }
    V amb = mas(por(C_LUC, ao * (0.62f + 0.38f * n.z)), por(C_SUE, 0.55f * (1 - 0.6f * n.z) * fmaxf(ao, 0.25f)));
    V luz = mas(por(C_SOL, s * fmaxf(nl, 0) / 3.14159f), amb);
    if (q->lampara > 0) { V l = men(LAMP, p); float r2 = pe(l, l); l = por(l, 1 / sqrtf(r2 + 1e-6f)); luz = mas(luz, por(v3(1.0f, 0.93f, 0.78f), q->lampara * fmaxf(0.15f, pe(n, l)) / (6 + r2))); }
    if (cual == 0 && MAR > -1e8f) { float h = p.z - MAR; c = mix3(mul(c, v3(0.72f, 0.72f, 0.70f)), c, paso(0, 1.2f, h)); }
    V col = mul(c, luz);
    if (cl == 2) { V R = v3(d.x, d.y, fabsf(d.z)); float F = 0.03f + 0.97f * powf(1 - fabsf(d.z), 5); col = mas(por(col, 1 - F), por(cielo(R), F)); }
    return col;
}
static V nube(const Cuadro *q, V o, V d, float t, V c) {   // las nubes, entre su base y 420 m más arriba
    if (q->nubes <= 0 || fabsf(d.z) < 0.02f) return c; const float B = q->nubez, H = 420; float a = (B - o.z) / d.z, b = (B + H - o.z) / d.z; if (a > b) { float w = a; a = b; b = w; } a = fmaxf(a, 0); b = fminf(b, t); if (b <= a) return c;
    float T = 1; V s = v3(0, 0, 0); const int N = 14; float dt = (b - a) / N, j = azar((int)(d.x * 9e4f), (int)(d.y * 9e4f), NCUADRO);
    for (int i = 0; i < N && T > 0.02f; i++) {
        V p = mas(o, por(d, a + (i + j) * dt)); float h = (p.z - B) / H, g = denso(p.x, p.y, q) - 0.16f - 0.9f * h * h; if (g <= -0.25f) continue; g += 0.42f * (fbm(p.x * 0.0052f, p.y * 0.0052f, p.z * 0.0072f, 4) - 0.5f); if (g <= 0) continue;
        float e = fminf(g * 3, 1) * dt * 0.0085f, k = 1 - expf(-e), l = denso(p.x + SOL.x * 260, p.y + SOL.y * 260, q); V lz = mas(por(C_SOL, (0.34f - 0.20f * l * (1 - h)) * (0.55f + 0.45f * h)), por(C_CIE, 1.1f)); s = mas(s, por(lz, T * k * 0.62f)); T *= 1 - k;
    }
    if (T > 0.999f) return c;
    return mas(por(c, T), por(aire(q, por(s, 1 / (1 - T)), o, d, a), 1 - T));   // el aire de delante, solo sobre lo que tapa la nube
}

static void prepara(Cuadro *q) {
    if (q->nubes > 0 && !NUB) siembra();
    float a = q->solaz * 0.0174533f, e = q->solel * 0.0174533f; SOL = v3(sinf(a) * cosf(e), cosf(a) * cosf(e), sinf(e)); NO = q->noche; TT = q->t; ALBA = 1 - paso(4, 26, q->solel);
    V dia = mix3(v3(3.05f, 2.90f, 2.62f), v3(3.0f, 1.62f, 0.74f), ALBA), cie = mix3(v3(0.135f, 0.235f, 0.420f), v3(0.125f, 0.165f, 0.265f), ALBA), hor = mix3(v3(0.46f, 0.55f, 0.66f), v3(0.44f, 0.40f, 0.42f), ALBA);
    C_SOL = por(mix3(dia, v3(0.085f, 0.105f, 0.150f), NO), q->sol); C_CIE = por(mix3(cie, v3(0.0060f, 0.0095f, 0.0200f), NO), q->cielo); C_HOR = por(mix3(hor, v3(0.0150f, 0.0200f, 0.0330f), NO), q->cielo);
    BOCA = v3(q->bocax, q->bocay, q->bocaz); FLU = v3(sinf(q->flurum * 0.0174533f), cosf(q->flurum * 0.0174533f), 0); FAMP = 170;
    if (q->tizne > 0) { const float z = q->tizne; C_SOL = por(C_SOL, 1 - 0.94f * z); C_CIE = mix3(C_CIE, v3(0.030f, 0.026f, 0.024f), 0.92f * z); C_HOR = mix3(C_HOR, v3(0.085f, 0.062f, 0.048f), 0.88f * z); }
    float g = 1.12f * (0.25f * C_CIE.x + 0.60f * C_CIE.y + 0.15f * C_CIE.z); C_LUC = mix3(C_CIE, v3(g, g, g), 0.42f);
    C_SUE = mix3(mul(v3(0.060f, 0.068f, 0.046f), por(C_SOL, 0.32f * fmaxf(SOL.z, 0.1f))), por(C_CIE, 0.25f), 0.35f); LAMP = v3(q->lx, q->ly, q->lz);
    if (q->lampara > 0) { halo(LAMP, por(v3(1.0f, 0.92f, 0.74f), 1.5f * q->halo_), 1.2f, 3.2f); punto("lampara", LAMP); }
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    // Las planchas pegadas (la primera, encima): si tapan del todo, el relieve ni se mira.
    V pl = v3(0, 0, 0); float ve = 1, tp = 1e9f;
    if (q->pega > 0) for (int i = 0; i < NPE; i++) {
        const Cara *f = PEGA + i; float dn = pe(d, f->n); if (dn > -0.02f) continue; float t = pe(men(f->c, o), f->n) / dn; if (t < 0.05f) continue; V p = men(mas(o, por(d, t)), f->c);
        float alto = f->m * f->t.h[0] / f->t.w[0], u = 0.5f + pe(p, f->u) / f->m, v = 0.5f - p.z / alto; if (u <= 0 || v <= 0 || u >= 1 || v >= 1) continue;
        float r[4]; toma(&f->t, u, v, log2f(fmaxf(t * pix * f->t.w[0] / f->m, 0.01f)), r, 0); float al = lim(powf(r[3], 1 / 2.2f), 0, 1) * q->pega; if (f->nombre[0] == '_') al *= 1 - paso(7, 26, t); if (al <= 0) continue;
        V c = aire(q, v3(r[0], r[1], r[2]), o, d, t); pl = mas(pl, por(c, ve * al)); ve *= 1 - al; tp = fminf(tp, t); if (ve < 0.004f) break;
    }
    if (ve < 0.004f) { *prof = tp; return pl; }
    float t = 1e9f; int cual = 0; V c; int si = choca(o, d, 0.05f, 60000, &t, &cual);
    if (MAR > -1e8f && d.z < -1e-5f) { float w = (MAR - o.z) / d.z; if (w > 0 && (!si || w < t)) { t = w; si = 2; } }
    if (si == 2) c = aire(q, agua(q, o, d, t, pix), o, d, t); else if (si) c = aire(q, suelo(q, o, d, t, cual, pix), o, d, t); else { t = 1e9f; c = aire(q, cielo(d), o, d, 0); }
    c = nube(q, o, d, t, ceniza(q, o, d, t, c)); *prof = ve < 1 ? fminf(tp, t) : t; return mas(por(c, ve), pl);
}

// ---- Los datos ----
static void *lee(const char *dir, const char *f, size_t n) {
    char r[600]; snprintf(r, sizeof r, "%s/%s", dir, f); FILE *a = fopen(r, "rb"); void *p = malloc(n); if (!a || fread(p, 1, n, a) != n) { fprintf(stderr, "no puedo leer %s (%zu bytes)\n", r, n); exit(1); } fclose(a); return p;
}
static void vista(void) {   // cuánto cielo ve cada punto: el horizonte en doce rumbos
    const Malla *m = MA; VW = m->w / 4; VH = m->h / 4; VISTA = malloc((size_t)VW * VH);
    #pragma omp parallel for schedule(dynamic, 8)
    for (int j = 0; j < VH; j++) for (int i = 0; i < VW; i++) {
        float gx = i * 4 + 1.5f, gy = j * 4 + 1.5f, z = alt(m, gx, gy) + 0.5f, s = 0;
        for (int k = 0; k < 12; k++) { float a = (k + 0.5f) * 0.5235988f, cx = cosf(a), cy = sinf(a), h = 0; for (float r = 5; r < 1300 * m->inv; r *= 1.55f) { float x = gx + cx * r, y = gy + cy * r; if (x < 0 || y < 0 || x > m->w - 1 || y > m->h - 1) break; h = fmaxf(h, (alt(m, x, y) - z) / (r * m->p)); } s += 1 / (1 + h * h); }
        VISTA[(size_t)j * VW + i] = (uint8_t)(s / 12 * 255 + 0.5f);
    }
}
static void cara(Cara *f, const char *dir, const char *ar, int w, int h, int k, float rumbo, V c, float m) {
    f->t.k = k; f->t.w[0] = w; f->t.h[0] = h; f->t.p[0] = lee(dir, ar, (size_t)w * h * k); reduce(&f->t); float a = rumbo * 0.0174533f; f->n = v3(sinf(a), cosf(a), 0); f->u = v3(-f->n.y, f->n.x, 0); f->c = c; f->m = m;   // u: hacia la derecha de quien la mira
}
static void inicia(void) {
    for (int i = 0; i < 256; i++) LIN8[i] = powf(i / 255.0f, 2.2f);
    const char *dir = getenv("MAQUETA_DATOS"); char ln[700], que[24], ar[200], no[24]; if (!dir) { fprintf(stderr, "falta MAQUETA_DATOS\n"); exit(1); }
    snprintf(ln, sizeof ln, "%s/paisaje.txt", dir); FILE *f = fopen(ln, "r"); if (!f) { fprintf(stderr, "no está %s/paisaje.txt\n", dir); exit(1); }
    while (fgets(ln, sizeof ln, f)) {
        int w, h; float a, b, c, d, e, g; if (sscanf(ln, "%23s", que) != 1 || que[0] == '#') continue; char *r = strstr(ln, que) + strlen(que);
        if (!strcmp(que, "malla") && sscanf(r, "%199s %d %d %f %f %f", ar, &w, &h, &a, &b, &c) == 6 && NMA < 3) { Malla *m = MA + NMA++; m->w = w; m->h = h; m->x0 = a; m->y0 = b; m->p = c; m->z = lee(dir, ar, sizeof(float) * (size_t)w * h); arma(m); }
        else if (!strcmp(que, "clase") && sscanf(r, "%199s", ar) == 1) CLASE = lee(dir, ar, (size_t)MA[0].w * MA[0].h);
        else if (!strcmp(que, "tinte") && sscanf(r, "%199s", ar) == 1) TINTE = lee(dir, ar, (size_t)MA[0].w * MA[0].h);
        else if (!strcmp(que, "suelo") && sscanf(r, "%199s %d %d %f %f %f", ar, &w, &h, &a, &b, &c) == 6) { SUELO.k = 3; SUELO.w[0] = w; SUELO.h[0] = h; SX = a; SY = b; SP = c; SUELO.p[0] = lee(dir, ar, (size_t)w * h * 3); reduce(&SUELO); float z[4]; toma(&SUELO, 0, 0, 0, z, 0); MARCO = v3(z[0], z[1], z[2]); }
        else if (!strcmp(que, "grano") && sscanf(r, "%199s %d %d %f", ar, &w, &h, &a) == 4) { GRANO.k = 3; GRANO.w[0] = w; GRANO.h[0] = h; GM = a; GRANO.p[0] = lee(dir, ar, (size_t)w * h * 3); reduce(&GRANO); }
        else if (!strcmp(que, "cara") && sscanf(r, "%199s %d %d %f %f %f %f %f", ar, &w, &h, &a, &b, &c, &d, &e) == 8 && NCA < 4) cara(CARA + NCA++, dir, ar, w, h, 3, a, v3(b, c, d), e);
        else if (!strcmp(que, "pegada") && sscanf(r, "%23s %199s %d %d %f %f %f %f %f", no, ar, &w, &h, &a, &b, &c, &d, &e) == 9 && NPE < 4) { strcpy(PEGA[NPE].nombre, no); cara(PEGA + NPE++, dir, ar, w, h, 4, a, v3(b, c, d), e); }
        else if (!strcmp(que, "mar") && sscanf(r, "%f", &a) == 1) MAR = a;
        else if (!strcmp(que, "verdes") && sscanf(r, "%f %f %f %f %f %f", &a, &b, &c, &d, &e, &g) == 6) { VER[0] = v3(a, b, c); VER[1] = v3(d, e, g); }
        else { fprintf(stderr, "paisaje.txt: no entiendo «%s»\n", ln); exit(1); }
    }
    fclose(f); vista();
    double s[3] = {0, 0, 0}; long n = 0; const Malla *m = MA;
    if (CLASE) for (int j = 0; j < m->h; j += 7) for (int i = 0; i < m->w; i += 7) if (CLASE[(size_t)j * m->w + i] == 1) { V c = tierra(v3(m->x0 + i * m->p, m->y0 - j * m->p, 0), 2); s[0] += c.x; s[1] += c.y; s[2] += c.z; n++; }
    FOR = n ? v3(s[0] / n + 1e-4, s[1] / n + 1e-4, s[2] / n + 1e-4) : v3(1, 1, 1);
}
