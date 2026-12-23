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
    X(cuerdas, 1)
#include "base.h"

#include "cielo.h"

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
    float d = 1e9f; int m = 0; if (q->hombre > 0) d = persona(p, &HOM, &m); V r = por(p, 1 / ESC);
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
static void prepara(Cuadro *q) {
    luz_del_dia(q); ESC = q->talla;
    // Los globos de este cuadro: el racimo entero se mece y cada globo, un poco por su cuenta.
    NG = (int)lim(q->globos, 0, MAXG); float v = q->viento, gx = v * (0.035f * sinf(TT * 0.8f) + 0.015f * sinf(TT * 1.7f + 1)), gy = v * 0.028f * sinf(TT * 0.63f + 2); V s = v3(0, 0, 0); const float bajo = 5.8f * (1 - cbrtf(NG / (float)MAXG));
    for (int i = 0; i < NG; i++) { Globo g = G0[i]; float f = 6.2832f * azar(i, 8, 2); g.c.x += g.c.z * gx + v * 0.035f * sinf(TT * 2.1f + f); g.c.y += g.c.z * gy + v * 0.035f * sinf(TT * 1.8f + 2 * f); g.c.z += v * 0.02f * sinf(TT * 2.4f + 3 * f); g.c.z += (ESC - 1) * 0.9f - bajo; g.e = uni(v3(g.c.x * 0.9f, g.c.y * 0.9f, g.c.z - 0.5f)); GL[i] = g; ORD[i] = i; s = mas(s, g.c); }
    if (NG) { CGL = por(s, 1.0f / NG); RGL = 0; float zm = 0, rm = 0; for (int i = 0; i < NG; i++) { zm = fmaxf(zm, fabsf(GL[i].c.z - CGL.z)); rm = fmaxf(rm, hypotf(GL[i].c.x - CGL.x, GL[i].c.y - CGL.y)); } for (int i = 0; i < NG; i++) { V r = men(GL[i].c, CGL); float k = sqrtf((r.x * r.x + r.y * r.y) / (rm * rm) + r.z * r.z / (zm * zm)); GL[i].luz = 0.16f + 0.84f * paso(0.45f, 1.0f, k); } NNO = 0; arbol(0, NG); punto("racimo", CGL); punto("cima", v3(CGL.x, CGL.y, CGL.z + zm)); } else NNO = 0;
    sienta(q); punto("hombre", v3(0, 0, 0.3f * ESC)); punto("cabeza", HOM.cab); punto("silla", v3(0, 0, -0.55f * ESC));
    const V R = v3(0, -0.05f, 1.62f * ESC), hc = por(mas(por(v3(0.85f, 0.84f, 0.80f), 0.22f), v3(0, 0, 0)), 1), lz = mas(por(C_SOL, 0.22f), por(mas(C_CIE, C_HOR), 0.6f)), co = v3(hc.x * lz.x * 4, hc.y * lz.y * 4, hc.z * lz.z * 4);
    if (q->cuerdas > 0 && NG) { for (int i = 0; i < NG; i += 6) { const Globo *g = GL + i; V b = men(g->c, por(g->e, g->r * 1.14f)), m = mix3(b, R, 0.55f); m.z -= 0.15f; tramo(b, m, 0.006f, 0.9f, co, 0, 0); tramo(m, R, 0.006f, 0.9f, co, 0, 0); } }
    if (q->hombre > 0) for (int i = 0; i < 4; i++) { V p = v3((i & 1 ? 0.29f : -0.29f) * ESC, (i & 2 ? 0.28f : -0.22f) * ESC, (i & 2 ? 0.10f : 0.32f) * ESC); tramo(p, R, 0.022f, 1.6f, por(co, 1.2f), 1, 1); }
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
        const float *P = MT[m]; V a = v3(P[0], P[1], P[2]); float ao = 1; for (int i = 1; i <= 3; i++) { float s = 0.05f * i * ESC; ao -= (s - grupo(mas(p, por(n, s)), q, &x_)) / ESC * (i == 1 ? 5 : i == 2 ? 2.5f : 1.5f); } ao = lim(ao, 0.2f, 1);
        if (m == CHAQUETA || m == PANTALON) { float f = fbm(p.x * 7 / ESC, p.y * 7 / ESC, p.z * 16 / ESC, 3) - 0.5f; n = uni(mas(n, v3(0.55f * f, 0.4f * f, 0.65f * f))); a = por(a, 1 + 0.5f * f); }
        float nl = fmaxf(0, pe(n, SOL)), so = nl > 0 ? pasa_luz(mas(p, por(n, 0.03f)), SOL) : 0; if (so > 0) { float x = 0.05f * ESC; for (int i = 0; i < 16 && x < 1.4f * ESC; i++) { float y = grupo(mas(p, por(SOL, x)), q, &x_); if (y < 0.003f) { so = 0; break; } x += fmaxf(y, 0.03f); } }
        V R = men(d, por(n, 2 * pe(d, n))); float bo = powf(1 - fabsf(pe(n, d)), 4), F = 0.04f + P[3] * 0.5f + 0.4f * bo, s = fmaxf(0, pe(R, SOL)); c = mul(a, mas(por(C_SOL, 0.36f * so * nl), luz_en(p, n, ao))); c = mas(por(c, 1 - 0.6f * F), por(R.z > 0 ? cielo(R, 0) : mix3(C_REB, C_HOR, 0.3f), F * ao * 0.8f)); c = mas(c, por(C_SOL, so * (0.05f + P[3]) * (0.35f * powf(s, 60) + 0.04f * powf(s, 8))));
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
