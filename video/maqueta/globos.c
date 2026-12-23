// Un hombre sentado en una silla que cuelga de cientos de globos de fiesta, en el cielo (el padre Adelir de Carli, corto 35): hasta mil elipsoides
// de látex, con su sombra y su transparencia, la silla, un mar de nubes con volumen y, debajo, la tierra vista desde un satélite o el mar. La silla está
// siempre en el origen y lo que cambia es la altura («alto») y lo recorrido («dx», «dy»). x al este, y al norte, z hacia arriba; metros. Con
// «datos» en el JSON, una carpeta con paisaje.txt y su línea «suelo archivo ancho alto x0 y0 paso» (RGBA; el canal alfa, cuánta agua hay).
#define CAMPOS(X) \
    X(ox, 0) X(oy, -40) X(oz, 4) X(cx, 0) X(cy, 0) X(cz, 6) X(fov, 30) X(giro, 0) X(expo, 1) \
    X(solaz, 250) X(solel, 20)   /* de dónde viene el sol (o la luna), como en una brújula, y a qué altura */ \
    X(noche, 0)     /* 1: de noche */ \
    X(gris, 0)      /* 1: cielo cubierto (debajo de las nubes) */ \
    X(alto, 5000)   /* la altura de la silla sobre el mar */ \
    X(dx, 0) X(dy, 0)   /* lo que lleva recorrido */ \
    X(nubes, 0.8) X(nubez, 1500) X(nubeh, 1100)   /* cuánto cubren, dónde empiezan y cuánto miden de alto */ \
    X(globos, 1000) X(viento, 1) X(talla, 1.5)    /* cuántos globos, cuánto se mecen y el tamaño del hombre, para que se le vea de lejos */ \
    X(hombre, 1) X(brazo, 0)     /* 0: en tierra, sin nadie; 1: al teléfono */ \
    X(movil, 0)     /* la luz del teléfono, de noche */ \
    X(cuerdas, 1) \
    X(pose, 0)      /* 1: sin silla, cae de espaldas (el aviador del corto 38); con globos 0 y cuerdas 0 */ \
    X(avion, 0) X(avx, 0) X(avy, 60) X(avz, 40) X(avr, 90)   /* un bombardero en llamas: su tamaño (0: no está), dónde (desde el hombre) y su rumbo */ \
    X(fuego, 0)     /* cuánta de esa luz le llega */
#include "base.h"

static V SOL, C_SOL, C_CIE, C_HOR, C_REB; static float NO, TT, ALBA, GR, NIE;   // NIE: la niebla de dentro de la nube, por metro
static float LIN8[256]; static uint8_t *SUE; static int SW, SH; static float SX, SY, SP;

// ---- El cielo ----
static V cielo(V d, int astro) {
    float z = fmaxf(d.z, 0), s = fmaxf(0, pe(d, SOL)); V h = mix3(C_HOR, por(v3(1.0f, 0.46f, 0.17f), 0.85f), (1 - NO) * ALBA * (0.25f + 0.75f * powf(s, 2)) * 0.8f), c = mix3(h, C_CIE, 1 - powf(1 - z, 4));
    if (astro) {
        c = mas(c, por(C_SOL, (1 - NO) * (0.030f * powf(s, 14) + 0.10f * powf(s, 260) + 3.0f * paso(0.99985f, 0.99995f, s))));
        if (NO > 0.02f) { c = mas(c, por(v3(0.80f, 0.86f, 1.0f), NO * (0.012f * powf(s, 40) + 0.05f * powf(s, 900) + 1.6f * paso(0.99984f, 0.99991f, s))));
            float a = atan2f(d.x, d.y) * 190, b = asinf(lim(d.z, -1, 1)) * 190; int i = (int)floorf(a), j = (int)floorf(b); float e = azar(i, j, 9); if (e > 0.972f && d.z > 0.01f) { float x = a - i - 0.5f, y = b - j - 0.5f; c = mas(c, por(v3(0.8f, 0.88f, 1.0f), NO * 0.45f * (e - 0.972f) / 0.028f * paso(0.01f, 0.15f, d.z) * expf(-(x * x + y * y) * 26))); } }
    }
    if (GR > 0) { float f = fbm(d.x / (z + 0.22f) * 1.3f + 0.01f * TT, d.y / (z + 0.22f) * 1.3f, 2.0f, 5); V g = por(v3(0.300f, 0.318f, 0.335f), (0.62f + 0.62f * f) * (0.72f + 0.28f * z)); c = mix3(c, g, GR); }
    return c;
}
#define NN 2048
static float *NUB;   // la altura de las nubes (0 a 1), en una rejilla de 20 m que se repite en espejo
static void siembra(void) {
    NUB = malloc(sizeof(float) * NN * NN);
    #pragma omp parallel for schedule(dynamic, 16)
    for (int j = 0; j < NN; j++) for (int i = 0; i < NN; i++) { float x = i * 20.0f, y = j * 20.0f, a = fbm(x / 4200, y / 4200, 1.5f, 3), b = 0, k = 0.5f, q = 0, u = x / 1100 + 1.4f * a, v = y / 1100 + 1.1f * a;
        for (int n = 0; n < 5; n++) { b += k * fabsf(2 * ruido3(u, v, 5.5f + n) - 1); q += k; u = u * 2.09f + 3.1f; v = v * 2.09f + 7.7f; k *= 0.5f; } NUB[(size_t)j * NN + i] = 0.58f * a + 0.42f * b / q; }
}
static inline float nub(float x, float y) {
    x = fabsf(x / 20); y = fabsf(y / 20); x = fmodf(x, 2 * NN - 2); y = fmodf(y, 2 * NN - 2); if (x > NN - 1) x = 2 * NN - 2 - x; if (y > NN - 1) y = 2 * NN - 2 - y; int i = (int)x, j = (int)y; if (i > NN - 2) i = NN - 2; if (j > NN - 2) j = NN - 2; x -= i; y -= j;
    const float *z = NUB + (size_t)j * NN + i; return (z[0] * (1 - x) + z[1] * x) * (1 - y) + (z[NN] * (1 - x) + z[NN + 1] * x) * y;
}
static inline float techo_nube(const Cuadro *q, float x, float y) { return q->nubez + q->nubeh * lim((nub(x + 9000, y + 7000) - (0.62f - 0.42f * q->nubes)) / 0.36f, -0.2f, 1); }   // altura sobre el mar
static V bruma(const Cuadro *q, V c, V d, float t, float za, float zb) {   // el aire: más espeso abajo
    float m = 0.000040f * t * expf(-0.5f * (fmaxf(za, 0) + fmaxf(zb, 0)) / 2600); V h = mix3(cielo(v3(d.x, d.y, 0.02f), 0), C_CIE, 0.15f); return v3(mezcla(h.x, c.x, expf(-m * 0.75f)), mezcla(h.y, c.y, expf(-m)), mezcla(h.z, c.z, expf(-m * 1.35f)));
}
static V agua(V p, V d, float t, float pix) {   // el mar visto desde lo alto: las olas se funden en un brillo ancho
    float pie = t * pix, r = 0.17f; V n = v3(0, 0, 1);
    for (int i = 0; i < 4; i++) { static const float LAM[4] = {900, 260, 70, 18}, AM[4] = {0.010f, 0.016f, 0.028f, 0.05f}; float l = LAM[i], k = 1 - paso(0.15f, 0.6f, pie / l); if (k > 0) { float x = p.x / l + 0.3f * i, y = p.y / l, w = TT * 1.2f / sqrtf(l), a = ruido3(x + w, y, 3.7f * i), bx = ruido3(x + w + 0.25f, y, 3.7f * i), by = ruido3(x + w, y + 0.25f, 3.7f * i); n.x -= 9 * AM[i] * k * (bx - a); n.y -= 9 * AM[i] * k * (by - a); } }
    n = uni(n); float co = fmaxf(0.03f, -pe(d, n)), F = 0.02f + 0.75f * powf(1 - co, 5); V R = men(d, por(n, 2 * pe(d, n))); R.z = fmaxf(R.z, 0.03f); R = uni(R);
    V H = uni(men(SOL, d)); float hh = fmaxf(0, pe(H, n)), e2 = r * r, k = e2 / (3.14159f * powf(hh * hh * (e2 - 1) + 1, 2)); V c = mul(v3(0.010f, 0.030f, 0.046f), mas(por(C_SOL, 0.25f * fmaxf(SOL.z, 0)), por(C_CIE, 1.1f)));
    return mas(mas(por(c, 1 - F), por(cielo(R, 0), F)), por(C_SOL, fminf(k, 30) * (0.0050f + 0.030f * NO) * (1 - GR)));
}
static V suelo(const Cuadro *q, V o, V d, float t, float pix) {
    V p = mas(o, por(d, t)); float x = p.x + q->dx, y = p.y + q->dy; V a = agua(v3(x, y, 0), d, t, pix); if (!SUE) return a;
    float u = (x - SX) / SP, v = (SY - y) / SP; if (u < 1 || v < 1 || u > SW - 2 || v > SH - 2) return a; int i = (int)u, j = (int)v; u -= i; v -= j; float r[4]; const uint8_t *s = SUE + ((size_t)j * SW + i) * 4;
    for (int k = 0; k < 4; k++) { const float A = k < 3 ? LIN8[s[k]] : s[k] / 255.0f, B = k < 3 ? LIN8[s[4 + k]] : s[4 + k] / 255.0f, C = k < 3 ? LIN8[s[SW * 4 + k]] : s[SW * 4 + k] / 255.0f, D = k < 3 ? LIN8[s[SW * 4 + 4 + k]] : s[SW * 4 + 4 + k] / 255.0f; r[k] = (A * (1 - u) + B * u) * (1 - v) + (C * (1 - u) + D * u) * v; }
    V tie = mul(v3(r[0], r[1], r[2]), mas(por(C_SOL, 0.30f * fmaxf(SOL.z, 0.05f) * (1 - 0.8f * GR)), por(C_CIE, 1.0f + 0.9f * GR))); return mix3(tie, mas(por(a, 0.55f), por(tie, 0.6f)), r[3]);
}
// El fondo: del rayo que no da en los globos. Las nubes son una superficie con relieve, blanda en los bordes.
static V fondo(const Cuadro *q, V o, V d, float pix) {
    const float Z = q->alto + o.z, B = q->nubez, A = B + q->nubeh; V c; float t = 1e9f;
    if (d.z < -1e-4f) { t = Z / -d.z; c = bruma(q, suelo(q, o, d, t, pix), d, t, Z, 0); } else c = cielo(d, 1);
    if (q->nubes <= 0) return c;
    if (Z > B && d.z < -1e-4f) {   // desde arriba (o dentro): se baja por la capa hasta tocar el relieve; a lo lejos, la capa se funde con el horizonte
        float a = Z > A ? (A - Z) / d.z : 0, b = (B - Z) / d.z, llena = paso(0.6f, 0.9f, q->nubes); const V ho = cielo(v3(d.x, d.y, 0), 0); if (a > 140000) return mix3(c, ho, llena); const int N = 46; float h0 = 0, t0 = a, tn = -1, j = azar((int)(d.x * 9e4f), (int)(d.y * 9e4f), (int)(d.z * 9e4f)) * 0.6f;
        for (int i = 0; i <= N; i++) {
            float s = a + (b - a) * fminf((i + j) / N, 1); V p = mas(o, por(d, s)); float h = q->alto + p.z - techo_nube(q, p.x + q->dx, p.y + q->dy);
            if (h < 0) { tn = i ? t0 + (s - t0) * h0 / (h0 - h) : s; break; } h0 = h; t0 = s;
        }
        if (tn >= 0) {
            V p = mas(o, por(d, tn)); float x = p.x + q->dx, y = p.y + q->dy, e = fmaxf(75, tn * pix * 2.0f), h = techo_nube(q, x, y), gx = (techo_nube(q, x + e, y) - techo_nube(q, x - e, y)) / (2 * e), gy = (techo_nube(q, x, y + e) - techo_nube(q, x, y - e)) / (2 * e);
            V n = uni(v3(-gx, -gy, 1)); float k = lim((h - B) / q->nubeh, 0, 1), so = 0; for (int i = 1; i <= 4; i++) { float s = 110.0f * i * i; so = fmaxf(so, techo_nube(q, x + SOL.x * s, y + SOL.y * s) - (h + SOL.z * s)); }
            float l = lim(0.42f + 0.66f * pe(n, SOL), 0, 1) * (1 - 0.62f * paso(0, 320, so)), fw = powf(fmaxf(0, pe(d, SOL)), 6), fl = 0.80f + 0.28f * fbm(x / 260, y / 260, 0.5f + TT * 0.02f, 4);
            V w = mas(por(C_SOL, (0.21f * l * (1 + 0.8f * fw) + 0.030f) * (0.45f + 0.55f * k)), por(mix3(C_CIE, C_HOR, 0.35f), (0.50f + 0.62f * k))); w = por(w, fl);
            float al = paso(0.0f, 0.24f, k); float lejos = paso(30000, 135000, tn); w = mix3(bruma(q, w, d, tn, Z, B), ho, lejos); c = mix3(mix3(c, ho, lejos * llena), w, al);
        }
    }
    return c;
}

// ---- Los globos ----
#define MAXG 1000
typedef struct { V c, e; float r, luz; int col; } Globo;   // e: hacia dónde apunta; luz: cuánto cielo le llega
static Globo G0[MAXG], GL[MAXG]; static int NG; typedef struct { V a, b; int i, n; } Nodo; static Nodo NOD[2 * MAXG]; static int NNO, ORD[MAXG]; static V CGL; static float RGL;
static int porden(const void *a, const void *b) { const Globo *x = a, *y = b; float u = x->c.z - 9.2f, w = y->c.z - 9.2f, d = (x->c.x * x->c.x + x->c.y * x->c.y - y->c.x * y->c.x - y->c.y * y->c.y) * 2.4f + u * u - w * w; return d < 0 ? -1 : d > 0; }   // de dentro afuera: con menos globos, el mismo racimo más pequeño
static void racimo(void) {   // mil globos que se empujan hasta caber, atados por abajo
    srand(35); const float R = 0.36f; for (int i = 0; i < MAXG; i++) { Globo *g = G0 + i; float x, y, z; do { x = 2 * azar(i, 1, 3 * rand() % 997) - 1; y = 2 * azar(i, 2, 7 * rand() % 991) - 1; z = 2 * azar(i, 3, 5 * rand() % 983) - 1; } while (x * x + y * y + z * z > 1); g->c = v3(x * 4, y * 4, 9.6f + z * 6); g->r = R * (0.88f + 0.24f * azar(i, 4, 1)); g->col = (int)(azar(i, 5, 7) * 8); }
    for (int v = 0; v < 260; v++) {
        for (int i = 0; i < MAXG; i++) for (int j = i + 1; j < MAXG; j++) { V s = men(G0[j].c, G0[i].c); s.z *= 0.86f; float m = 0.97f * (G0[i].r + G0[j].r), l2 = pe(s, s); if (l2 >= m * m || l2 < 1e-9f) continue; float l = sqrtf(l2), k = 0.5f * (m - l) / l; V e = v3(s.x * k, s.y * k, s.z * k); G0[i].c = men(G0[i].c, e); G0[j].c = mas(G0[j].c, e); }
        for (int i = 0; i < MAXG; i++) { V *c = &G0[i].c; float k = 1 - 0.010f * (1 - v / 300.0f), h = lim((c->z - 3.2f) / 4.5f, 0.05f, 1), m = 3.7f * sqrtf(h), l = hypotf(c->x, c->y); c->x *= k; c->y *= k; c->z = 9.2f + (c->z - 9.2f) * k; if (l > m) { c->x *= 0.5f + 0.5f * m / l; c->y *= 0.5f + 0.5f * m / l; } if (c->z < 3.4f) c->z += 0.5f * (3.4f - c->z); }
    }
    qsort(G0, MAXG, sizeof(Globo), porden);
}
static int EJE; static int pore(const void *a, const void *b) { float x = (&GL[*(const int *)a].c.x)[EJE], y = (&GL[*(const int *)b].c.x)[EJE]; return x < y ? -1 : x > y; }
static int arbol(int i, int n) {
    int k = NNO++; Nodo *o = NOD + k; V a = v3(1e9f, 1e9f, 1e9f), b = v3(-1e9f, -1e9f, -1e9f); for (int j = i; j < i + n; j++) { const Globo *g = GL + ORD[j]; float r = g->r * 1.2f; a = v3(fminf(a.x, g->c.x - r), fminf(a.y, g->c.y - r), fminf(a.z, g->c.z - r)); b = v3(fmaxf(b.x, g->c.x + r), fmaxf(b.y, g->c.y + r), fmaxf(b.z, g->c.z + r)); }
    o->a = a; o->b = b; o->i = i; o->n = n; if (n <= 4) return k; V s = men(b, a); EJE = s.x > s.y ? (s.x > s.z ? 0 : 2) : (s.y > s.z ? 1 : 2); qsort(ORD + i, n, sizeof(int), pore); o->n = 0; arbol(i, n / 2); int der = arbol(i + n / 2, n - n / 2); NOD[k].i = der; return k;   // el hijo izquierdo va detrás
}
static inline int caja(const Nodo *n, V o, V iv, float t) { float a = (n->a.x - o.x) * iv.x, b = (n->b.x - o.x) * iv.x, c = (n->a.y - o.y) * iv.y, d = (n->b.y - o.y) * iv.y, e = (n->a.z - o.z) * iv.z, f = (n->b.z - o.z) * iv.z, x = fmaxf(fmaxf(fminf(a, b), fminf(c, d)), fmaxf(fminf(e, f), 0)), y = fminf(fminf(fmaxf(a, b), fmaxf(c, d)), fminf(fmaxf(e, f), t)); return x <= y; }
static inline float toca_globo(const Globo *g, V o, V d) {   // elipsoide un 14 % más largo que ancho
    V q = men(o, g->c); const float K = 1 / 1.14f - 1; q = mas(q, por(g->e, pe(q, g->e) * K)); V e = mas(d, por(g->e, pe(d, g->e) * K)); float a = pe(e, e), b = pe(q, e), c = pe(q, q) - g->r * g->r, x = b * b - a * c; if (x < 0) return -1; return (-b - sqrtf(x)) / a;
}
static int globo(V o, V d, float *t) {
    if (!NNO) return -1; V iv = v3(1 / (fabsf(d.x) > 1e-9f ? d.x : 1e-9f), 1 / (fabsf(d.y) > 1e-9f ? d.y : 1e-9f), 1 / (fabsf(d.z) > 1e-9f ? d.z : 1e-9f)); int pi[40], n = 0, q = -1; pi[n++] = 0;
    while (n) { int k = pi[--n]; const Nodo *o_ = NOD + k; if (!caja(o_, o, iv, *t)) continue; if (o_->n) { for (int j = o_->i; j < o_->i + o_->n; j++) { float x = toca_globo(GL + ORD[j], o, d); if (x > 1e-3f && x < *t) { *t = x; q = ORD[j]; } } } else { pi[n++] = o_->i; pi[n++] = k + 1; } } return q;
}
static float pasa_luz(V o, V d) {   // cuánta luz atraviesa los globos que hay hasta el sol
    if (!NNO) return 1; V iv = v3(1 / (fabsf(d.x) > 1e-9f ? d.x : 1e-9f), 1 / (fabsf(d.y) > 1e-9f ? d.y : 1e-9f), 1 / (fabsf(d.z) > 1e-9f ? d.z : 1e-9f)); int pi[40], n = 0, m = 0; pi[n++] = 0;
    while (n && m < 5) { int k = pi[--n]; const Nodo *q = NOD + k; if (!caja(q, o, iv, 1e6f)) continue; if (q->n) { for (int j = q->i; j < q->i + q->n; j++) if (toca_globo(GL + ORD[j], o, d) > 1e-3f) m++; } else { pi[n++] = q->i; pi[n++] = k + 1; } } return powf(0.52f, m);
}

// ---- El hombre y su silla ----
static Cuerpo HOM; static float ESC;
static inline float bloque(V p, V c, V h, float r) { V q = v3(fabsf(p.x - c.x) - h.x + r, fabsf(p.y - c.y) - h.y + r, fabsf(p.z - c.z) - h.z + r); return lar(v3(fmaxf(q.x, 0), fmaxf(q.y, 0), fmaxf(q.z, 0))) + fminf(fmaxf(q.x, fmaxf(q.y, q.z)), 0) - r; }
enum { SILLA = NMAT, MOCHILA, TUBO, TELEFONO };
static float grupo(V p, const Cuadro *q, int *mat) {
    float d = 1e9f; int m = 0; if (q->hombre > 0) d = persona(p, &HOM, &m); if (q->pose > 0.5f) { *mat = m; return d; } V r = por(p, 1 / ESC);
    float a = fminf(bloque(r, v3(0, 0.10f, -0.15f), v3(0.27f, 0.27f, 0.035f), 0.02f), bloque(r, v3(0, -0.215f, 0.06f), v3(0.27f, 0.025f, 0.24f), 0.02f)) * ESC; if (a < d) { d = a; m = SILLA; }
    a = bloque(r, v3(0, -0.32f, 0.03f), v3(0.18f, 0.08f, 0.17f), 0.06f) * ESC; if (a < d) { d = a; m = MOCHILA; }
    V s = v3(fabsf(r.x), r.y, r.z); a = fminf(cap(s, v3(0.29f, -0.22f, -0.55f), v3(0.29f, -0.22f, 0.32f), 0.018f, 0.018f), fminf(cap(s, v3(0.29f, 0.36f, -0.55f), v3(0.29f, 0.36f, -0.12f), 0.018f, 0.018f), fminf(cap(s, v3(0.29f, -0.22f, -0.55f), v3(0.29f, 0.36f, -0.55f), 0.018f, 0.018f), cap(s, v3(0.29f, -0.22f, 0.10f), v3(0.29f, 0.28f, 0.10f), 0.022f, 0.022f)))) * ESC; if (a < d) { d = a; m = TUBO; }
    if (q->brazo > 0.5f) { a = bloque(r, v3(0.118f, 0.03f, 0.70f), v3(0.018f, 0.030f, 0.085f), 0.01f) * ESC; if (a < d) { d = a; m = TELEFONO; } }
    *mat = m; return d;
}
static V dobla(V h, V a, float l1, float l2, V hacia) { V e = men(a, h); float L = lar(e) + 1e-6f, k = fminf(L, (l1 + l2) * 0.998f); e = por(e, 1 / L); float x = (k * k + l1 * l1 - l2 * l2) / (2 * k), y = sqrtf(fmaxf(l1 * l1 - x * x, 0)); V p = men(hacia, por(e, pe(hacia, e))); return mas(h, mas(por(e, x), por(uni(p), y))); }
static void sienta(const Cuadro *q) {
    Cuerpo *c = &HOM; memset(c, 0, sizeof *c); c->ropa = 0; const float E = ESC, b = q->brazo, m = 0.012f * sinf(TT * 1.7f); V L = v3(-1, 0, 0);
    #define Z(x, y, z) v3((x) * E, (y) * E, (z) * E)
    c->pel = Z(0, 0, -0.02f); c->pec = Z(0, -0.06f, 0.44f); c->cab = Z(m, 0.00f, 0.685f); c->arr = v3(m, 0.10f, 1); c->lado = L; c->ti = Z(-0.13f, 0.47f, -0.46f); c->td = Z(0.13f, 0.47f, -0.46f); c->pi = Z(-0.14f, 0.64f, -0.50f); c->pd = Z(0.14f, 0.64f, -0.50f);
    c->mi = Z(-0.33f, 0.12f, 0.80f + m); c->md = mix3(Z(0.33f, 0.12f, 0.80f - m), Z(0.135f, 0.035f, 0.665f), b); V hi = mas(c->pec, por(L, 0.175f * E)), hd = mas(c->pec, por(L, -0.175f * E));
    c->ci = dobla(hi, c->mi, 0.29f * E, 0.27f * E, v3(-1, 0.2f, -0.6f)); c->cd = dobla(hd, c->md, 0.29f * E, 0.27f * E, v3(1, 0.3f, -0.6f)); c->ri = dobla(mas(c->pel, por(L, 0.09f * E)), c->ti, 0.44f * E, 0.44f * E, v3(0, 0.6f, 1)); c->rd = dobla(mas(c->pel, por(L, -0.09f * E)), c->td, 0.44f * E, 0.44f * E, v3(0, 0.6f, 1)); c->esc = E; ajusta(c);
}
static void flota(void) {   // cae de espaldas: la cadera, lo más bajo; los brazos y las piernas, sueltos hacia arriba (boca arriba: la izquierda, al este)
    Cuerpo *c = &HOM; memset(c, 0, sizeof *c); c->ropa = 3; const float E = ESC, a = sinf(TT * 2.3f), b = sinf(TT * 3.1f + 1), d = sinf(TT * 1.9f + 2); V L = v3(1, 0, 0);
    c->pel = Z(0, 0, 0); c->pec = Z(0.01f * a, 0.45f, 0.07f); c->cab = Z(0.02f * a, 0.69f, 0.10f + 0.01f * b); c->arr = v3(0.05f * a, 1, 0.02f + 0.05f * b); c->lado = L;
    c->mi = Z(0.60f + 0.02f * a, 0.70f + 0.03f * b, 0.40f + 0.05f * d); c->md = Z(-0.62f + 0.02f * b, 0.58f + 0.03f * a, 0.45f - 0.05f * d); c->ti = Z(0.25f + 0.02f * b, -0.60f + 0.03f * a, 0.42f + 0.05f * a); c->td = Z(-0.21f + 0.02f * a, -0.52f + 0.03f * d, 0.55f + 0.05f * b);
    c->pi = mas(c->ti, Z(0.03f, -0.09f, 0.14f)); c->pd = mas(c->td, Z(-0.03f, -0.07f, 0.15f)); V hi = mas(c->pec, por(L, 0.175f * E)), hd = mas(c->pec, por(L, -0.175f * E));
    c->ci = dobla(hi, c->mi, 0.29f * E, 0.27f * E, v3(0.5f, -0.3f, -1)); c->cd = dobla(hd, c->md, 0.29f * E, 0.27f * E, v3(-0.5f, -0.3f, -1)); c->ri = dobla(mas(c->pel, por(L, 0.09f * E)), c->ti, 0.44f * E, 0.44f * E, v3(0.3f, 0, 1)); c->rd = dobla(mas(c->pel, por(L, -0.09f * E)), c->td, 0.44f * E, 0.44f * E, v3(-0.3f, 0, 1)); c->esc = E; ajusta(c);
}
static V AVI;   // hacia dónde está el avión
static void bombardero(const Cuadro *q) {   // el avión que arde, a escala (21 m de largo, 31 de ala), con el fuego del ala a la cola y su estela
    const V p = v3(q->avx, q->avy, q->avz); const float K = q->avion, a = q->avr * 0.0174533f; const V F = v3(sinf(a), cosf(a), 0), L = v3(-F.y, F.x, 0), n = v3(0.020f, 0.012f, 0.009f), l = v3(0.115f, 0.046f, 0.017f); AVI = uni(p); punto("avion", p);
    #define PA(x, y, z) mas(p, mas(mas(por(F, (x) * K), por(L, (y) * K)), v3(0, 0, (z) * K)))
    const V na = v3(0.034f, 0.018f, 0.011f); tramo2(PA(-14, 0, 0.5f), PA(7.4f, 0, 0), 1.2f * K, 2.2f * K, 2.0f, n, 1, 1);
    for (int i = -1; i < 2; i += 2) {   // cada ala, más estrecha hacia la punta; dos motores que asoman por delante, y las dos derivas de la cola
        tramo2(PA(1.9f, 0, 0), PA(1.0f, 15.5f * i, 0.9f), 3.6f * K, 1.4f * K, 1.5f, na, 0, 1);
        for (int j = 0; j < 2; j++) { const float y = (4.1f + 4.3f * j) * i; tramo(PA(1, y, -0.1f), PA(5.0f - 0.5f * j, y, -0.3f), 1.15f * K, 1.2f, n, 1, 1); tramo(PA(5.6f - 0.5f * j, y - 1.7f, -0.3f), PA(5.6f - 0.5f * j, y + 1.7f, -0.3f), 0.12f * K, 0.8f, v3(0.05f, 0.03f, 0.02f), 1, 1); }
        tramo2(PA(-13, 0, 0.8f), PA(-13, 4.8f * i, 0.8f), 1.8f * K, 1.2f * K, 1.2f, na, 0, 1);
        tramo(PA(-13.2f, 4.8f * i, -0.9f), PA(-13.2f, 4.8f * i, 2.5f), 1.5f * K, 1.4f, l, 1, 1);
    }
    for (int i = 0; i < 46; i++) { float u = i / 45.0f, f = 0.72f + 0.5f * ruido3(TT * 9 + i, i * 1.7f, 3.1f), x = 2 - 13 * u - 62 * u * u, y = 1.6f * (ruido3(i * 0.7f + TT * 6, 2.2f, 5) - 0.5f) * (1 + 5 * u), z = 0.9f + 5.5f * u * u + 1.6f * (ruido3(i * 0.9f, TT * 5, 8) - 0.5f) * (1 + 3 * u); V c = mix3(v3(1.0f, 0.60f, 0.20f), v3(0.62f, 0.13f, 0.02f), paso(0, 0.75f, u)); halo(PA(x, y, z), por(c, f * (1 - 0.86f * u) * 0.52f), (0.62f + 2.6f * u) * K, 1.3f); }
    halo(PA(-5, 0, 1), v3(0.032f, 0.0105f, 0.0024f), 11 * K, 8);
}
static void prepara(Cuadro *q) {
    if (!NUB) siembra(); TT = q->t; NO = q->noche; ESC = q->talla; float a = q->solaz * 0.0174533f, e = q->solel * 0.0174533f; SOL = v3(sinf(a) * cosf(e), cosf(a) * cosf(e), sinf(e)); ALBA = 1 - paso(3, 24, q->solel); GR = q->gris;
    V dia = mix3(v3(3.05f, 2.90f, 2.62f), v3(3.1f, 1.45f, 0.52f), ALBA), cie = mix3(v3(0.075f, 0.165f, 0.390f), v3(0.070f, 0.110f, 0.240f), ALBA), hor = mix3(v3(0.42f, 0.55f, 0.70f), v3(0.42f, 0.33f, 0.33f), ALBA);
    C_SOL = mix3(por(dia, 1 - 0.93f * GR), v3(0.120f, 0.145f, 0.205f), NO); C_CIE = mix3(mix3(cie, v3(0.30f, 0.32f, 0.34f), GR), v3(0.0060f, 0.0100f, 0.0230f), NO); C_HOR = mix3(mix3(hor, v3(0.30f, 0.32f, 0.34f), GR), v3(0.0160f, 0.0230f, 0.0420f), NO);
    float so = paso(q->nubez + 0.35f * q->nubeh, q->nubez + 1.1f * q->nubeh, q->alto); C_REB = mix3(por(C_HOR, 0.35f), mas(por(C_SOL, 0.14f), por(C_HOR, 0.4f)), so);   // la nube de abajo devuelve la luz
    NIE = q->nubes > 0 ? 0.075f * paso(q->nubez - 140, q->nubez + 120, q->alto) * (1 - paso(q->nubez + 0.45f * q->nubeh, q->nubez + 0.80f * q->nubeh, q->alto)) : 0;
    // Los globos de este cuadro: el racimo entero se mece y cada globo, un poco por su cuenta.
    NG = (int)lim(q->globos, 0, MAXG); float v = q->viento, gx = v * (0.035f * sinf(TT * 0.8f) + 0.015f * sinf(TT * 1.7f + 1)), gy = v * 0.028f * sinf(TT * 0.63f + 2); V s = v3(0, 0, 0); const float bajo = 5.8f * (1 - cbrtf(NG / (float)MAXG));
    for (int i = 0; i < NG; i++) { Globo g = G0[i]; float f = 6.2832f * azar(i, 8, 2); g.c.x += g.c.z * gx + v * 0.035f * sinf(TT * 2.1f + f); g.c.y += g.c.z * gy + v * 0.035f * sinf(TT * 1.8f + 2 * f); g.c.z += v * 0.02f * sinf(TT * 2.4f + 3 * f); g.c.z += (ESC - 1) * 0.9f - bajo; g.e = uni(v3(g.c.x * 0.9f, g.c.y * 0.9f, g.c.z - 0.5f)); GL[i] = g; ORD[i] = i; s = mas(s, g.c); }
    if (NG) { CGL = por(s, 1.0f / NG); RGL = 0; float zm = 0, rm = 0; for (int i = 0; i < NG; i++) { zm = fmaxf(zm, fabsf(GL[i].c.z - CGL.z)); rm = fmaxf(rm, hypotf(GL[i].c.x - CGL.x, GL[i].c.y - CGL.y)); } for (int i = 0; i < NG; i++) { V r = men(GL[i].c, CGL); float k = sqrtf((r.x * r.x + r.y * r.y) / (rm * rm) + r.z * r.z / (zm * zm)); GL[i].luz = 0.16f + 0.84f * paso(0.45f, 1.0f, k); } NNO = 0; arbol(0, NG); punto("racimo", CGL); punto("cima", v3(CGL.x, CGL.y, CGL.z + zm)); } else NNO = 0;
    if (q->pose > 0.5f) flota(); else sienta(q); if (q->avion > 0) bombardero(q); punto("hombre", v3(0, 0, 0.3f * ESC)); punto("cabeza", HOM.cab); punto("silla", v3(0, 0, -0.55f * ESC));
    const V R = v3(0, -0.05f, 1.62f * ESC), hc = por(mas(por(v3(0.85f, 0.84f, 0.80f), 0.22f), v3(0, 0, 0)), 1), lz = mas(por(C_SOL, 0.22f), por(mas(C_CIE, C_HOR), 0.6f)), co = v3(hc.x * lz.x * 4, hc.y * lz.y * 4, hc.z * lz.z * 4);
    if (q->cuerdas > 0 && NG) { for (int i = 0; i < NG; i += 6) { const Globo *g = GL + i; V b = men(g->c, por(g->e, g->r * 1.14f)), m = mix3(b, R, 0.55f); m.z -= 0.15f; tramo(b, m, 0.006f, 0.9f, co, 0, 0); tramo(m, R, 0.006f, 0.9f, co, 0, 0); } }
    if (q->hombre > 0 && q->pose < 0.5f) for (int i = 0; i < 4; i++) { V p = v3((i & 1 ? 0.29f : -0.29f) * ESC, (i & 2 ? 0.28f : -0.22f) * ESC, (i & 2 ? 0.10f : 0.32f) * ESC); tramo(p, R, 0.022f, 1.6f, por(co, 1.2f), 1, 1); }
    if (q->movil > 0) { V p = mas(HOM.cab, v3(0.16f * ESC, 0.05f, 0.02f)); halo(p, por(v3(0.55f, 0.80f, 1.0f), 1.3f * q->movil), 0.22f, 3.0f); punto("movil", p); }
}
static V luz_en(V p, V n, float ao) { V a = mix3(C_REB, mix3(C_CIE, C_HOR, 0.35f), 0.5f + 0.5f * n.z); return por(a, ao * (1 + 0.35f * GR)); }
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    float t = 1e9f; int g = globo(o, d, &t), m = -1; const float RS = 1.05f * ESC; V cs = v3(0, 0.1f * ESC, 0.12f * ESC), w = men(cs, o); float b = pe(w, d), h = pe(w, w) - b * b;
    if (h < RS * RS && b > -RS && (q->hombre > 0 || q->hombre > -1)) { float x = fmaxf(0.02f, b - sqrtf(RS * RS - h)), f = b + sqrtf(RS * RS - h); int mm; for (int i = 0; i < 90 && x < f && x < t; i++) { float e = grupo(mas(o, por(d, x)), q, &mm); if (e < 0.0012f + pix * x * 0.3f) { t = x; m = mm; g = -1; break; } x += e * 0.85f; } }
    V c;
    if (g >= 0) {   // látex: brilla, deja pasar la luz y se tiñe por los bordes
        static const float PAL[8][3] = {{.62f, .022f, .026f}, {.86f, .50f, .020f}, {.030f, .30f, .070f}, {.022f, .085f, .52f}, {.74f, .11f, .30f}, {.78f, .76f, .72f}, {.86f, .20f, .016f}, {.070f, .33f, .66f}};
        const Globo *G = GL + g; V p = mas(o, por(d, t)), r = men(p, G->c); float k = pe(r, G->e); V n = uni(mas(r, por(G->e, k * (1 / (1.14f * 1.14f) - 1)))); const float *P = PAL[G->col]; V a = v3(P[0], P[1], P[2]); float nv = fmaxf(0, -pe(n, d)), nl = pe(n, SOL), bo = 1 - nv;
        float so = pasa_luz(mas(p, por(n, 0.02f)), SOL); V fu = uni(men(G->c, CGL)); float ao = G->luz * lim(0.62f + 0.45f * pe(n, fu), 0.15f, 1);
        V sat = v3(powf(a.x, 1.35f), powf(a.y, 1.35f), powf(a.z, 1.35f)), dif = mix3(a, sat, 0.75f * bo); float tra = lim(0.5f - 0.5f * nl, 0, 1) * powf(fmaxf(0, pe(d, SOL)) * 0.8f + 0.2f, 1.5f);
        c = mul(dif, mas(por(C_SOL, so * 0.34f * fmaxf(nl, 0)), luz_en(p, n, ao * 1.15f))); c = mas(c, por(mul(mul(sat, a), C_SOL), 0.85f * tra * mezcla(so, 1, 0.25f) * G->luz));
        V R = men(d, por(n, 2 * pe(d, n))); float F = 0.035f + 0.55f * powf(bo, 5), s = fmaxf(0, pe(R, SOL)); V rf = R.z > 0 ? cielo(R, 0) : mix3(C_REB, C_HOR, 0.4f); c = mas(por(c, 1 - F), por(rf, F * ao)); c = mas(c, por(C_SOL, so * (0.9f * powf(s, 420) + 0.055f * powf(s, 26)) * (1 - GR)));
        if (GR > 0) c = mas(c, por(v3(1, 1, 1), 0.05f * GR * powf(fmaxf(0, R.z), 6) * ao));
        if (q->movil > 0) { V l = men(HOM.cab, p); float r2 = pe(l, l); c = mas(c, por(mul(a, v3(0.55f, 0.80f, 1.0f)), 0.9f * q->movil * fmaxf(0, pe(n, l) / sqrtf(r2)) / (1 + r2))); }
    } else if (m >= 0) {
        V p = mas(o, por(d, t)); const float e = 0.004f * ESC; int x_; V n = uni(v3(grupo(mas(p, v3(e, 0, 0)), q, &x_) - grupo(mas(p, v3(-e, 0, 0)), q, &x_), grupo(mas(p, v3(0, e, 0)), q, &x_) - grupo(mas(p, v3(0, -e, 0)), q, &x_), grupo(mas(p, v3(0, 0, e)), q, &x_) - grupo(mas(p, v3(0, 0, -e)), q, &x_)));
        static const float MT[NMAT + 4][4] = {{.72f, .71f, .69f, .25f}, {.45f, .28f, .20f, 0}, {.34f, .355f, .38f, .55f}, {.34f, .355f, .38f, .55f}, {.05f, .05f, .055f, .1f}, {.07f, .07f, .08f, .1f}, {.035f, .035f, .04f, 0}, {.035f, .045f, .075f, .05f}, {.80f, .155f, .014f, .05f}, {.30f, .31f, .33f, .7f}, {.02f, .02f, .024f, .3f}};
        static const float MA[NMAT][4] = {{.066f, .034f, .020f, .20f}, {.030f, .029f, .028f, .25f}, {.125f, .056f, .030f, .24f}, {.088f, .044f, .027f, .20f}, {.036f, .026f, .021f, .25f}, {.060f, .031f, .019f, .2f}, {.215f, .165f, .105f, 0}};   // el aviador: casco, cazadora y pantalón de cuero marrón, como en las planchas; máscara negra; borrego y lona, claros
        const float *P = q->pose > 0.5f ? MA[m] : MT[m]; V a = v3(P[0], P[1], P[2]); float ao = 1; for (int i = 1; i <= 3; i++) { float s = 0.05f * i * ESC; ao -= (s - grupo(mas(p, por(n, s)), q, &x_)) / ESC * (i == 1 ? 5 : i == 2 ? 2.5f : 1.5f); } ao = lim(ao, 0.2f, 1);
        if (m == CHAQUETA || m == PANTALON) { float f = fbm(p.x * 7 / ESC, p.y * 7 / ESC, p.z * 16 / ESC, 3) - 0.5f; n = uni(mas(n, v3(0.55f * f, 0.4f * f, 0.65f * f))); a = por(a, 1 + 0.5f * f); }
        const float LU = q->pose > 0.5f ? 3.7f : 1; float nl = fmaxf(0, pe(n, SOL)), so = nl > 0 ? pasa_luz(mas(p, por(n, 0.03f)), SOL) : 0; if (so > 0) { float x = 0.05f * ESC; for (int i = 0; i < 16 && x < 1.4f * ESC; i++) { float y = grupo(mas(p, por(SOL, x)), q, &x_); if (y < 0.003f) { so = 0; break; } x += fmaxf(y, 0.03f); } }
        V R = men(d, por(n, 2 * pe(d, n))); float bo = powf(1 - fabsf(pe(n, d)), 4), F = 0.04f + P[3] * 0.5f + 0.4f * bo, s = fmaxf(0, pe(R, SOL)); c = por(mul(a, mas(por(C_SOL, 0.36f * so * nl), luz_en(p, n, ao))), LU); c = mas(por(c, 1 - 0.6f * F), por(R.z > 0 ? cielo(R, 0) : mix3(C_REB, C_HOR, 0.3f), F * ao * 0.8f)); c = mas(c, por(C_SOL, so * (0.05f + P[3]) * (0.35f * powf(s, 60) + 0.04f * powf(s, 8))));
        if (q->fuego > 0) { float k = fmaxf(0, 0.25f + 0.75f * pe(n, AVI)), s = fmaxf(0, pe(R, AVI)); V fu = por(v3(1.0f, 0.42f, 0.10f), q->fuego * (0.8f + 0.4f * ruido3(TT * 8, 1.3f, 4.4f)) * (0.3f + 0.7f * ao)); c = mas(c, mas(mul(a, por(fu, 1.6f * k)), por(fu, 0.05f * P[3] * 4 * powf(s, 12)))); }
        if (q->movil > 0) { V l = men(mas(HOM.cab, v3(0.20f * ESC, 0.02f, 0.02f)), p); float r2 = pe(l, l); c = mas(c, por(mul(a, v3(0.55f, 0.80f, 1.0f)), 0.55f * q->movil * (0.25f + fmaxf(0, pe(n, l) / sqrtf(r2))) / (0.10f + r2))); }
    } else c = fondo(q, o, d, pix);
    *prof = t; if (NIE > 0) { V n = mas(por(C_HOR, 0.9f), por(C_SOL, 0.05f)); n = por(n, 0.92f + 0.16f * fbm(d.x * 3 + TT * 0.4f, d.y * 3, d.z * 3 - TT * 0.9f, 3)); c = mix3(n, c, expf(-NIE * fminf(t, 2000))); }
    return c;
}
static void inicia(void) {
    for (int i = 0; i < 256; i++) LIN8[i] = powf(i / 255.0f, 2.2f); racimo(); const char *dir = getenv("MAQUETA_DATOS"); if (!dir) return;
    char r[600], ln[400], ar[200]; snprintf(r, sizeof r, "%s/paisaje.txt", dir); FILE *f = fopen(r, "r"); if (!f) return;
    while (fgets(ln, sizeof ln, f)) if (sscanf(ln, "suelo %199s %d %d %f %f %f", ar, &SW, &SH, &SX, &SY, &SP) == 6) { snprintf(r, sizeof r, "%s/%s", dir, ar); FILE *a = fopen(r, "rb"); size_t n = (size_t)SW * SH * 4; SUE = malloc(n); if (!a || fread(SUE, 1, n, a) != n) { fprintf(stderr, "no puedo leer %s\n", r); exit(1); } fclose(a); }
    fclose(f);
}
