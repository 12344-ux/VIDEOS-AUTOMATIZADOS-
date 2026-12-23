// La mina de sal de Jefferson Island, en corte, debajo del lago Peigneur (corto 46). A escala: el lago, 3 m de hondo; el pozo, 374 m; las galerías, de 24 m de
// alto por 30 de ancho, con el suelo a 400 y a 457 m (los niveles de 1.300 y 1.500 pies: 396 y 457 m); la torre, 45 m. El dibujo del domo de sal y el reparto de los pilares son un esquema.
// El terreno está cortado por el plano y = 0, y la cámara, delante (y negativa). x a la derecha, y hacia dentro, z arriba, en metros; z = 0, el agua del lago.
#define CAMPOS(X) \
    X(ox, 0) X(oy, -100) X(oz, -388) X(cx, 0) X(cy, 0) X(cz, -388) X(fov, 30) X(giro, 0) X(expo, 1) \
    X(solaz, -40) X(solel, 24) X(noche, 0) X(gris, 0.35) X(alto, 0) X(dx, 0) X(dy, 0) X(nubes, 0) X(nubez, 900) X(nubeh, 500)   /* cielo.h */ \
    X(roca, 1)      /* brillo del corte */ \
    X(luces, 1)     /* las lámparas del primer nivel */ \
    X(luces2, 0.25) /* las del segundo */ \
    X(gente1, 0)    /* cuántos hay en el primer nivel (hasta 50) */ \
    X(gente2, 0)    /* cuántos en el segundo, trabajando */ \
    X(miran, 0)     /* 0-1: los del segundo, vueltos hacia la camioneta */ \
    X(torre, 1)     /* 1: la torre, sobre el lago */ \
    X(pozo, 374)    /* hasta dónde llega la perforación */ \
    X(vueltas, 0)   /* las que lleva dadas la broca */ \
    X(tiembla, 0)   /* la broca, atascada: metros que se sacude */ \
    X(pisos, 0)     /* 0-8: el edificio con el que se mide la galería */ \
    X(coche, 999)   /* dónde va la camioneta, en el segundo nivel */ \
    X(chorro, 0)    /* 0-1: el agua que cae del techo */ \
    X(ancho, 1)     /* metros de ancho del chorro y del agujero */ \
    X(nivel, 0)     /* lo que ha bajado el lago */ \
    X(llena, -480)  /* hasta qué altura llega el agua en la mina */ \
    X(crater, 0)    /* 0-1: el lecho del lago, hundido */ \
    X(jaula, -999)  /* a qué altura va el ascensor */
#include "base.h"
#include "cielo.h"

// ---- Las galerías: cajas huecas. El hueco sigue por delante del corte (y negativa) para que se abra hacia la cámara. ----
typedef struct { float x0, x1, y0, y1, z0, z1; } Sala;
static Sala SA[40]; static int NSA; static const float S1 = -400, T1 = -376, S2 = -457, T2 = -433, XP = 150;
static void sala(float x0, float x1, float y0, float y1, float z0, float z1) { SA[NSA++] = (Sala){x0, x1, y0, y1, z0, z1}; }
static void excava(void) {
    NSA = 0; sala(-262, 152, -9, 30, S1, T1); sala(-262, 152, 70, 100, S1, T1); for (int i = 0; i < 6; i++) sala(-240 + 70 * i, -210 + 70 * i, 20, 210, S1, T1);
    sala(-205, 152, -9, 30, S2, T2); sala(-205, 152, 70, 100, S2, T2); for (int i = 0; i < 5; i++) sala(-185 + 70 * i, -155 + 70 * i, 20, 210, S2, T2);
    sala(XP - 3, XP + 3, -9, 6, S2 - 6, 1);   // el pozo del ascensor
}
static float hueco(V p, int fino) {   // negativo dentro
    float d = 1e9f; for (int i = 0; i < NSA; i++) { const Sala *s = SA + i; float a = fmaxf(fmaxf(fmaxf(s->x0 - p.x, p.x - s->x1), fmaxf(s->y0 - p.y, p.y - s->y1)), fmaxf(s->z0 - p.z, p.z - s->z1)); if (a < d) d = a; }
    if (fino && d < 2.5f && d > -2.5f && p.x < XP - 6) { const float lisa = p.z < S2 + 1.0f || (p.z > T2 && p.z < S1 + 1.0f) ? 0.25f : 1; d += lisa * (1.7f * (fbm(p.x * 0.19f, p.y * 0.19f, p.z * 0.19f, 3) - 0.5f) + 0.16f * (fbm(p.x * 1.1f, p.y * 1.1f, p.z * 2.3f, 3) - 0.5f)); }
    return d;
}

// ---- El terreno en el corte. ----
static float NIV, CRA, ANC, POZ;
static inline float suelo_z(float x) { return x < 96 ? -3 - 0.4f * sinf(x * 0.03f) + 5.2f * paso(74, 100, x) : 2.2f + 0.9f * paso(100, 150, x) + 0.35f * sinf(x * 0.11f); }
static inline float lecho(float x) { float z = suelo_z(x); if (CRA > 0) { const float a = fabsf(x) / (6 + 74 * CRA); z -= CRA * 58 / (1 + powf(a, 2.6f)); } return z; }
static inline float techo_sal(float x) { return -78 - 0.00055f * (x - 60) * (x - 60) - 190 * paso(-150, -250, x) - 7 * sinf(x * 0.031f) - 10 * (fbm(x / 34, 2, 5, 3) - 0.5f); }
static V terreno(float x, float z, float pie, float *es_sal) {
    const float s = suelo_z(x), h = s - z, ts = techo_sal(x), w = 9 * (fbm(x / 70, z / 40, 1, 4) - 0.5f); float gr = pie < 0.5f ? ruido3(x * 1.9f, z * 1.9f, 3) : 0.5f, gf = pie < 0.12f ? ruido3(x * 9, z * 9, 3) : 0.5f; V c; *es_sal = 0;
    if (z > ts) {   // barro, arena y arcilla, en capas
        static const V K[7] = {{0.060f, 0.040f, 0.024f}, {0.150f, 0.098f, 0.050f}, {0.098f, 0.070f, 0.046f}, {0.205f, 0.150f, 0.086f}, {0.112f, 0.090f, 0.070f}, {0.165f, 0.122f, 0.078f}, {0.080f, 0.066f, 0.056f}};
        float u = (h + w * paso(4, 30, h)) / 11.5f; int i = (int)floorf(u); float k = u - i; i = i < 0 ? 0 : i; c = mix3(K[i % 7], K[(i + 1) % 7], paso(0.72f, 1.0f, k)); c = por(c, 0.84f + 0.32f * fbm(x / 9, z / 1.6f, 8, 4));
        if (h > 2 && ruido3(x / 3.2f, z / 2.2f, 21) > 0.80f) c = por(c, 0.72f);
    } else {   // la sal: gris clara, con vetas oscuras plegadas
        *es_sal = paso(0, 1.5f, ts - z); const float al = 34 * fbm(x / 95 + 4, z / 95, 3, 3) + 9 * fbm(x / 21, z / 21, 6, 3), v = (z + 0.30f * x + al) / 11.0f, f = fabsf(v - floorf(v) - 0.5f) * 2, fi = 0.35f + 0.65f * azar((int)floorf(v), 3, 3), v2 = (z + 0.30f * x + al + 1.4f * fbm(x / 5, z / 5, 2, 3)) / 1.9f, f2 = fabsf(v2 - floorf(v2) - 0.5f) * 2;
        const float cerca = 1 - lim(pie / 0.5f, 0, 1), oscura = lim(paso(0.45f, 0.98f, f) * fi + 0.35f * cerca * paso(0.60f, 1.0f, f2) * azar((int)floorf(v2), 5, 3), 0, 1); c = mix3(v3(0.255f, 0.265f, 0.290f), v3(0.070f, 0.074f, 0.088f), oscura); c = por(c, 0.62f + 0.72f * fbm(x / 6, z / 6, 9, 4));
        if (cerca > 0) { const float g = fbm(x * 0.9f, z * 0.9f, 14, 4); c = por(c, 1 + cerca * 0.9f * (g - 0.5f)); if (pie < 0.03f) c = por(c, 1 + (1 - pie / 0.03f) * (1.1f * (fbm(x * 5.5f, z * 5.5f, 31, 4) - 0.5f) + 0.22f * (azar((int)floorf(x * 26 + 3 * ruido3(x * 9, z * 9, 1)), (int)floorf(z * 26 + 3 * ruido3(x * 9, z * 9, 5)), 8) - 0.5f))); if (pie < 0.09f && pie > 0.010f) { const int i = (int)floorf(x * 7), j = (int)floorf(z * 7); const float k = azar(i, j, 6); if (k > 0.965f) { const float u = x * 7 - i - 0.3f - 0.4f * azar(i, j, 7), v = z * 7 - j - 0.3f - 0.4f * azar(i, j, 8); c = mas(c, por(v3(0.22f, 0.24f, 0.27f), (k - 0.965f) / 0.035f * (1 - pie / 0.09f) * paso(0.010f, 0.022f, pie) * expf(-(u * u + v * v) * 34))); } } }   // los cristales que brillan
        if (z > ts - 7) c = mix3(v3(0.170f, 0.145f, 0.110f), c, paso(0, 7, ts - z));   // la capa de roca que la cubre
    }
    return por(c, 0.86f + 0.20f * gr + 0.10f * gf);
}

// ---- La gente. ----
#define MAXG 60
static Cuerpo G[MAXG]; static int NGE;
static V codo(V h, V a, float l1, float l2, V hacia) { V e = men(a, h); float L = lar(e) + 1e-6f, k = fminf(L, (l1 + l2) * 0.998f); e = por(e, 1 / L); float x = (k * k + l1 * l1 - l2 * l2) / (2 * k), y = sqrtf(fmaxf(l1 * l1 - x * x, 0)); V p = men(hacia, por(e, pe(hacia, e))); return mas(h, mas(por(e, x), por(uni(p), y))); }
static void de_pie(V p, float ang, int tela, int pose, float f) {   // ang: hacia dónde mira (0, +x; pi/2, hacia dentro); pose 0 parado, 1 con una herramienta, 2 andando
    if (NGE >= MAXG) return; Cuerpo *c = G + NGE++; memset(c, 0, sizeof *c); c->ropa = 1; c->tela = tela; const V F = v3(cosf(ang), sinf(ang), 0), L = v3(-sinf(ang), cosf(ang), 0); const float s = sinf(f), b = pose == 2 ? 0.03f * fabsf(cosf(f)) : 0.006f * sinf(TT * 1.3f + tela);
    #define Q(a, l, h) mas(p, mas(por(F, a), mas(por(L, l), v3(0, 0, h))))
    c->pel = Q(0, 0, 0.95f + b); c->pec = Q(0.03f, 0, 1.42f + b); c->cab = Q(0.06f, 0.02f * sinf(TT * 0.8f + 2 * tela), 1.655f + b); c->arr = v3(0, 0, 1); c->lado = L;
    if (pose == 2) { c->ti = Q(0.30f * s, 0.10f, 0.09f + 0.10f * fmaxf(0, cosf(f))); c->td = Q(-0.30f * s, -0.10f, 0.09f + 0.10f * fmaxf(0, -cosf(f))); c->mi = Q(-0.24f * s + 0.05f, 0.25f, 0.95f); c->md = Q(0.24f * s + 0.05f, -0.25f, 0.95f); }
    else { c->ti = Q(0.03f, 0.13f, 0.09f); c->td = Q(-0.04f, -0.13f, 0.09f); if (pose == 1) { c->mi = Q(0.34f, 0.16f, 1.02f + 0.05f * s); c->md = Q(0.40f, -0.10f, 1.12f + 0.05f * s); } else { c->mi = Q(0.08f, 0.26f, 0.90f); c->md = Q(tela % 3 ? 0.08f : 0.22f, -0.25f, tela % 3 ? 0.90f : 1.02f); } }
    c->pi = mas(c->ti, mas(por(F, 0.17f), v3(0, 0, -0.04f))); c->pd = mas(c->td, mas(por(F, 0.17f), v3(0, 0, -0.04f)));
    V hi = mas(c->pec, por(L, 0.175f)), hd = mas(c->pec, por(L, -0.175f)), at = v3(-0.5f * F.x, -0.5f * F.y, -1); c->ci = codo(hi, c->mi, 0.29f, 0.27f, mas(at, por(L, 0.5f))); c->cd = codo(hd, c->md, 0.29f, 0.27f, mas(at, por(L, -0.5f))); c->ri = codo(mas(c->pel, por(L, 0.09f)), c->ti, 0.44f, 0.44f, F); c->rd = codo(mas(c->pel, por(L, -0.09f)), c->td, 0.44f, 0.44f, F); ajusta(c);
}
typedef struct { float t; V n; int cual, mat; } ToqueG;
static int da_gente(V o, V d, float tm, ToqueG *h) {   // solo se miran los cuerpos que el rayo puede tocar
    int l[MAXG], n = 0; float a = 1e9f, b = 0; for (int i = 0; i < NGE; i++) { V s = men(G[i].cen, o); float k = pe(s, d), e = pe(s, s) - k * k, r = G[i].r; if (e > r * r || k + r < 0) continue; float m = sqrtf(r * r - e); if (k - m > tm) continue; l[n++] = i; a = fminf(a, k - m); b = fmaxf(b, k + m); }
    if (!n) return 0; float t = fmaxf(a, 0.02f); b = fminf(b, tm);
    for (int s = 0; s < 160 && t < b; s++) { V p = mas(o, por(d, t)); float e = 1e9f; int c = 0, m = 0; for (int i = 0; i < n; i++) { const Cuerpo *g = G + l[i]; float w = lar(men(p, g->cen)) - g->r; if (w > e) continue; if (w > 0.4f) { if (w < e) e = w; continue; } int k; float f = persona(p, g, &k); if (f < e) { e = f; c = l[i]; m = k; } }
        if (e < 0.004f) { const float x = 0.006f; const Cuerpo *g = G + c; h->t = t; h->cual = c; h->mat = m; h->n = uni(v3(persona(v3(p.x + x, p.y, p.z), g, 0) - e, persona(v3(p.x, p.y + x, p.z), g, 0) - e, persona(v3(p.x, p.y, p.z + x), g, 0) - e)); return 1; } t += fmaxf(e * 0.92f, 0.005f); }
    return 0;
}

// ---- La camioneta, vista de costado: cajas y ruedas. ----
static float COX; static const float COY = 9;
static float coche(V p, int *m) {   // mira hacia -x
    V q = v3(-(p.x - COX), p.y - COY, p.z - S2); float a, d;
    #define CJ(cx_, cy_, cz_, hx, hy, hz, ra) (lar(v3(fmaxf(fabsf(q.x - (cx_)) - (hx) + (ra), 0), fmaxf(fabsf(q.y - (cy_)) - (hy) + (ra), 0), fmaxf(fabsf(q.z - (cz_)) - (hz) + (ra), 0))) - (ra))
    d = CJ(0, 0, 0.78f, 2.55f, 0.95f, 0.34f, 0.10f); *m = 0; a = CJ(0.25f, 0, 1.40f, 0.72f, 0.86f, 0.42f, 0.16f); if (a < d) { d = a; *m = q.z > 1.22f && q.z < 1.66f && fabsf(q.x - 0.25f) < 0.60f ? 1 : 0; } a = fmaxf(CJ(-1.55f, 0, 1.16f, 1.0f, 0.95f, 0.26f, 0.05f), -CJ(-1.55f, 0, 1.40f, 0.92f, 0.86f, 0.42f, 0.03f)); if (a < d) { d = a; *m = 0; }
    for (int i = 0; i < 2; i++) { float x = q.x - (i ? 1.62f : -1.55f), z = q.z - 0.40f, r = sqrtf(x * x + z * z); a = fmaxf(r - 0.40f, fabsf(fabsf(q.y) - 0.80f) - 0.14f); if (a < d) { d = a; *m = r < 0.22f ? 3 : 2; } } return d;
}

// ---- La luz de dentro: una fila de lámparas en la pared del fondo de cada galería, las del casco y los faros. ----
typedef struct { V p, c; } Foco;
static Foco FC[12]; static int NFC; static float LU1, LU2;
#define PASO_L 17.5f
static V luz(V p, V n) {
    const int n2 = p.z < -415; const float L = n2 ? LU2 : LU1, z = (n2 ? S2 : S1) + 7.5f; V s = v3(0, 0, 0);
    if (L > 0.002f) { const float amb = 0.018f + 0.014f * n.z; s = por(v3(1.0f, 0.70f, 0.40f), amb * L); int i0 = (int)floorf(p.x / PASO_L); const float fi = p.y > 48 ? 70 : 29.0f;
        for (int k = -1; k <= 2; k++) for (int j = 0; j < 2; j++) { const V q = v3((i0 + k + 0.5f) * PASO_L, j ? 3.0f + (p.y > 48 ? 67 : 0) : fi + (p.y > 48 ? 29 : 0), z + 1.5f * j); if (q.x > 146) continue; V e = men(q, p); float r2 = pe(e, e), c = pe(e, n) / sqrtf(r2 + 1e-4f); if (c > 0) s = mas(s, por(v3(1.0f, 0.66f, 0.33f), L * (j ? 19.0f : 16.0f) * c / (r2 + 16))); } }
    for (int i = 0; i < NFC; i++) { V e = men(FC[i].p, p); float r2 = pe(e, e), c = pe(e, n) / sqrtf(r2 + 1e-4f); if (c > 0) s = mas(s, por(FC[i].c, c / (r2 + 1.2f))); }
    if (COX < 900 && n2) { V e = men(p, v3(COX - 2.6f, COY, S2 + 0.85f)); float r = lar(e), k = -e.x / (r + 1e-3f); if (k > 0.80f) s = mas(s, por(v3(1.0f, 0.93f, 0.78f), 42 * paso(0.86f, 0.985f, k) * fmaxf(0.10f, -pe(e, n) / (r + 1e-3f)) / (r * r * 0.10f + 6))); }
    return s;
}

// ---- El agua que cae y la que sube. ----
static float CHO;
static inline float R_ch(float z) { return 0.5f * ANC * (1 + 0.55f * paso(T1, S1, z)) + 0.25f; }
static V agua_mina(V p, V d, float t, float pix, V l) {   // una superficie marrón y revuelta
    const float pie = t * pix; V n = v3(0, 0, 1); for (int i = 0; i < 3; i++) { static const float LA[3] = {6, 1.9f, 0.6f}; float k = 1 - paso(0.1f, 0.45f, pie / LA[i]), u = p.x / LA[i] + 1.3f * TT, v = p.y / LA[i], a = ruido3(u, v, TT + i); if (k > 0) { n.x -= 0.45f * k * (ruido3(u + 0.25f, v, TT + i) - a); n.y -= 0.45f * k * (ruido3(u, v + 0.25f, TT + i) - a); } }
    n = uni(n); const float co = fmaxf(0.03f, -pe(d, n)), F = 0.03f + 0.75f * powf(1 - co, 5), e = CHO > 0 ? paso(26, 3, fabsf(p.x)) : 0, f = fbm(p.x * 0.55f + 2.2f * TT, p.y * 0.55f, TT, 4); V c = mul(mix3(v3(0.150f, 0.092f, 0.046f), v3(0.60f, 0.52f, 0.42f), paso(0.62f - 0.25f * e, 0.80f - 0.15f * e, f)), l); return mas(por(c, 1 - F), por(v3(1.0f, 0.66f, 0.33f), F * 0.30f * LU1));
}

// ---- Dentro de una galería: se sigue el rayo desde el corte hasta la roca, el suelo, el agua o alguien. ----
static V dentro(const Cuadro *q, V o, V d, float t0, float pix, float *prof) {
    float t = t0, tm = t0 + 420; int coch = 0, mc = 0; ToqueG hg; const float za = q->llena; float tw = d.z < -1e-5f ? (za - o.z) / d.z : 1e9f; if (tw < t0) tw = 1e9f;
    const int hay = NGE && da_gente(o, d, tm, &hg); const float tg = hay ? hg.t : 1e9f; V p;
    for (int i = 0; i < 240 && t < tm; i++) { p = mas(o, por(d, t)); float e = -hueco(p, 1); if (COX < 900 && p.z < -415) { int m; float c = coche(p, &m); if (c < e) { e = c; if (c < 0.010f + 0.0004f * t) { coch = 1; mc = m; break; } } } if (e < 0.010f + 0.0004f * t) break; t += fminf(e * 0.80f, 9); if (t > tg || t > tw) break; }
    V nie = por(v3(1.0f, 0.66f, 0.36f), 0.020f * (mas(o, por(d, t0)).z < -415 ? LU2 : LU1)); float tf; V c;
    if (tg < t && tg < tw) { tf = tg; p = mas(o, por(d, tg)); static const V ROP[5] = {{0.040f, 0.080f, 0.200f}, {0.055f, 0.095f, 0.180f}, {0.340f, 0.130f, 0.030f}, {0.050f, 0.070f, 0.140f}, {0.120f, 0.110f, 0.095f}}; const int w = G[hg.cual].tela;
        V k = hg.mat == CASCO ? (w % 4 == 1 ? v3(0.66f, 0.44f, 0.04f) : v3(0.70f, 0.70f, 0.68f)) : hg.mat == PIEL ? (w % 3 ? v3(0.28f, 0.15f, 0.09f) : v3(0.12f, 0.062f, 0.036f)) : hg.mat == CHAQUETA || hg.mat == ARNES || hg.mat == PANTALON ? ROP[w % 5] : v3(0.045f, 0.040f, 0.036f);
        V l = luz(p, hg.n); l = mas(l, por(mas(luz(p, v3(0, -1, 0)), luz(p, v3(0, 0, 1))), 0.10f)); const float bo = powf(1 - fmaxf(0, -pe(d, hg.n)), 3); c = mas(mul(k, l), por(v3(1.0f, 0.66f, 0.34f), 0.05f * bo * (p.z < -415 ? LU2 : LU1))); }
    else if (tw < t && tw < 1e8f) { tf = tw; p = mas(o, por(d, tw)); c = agua_mina(p, d, tw, pix, luz(p, v3(0, 0, 1))); }
    else { tf = t; const float e = fmaxf(0.03f, t * pix); int m; V n;
        if (coch) { const float g = coche(p, &m); n = uni(v3(coche(v3(p.x + 0.01f, p.y, p.z), &m) - g, coche(v3(p.x, p.y + 0.01f, p.z), &m) - g, coche(v3(p.x, p.y, p.z + 0.01f), &m) - g)); V k = mc == 0 ? v3(0.62f, 0.62f, 0.58f) : mc == 1 ? v3(0.03f, 0.04f, 0.05f) : mc == 2 ? v3(0.022f, 0.022f, 0.022f) : v3(0.4f, 0.4f, 0.4f); c = mul(k, mas(luz(p, n), por(v3(0.16f, 0.145f, 0.12f), 0.55f + 0.45f * n.z - 0.25f * n.y))); if (mc == 0 && p.x < COX - 2.50f && fabsf(p.z - S2 - 0.85f) < 0.16f && fabsf(fabsf(p.y - COY) - 0.68f) < 0.18f) c = v3(6, 5.4f, 4.4f); if (mc == 0 && p.x > COX + 2.50f && fabsf(p.z - S2 - 0.85f) < 0.14f && fabsf(fabsf(p.y - COY) - 0.76f) < 0.14f) c = v3(2.2f, 0.10f, 0.05f); }
        else { const float g = hueco(p, 1); n = uni(v3(g - hueco(v3(p.x + e, p.y, p.z), 1), g - hueco(v3(p.x, p.y + e, p.z), 1), g - hueco(v3(p.x, p.y, p.z + e), 1))); float s; V k = terreno(p.x + 0.35f * p.y, p.z + 0.05f * p.y, tf * pix, &s); k = mix3(k, v3(0.42f, 0.42f, 0.43f), 0.45f);
            float ao = 1; for (int i = 1; i <= 3; i++) ao -= 0.20f * lim(1 - (-hueco(mas(p, por(n, 0.9f * i)), 0)) / (0.9f * i), 0, 1); if (n.z > 0.6f) { k = por(k, 0.72f); for (int i = 0; i < NGE; i++) { const float a = p.x - G[i].cen.x, b = p.y - G[i].cen.y, r = a * a + b * b; if (r < 1.1f && fabsf(p.z - G[i].cen.z) < 2) ao *= 0.30f + 0.70f * paso(0.05f, 1.0f, r); } }
            if (COX < 900 && n.z > 0.6f && p.z < -415) { const float a = fmaxf(fabsf(p.x - COX) - 2.4f, 0), b = fmaxf(fabsf(p.y - COY) - 0.8f, 0); ao *= 0.25f + 0.75f * paso(0, 0.9f, sqrtf(a * a + b * b)); } c = mul(k, por(luz(p, n), ao)); }
    }
    // Las lámparas del fondo, encendidas, se ven como un punto de luz (los halos van aparte); y un poco de polvo en el aire.
    *prof = tf; const float f = 1 - expf(-(tf - t0) * 0.0065f); c = mas(por(c, 1 - f), por(nie, f * 9));
    if (CHO > 0 && p.z > S1 - 1) {   // la columna de agua, delante o detrás
        const float a = d.x * d.x + d.y * d.y, cx = 0, cy = 7, b = (o.x - cx) * d.x + (o.y - cy) * d.y, R = R_ch(p.z) * (0.85f + 0.3f * fbm(p.z * 0.25f + 9 * TT, 3, TT, 2)), k = b * b - a * ((o.x - cx) * (o.x - cx) + (o.y - cy) * (o.y - cy) - R * R); if (k > 0) { const float tc = (-b - sqrtf(k)) / a; if (tc > t0 * 0.9f && tc < tf) { V s = mas(o, por(d, tc)); if (s.z < T1 + 1 && s.z > S1 - 1 && s.z < T1 + 1 - (1 - CHO) * 25) { const float bo = sqrtf(k) / (sqrtf(a) * R), u = atan2f(s.x - cx, s.y - cy), n = 0.6f * ruido3(u * 3 / (0.3f + 0.2f * ANC), s.z * 0.30f + 11 * TT, 1) + 0.4f * ruido3(u * 9 / (0.3f + 0.2f * ANC), s.z * 0.9f + 24 * TT, 5); V w = mix3(v3(0.22f, 0.15f, 0.085f), v3(0.85f, 0.80f, 0.72f), paso(0.35f, 0.72f, n)); c = mix3(c, mul(w, mas(por(luz(s, v3(0, -1, 0)), 1.2f), v3(0.10f, 0.09f, 0.08f))), paso(0, 0.45f, bo + 0.5f * (n - 0.4f))); *prof = tc; } } }
    }
    return c;
}

// ---- Por encima: el lago, la otra orilla, la torre y la entrada de la mina. ----
static V arriba(const Cuadro *q, V o, V d, float *prof) {
    *prof = 1e6f; if (d.z < -1e-5f) { const float t = (NIV - o.z) / d.z; V p = mas(o, por(d, t)); if (p.y < 900) { *prof = t; V n = v3(0.03f * (ruido3(p.x / 5, p.y / 9, TT * 0.6f) - 0.5f), 0.05f * (ruido3(p.x / 5, p.y / 9, 7 + TT * 0.6f) - 0.5f), 1); n = uni(n); V R = men(d, por(n, 2 * pe(d, n))); R.z = fabsf(R.z) + 0.02f; float F = 0.04f + 0.8f * powf(1 - fmaxf(0.02f, -pe(d, n)), 5); if (p.x > 96 + 6 * sinf(p.y * 0.05f)) return por(v3(0.070f, 0.085f, 0.035f), 0.9f * (0.7f + 0.6f * fbm(p.x / 9, p.y / 9, 3, 3)) * (C_HOR.y + 0.3f)); return mas(por(v3(0.030f, 0.040f, 0.034f), 1 - F), por(cielo(uni(R), 0), F)); } }
    const float a = d.x / (fabsf(d.y) + 1e-4f), e = d.z; const float h = 0.010f + 0.014f * fbm(a * 30, 3, 1, 4) + (o.z < 60 ? 0.010f : 0); if (e < h) return por(mix3(v3(0.030f, 0.042f, 0.022f), v3(0.065f, 0.070f, 0.038f), ruido3(a * 300, e * 300, 1)), C_HOR.y + 0.25f); return cielo(d, 0);
}
static float broca(V r, float gi, int *m) {   // la sarta y, abajo, la broca de tres conos; r.z, desde el fondo del agujero; m: 0 tubo, 1 cuerpo, 2 conos
    const float ro = sqrtf(r.x * r.x + r.y * r.y), an = atan2f(r.y, r.x) - gi; float d = ro - (r.z < 2.6f ? 0.112f - 0.010f * paso(0.35f, 0.75f, sinf(an * 3 - r.z * 5.0f)) : 0.064f + 0.022f * paso(0.30f, 0.24f, fabsf(fmodf(r.z, 9.1f) - 3.1f))); *m = 0; d = fmaxf(d, 0.50f - r.z);
    const float cu = fmaxf(ro - mezcla(0.158f, 0.108f, paso(0.26f, 0.62f, r.z)), fmaxf(0.20f - r.z, r.z - 0.62f)) * 0.9f; if (cu < d) { d = cu; *m = 1; }
    for (int k = 0; k < 3; k++) { const float b = gi + 2.0944f * k, cb = cosf(b), sb = sinf(b); const V w = v3(r.x * cb + r.y * sb - 0.092f, -r.x * sb + r.y * cb, r.z - 0.105f); const V ax = v3(0.80f, 0, 0.60f); const float u = pe(w, ax), v = lar(men(w, por(ax, u))), ph = atan2f(w.y, pe(w, v3(-0.60f, 0, 0.80f))) - 2.3f * gi, R = 0.088f - 0.42f * fmaxf(0, -u) - 0.25f * fmaxf(0, u); float di = 0.013f * paso(-0.1f, 0.6f, sinf(ph * 8 + (int)floorf((u + 0.2f) / 0.032f) * 1.7f)) * paso(-0.4f, 0.5f, sinf((u + 0.2f) / 0.032f * 6.2832f)); const float e = fmaxf(v - R - di, fabsf(u) - 0.085f) * 0.7f; if (e < d) { d = e; *m = 2; } }
    return d;
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    if (d.y < 1e-5f) { *prof = 1e6f; return cielo(d, 0); } const float t = -o.y / d.y; V p = mas(o, por(d, t)); const float x = p.x, z = p.z, pie = t * pix, le = lecho(x);
    if (z > fmaxf(le, x < 96 ? NIV : -99) || (CRA > 0 && z > le && z > NIV)) { V c = arriba(q, o, d, prof); if (z > le && z < NIV + 0.01f && x < 96) c = v3(0, 0, 0); return c; }
    *prof = t;
    if (z > le) {   // el agua, cortada: una lámina de tres metros, clara para que se vea
        const float s = NIV - z; V c = mix3(v3(0.190f, 0.330f, 0.330f), v3(0.075f, 0.150f, 0.155f), paso(0, 3.2f, s)); if (CRA > 0.02f) c = mix3(c, v3(0.27f, 0.20f, 0.125f), 0.75f * paso(0, 0.4f, CRA)); c = por(c, 0.85f + 0.3f * fbm(x / 7 + TT * 0.3f, z / 2 - TT * 0.2f, 3, 3)); return mix3(c, v3(0.75f, 0.85f, 0.84f), 1 - paso(0.10f, 0.22f + 1.2f * pie, s));
    }
    // El agujero de la perforación: 36 cm. De lejos es una línea (la pinta prepara()); de cerca, un tubo con su sarta y su broca.
    if (fabsf(x) < 0.5f * ANC && ANC > 1.2f && z > T1 - 1 && z < le + 1 && CHO > 0) { const float u = x / (0.5f * ANC), n = 0.6f * ruido3(x * 1.2f, z * 0.10f + 7 * TT, 2) + 0.4f * ruido3(x * 3.5f, z * 0.35f + 16 * TT, 4); return mix3(mix3(v3(0.20f, 0.135f, 0.075f), v3(0.74f, 0.68f, 0.58f), paso(0.45f, 0.78f, n)), v3(0.05f, 0.035f, 0.02f), 0.8f * powf(fabsf(u), 6)); }
    if (ANC < 0.5f && pie < 0.05f && fabsf(x) < 0.18f && z > -POZ - 0.02f) {
        const V oo = v3(q->ox, q->oy, q->oz); float s = t - 0.24f / d.y; for (int i = 0; i < 110; i++) { V r = mas(oo, por(d, s)); r.x -= q->tiembla * 0.4f * sinf(TT * 71); r.z -= q->tiembla * sinf(TT * 53) - POZ; int m; const float e = broca(r, q->vueltas * 6.2832f, &m), pared = 0.18f - sqrtf(r.x * r.x + r.y * r.y);
            if (e < 0.0012f) { const float h = 0.0025f, gi = q->vueltas * 6.2832f; int k; V n = uni(v3(broca(v3(r.x + h, r.y, r.z), gi, &k) - e, broca(v3(r.x, r.y + h, r.z), gi, &k) - e, broca(v3(r.x, r.y, r.z + h), gi, &k) - e)); const V L1 = uni(v3(-0.75f, -0.55f, 0.45f)), L2 = uni(v3(0.85f, -0.30f, 0.25f));
                const float l = 0.10f + 0.95f * fmaxf(0, pe(n, L1)) + 0.30f * fmaxf(0, pe(n, L2)), g = powf(fmaxf(0, pe(n, uni(men(L1, d)))), 40), su = 0.55f + 0.9f * fbm(r.x * 22, r.y * 22, r.z * 7, 3); const V K = m == 0 ? v3(0.25f, 0.25f, 0.27f) : m == 1 ? v3(0.52f, 0.30f, 0.07f) : v3(0.33f, 0.31f, 0.30f); return mas(por(K, l * su), por(v3(1, 0.97f, 0.92f), 0.55f * g)); }
            if (pared < 0.001f && r.y > 0) { float w = 0.5f + 0.9f * fbm(r.x * 14, r.y * 14, z * 5, 3); return por(v3(0.110f, 0.078f, 0.050f), w * (0.20f + 0.55f * fmaxf(0, 0.3f - r.x / 0.18f * 0.8f))); } s += fmaxf(0.002f, fminf(e, r.y > 0 ? pared + 0.001f : 0.05f) * 0.75f); }
        return v3(0.02f, 0.015f, 0.01f);
    }
    if (z < -300 || fabsf(x - XP) < 6) { V a = v3(x, 0, z); const float h = hueco(a, 1);
        if (h < 0 && z < q->llena) { const float s = q->llena - z; V c = mix3(v3(0.300f, 0.200f, 0.110f), v3(0.150f, 0.092f, 0.048f), paso(0, 16, s)); c = por(c, 0.70f + 0.6f * fbm(x / 9 + TT * 0.9f, z / 4 - TT * 0.7f, TT * 0.5f, 3)); if (CHO > 0 && z > S1 - 1) c = mix3(c, v3(0.62f, 0.54f, 0.43f), 0.75f * paso(22, 2, fabsf(x)) * paso(0.35f, 0.7f, fbm(x / 3 + TT * 2, z / 3 + TT * 3, 4, 3))); return mix3(por(c, 0.95f), v3(0.62f, 0.50f, 0.36f), 1 - paso(0.10f, 0.35f + 1.0f * pie, s)); }
        if (h < 0) return dentro(q, o, d, t, pix, prof); float s; V c = por(terreno(x, z, pie, &s), q->roca * (0.72f + 0.50f * expf(-h / 16))); const float L = z < -415 ? LU2 : LU1; c = mas(c, por(v3(0.55f, 0.32f, 0.13f), 0.24f * L * expf(-h / 0.9f))); return por(c, 1 - 0.55f * (1 - paso(0.0f, 0.25f + pie, h))); }
    float s; V c = por(terreno(x, z, pie, &s), q->roca * (z > -60 ? 1.15f : mezcla(0.80f, 1.15f, paso(-110, -60, z)))); if (CHO > 0 || CRA > 0) c = por(c, 1 - 0.35f * paso(5, 0, fabsf(fabsf(x) - 0.5f * ANC)) * (z > T1)); const float b = le - z; return mix3(por(c, 0.5f), c, paso(0, 0.6f + pie, b));
}
static void prepara(Cuadro *q) {
    luz_del_dia(q); if (!NSA) excava(); NIV = q->nivel; CRA = q->crater; ANC = q->ancho; POZ = q->pozo; LU1 = q->luces; LU2 = q->luces2; COX = q->coche; CHO = q->chorro; NGE = NFC = 0;
    const V ref = v3(0, 0, -POZ), hierro = v3(0.10f, 0.10f, 0.11f); punto("broca", ref); punto("lago", v3(0, 0, NIV)); punto("fondo", v3(0, 0, -3)); punto("techo", v3(0, 0, T1)); punto("suelo", v3(0, 0, S1)); punto("suelo2", v3(0, 0, S2)); punto("cima", v3(0, 0, 45)); punto("m100", v3(0, 0, -100)); punto("m200", v3(0, 0, -200)); punto("m300", v3(0, 0, -300)); punto("ascensor", v3(XP, 0, -200)); punto("agua2", v3(0, 0, q->llena));
    // La perforación, de lejos.
    if (ANC < 1.21f && CAM.y < -9) { linea(v3(0, -0.05f, 0), v3(0, -0.05f, -POZ), 0.36f, 3.2f, q->chorro > 0 ? v3(0.45f, 0.60f, 0.62f) : v3(0.035f, 0.032f, 0.030f)); if (q->chorro <= 0) linea(v3(0, -0.06f, 0), v3(0, -0.06f, -POZ), 0.12f, 1.2f, v3(0.75f, 0.36f, 0.10f)); }
    if (q->torre > 0.5f && CAM.z > -140) {   // la plataforma y su torre
        for (int i = 0; i < 9; i++) { const float k = i / 9.0f, k2 = (i + 1) / 9.0f, w = mezcla(4.7f, 1.1f, k), v = mezcla(4.7f, 1.1f, k2), z = mezcla(8, 45, k), s = mezcla(8, 45, k2); linea(v3(-w, 1, z), v3(-v, 1, s), 0.42f, 2.0f, hierro); linea(v3(w, 1, z), v3(v, 1, s), 0.42f, 2.0f, hierro); linea(v3(-w, 1, z), v3(w, 1, z), 0.20f, 1.0f, hierro); linea(v3(-w, 1, z), v3(v, 1, s), 0.15f, 0.8f, hierro); linea(v3(w, 1, z), v3(-v, 1, s), 0.15f, 0.8f, hierro); }
        tramo(v3(-38, 1, 0.6f), v3(14, 1, 0.6f), 3.6f, 3, v3(0.20f, 0.075f, 0.045f), 0, 0); tramo(v3(-6, 1, 7.6f), v3(6, 1, 7.6f), 0.7f, 2, v3(0.25f, 0.25f, 0.26f), 0, 0); for (int i = 0; i < 2; i++) linea(v3(i ? 4.6f : -4.6f, 1, 2.4f), v3(i ? 4.6f : -4.6f, 1, 7.6f), 0.6f, 1.5f, v3(0.40f, 0.30f, 0.08f)); tramo(v3(-36, 1, 5), v3(-22, 1, 5), 5, 2, v3(0.50f, 0.48f, 0.44f), 0, 0); linea(v3(0, 1, 44), v3(0, 0, 0), 0.25f, 1.4f, hierro); }
    if (CAM.z > -140) {   // en la isla, el castillete del pozo
        for (int i = 0; i < 2; i++) { const float s = i ? 1 : -1; linea(v3(XP + s * 5, 3, 3), v3(XP + s * 1.6f, 3, 34), 0.8f, 1.8f, hierro); } for (int i = 0; i < 5; i++) { const float k = i / 5.0f, w = mezcla(5, 1.6f, k), v = mezcla(5, 1.6f, k + 0.2f), z = 3 + 31 * k; linea(v3(XP - w, 3, z), v3(XP + v, 3, z + 6.2f), 0.3f, 1.0f, hierro); linea(v3(XP + w, 3, z), v3(XP - v, 3, z + 6.2f), 0.3f, 1.0f, hierro); } linea(v3(XP - 3, 3, 34.5f), v3(XP + 3, 3, 34.5f), 1.4f, 2.0f, hierro); linea(v3(XP + 1.6f, 3, 33), v3(XP + 22, 3, 5), 0.8f, 1.6f, hierro); tramo(v3(XP + 16, 3, 7), v3(XP + 44, 3, 7), 8, 3, v3(0.34f, 0.33f, 0.31f), 0, 0); }
    if (q->jaula > -900) { linea(v3(XP, 1, 30), v3(XP, 1, q->jaula + 2.6f), 0.10f, 1.4f, v3(0.05f, 0.05f, 0.05f)); tramo(v3(XP - 2, 1, q->jaula + 1.3f), v3(XP + 2, 1, q->jaula + 1.3f), 2.6f, 3, v3(1.6f, 0.95f, 0.35f), 0, 0); halo(v3(XP, 1, q->jaula + 1.3f), v3(0.8f, 0.42f, 0.14f), 5, 8); }
    // Las lámparas que se ven, y su resplandor.
    for (int n = 0; n < 2; n++) { const float L = n ? LU2 : LU1, z = (n ? S2 : S1) + 7.5f; if (L < 0.01f) continue; for (int i = -15; i < 9; i++) { const V p = v3((i + 0.5f) * PASO_L, 28.6f, z); if (fabsf(p.x - CAM.x) > 420 || (n && p.x < -200)) continue; V l = p; l.y = 28.4f; int en_cruce = 0; for (int k = 0; k < NSA; k++) if (SA[k].y1 > 200 && p.x > SA[k].x0 - 1 && p.x < SA[k].x1 + 1 && fabsf(SA[k].z0 - (z - 7.5f)) < 1) en_cruce = 1; if (en_cruce) continue; halo(l, por(v3(1.0f, 0.62f, 0.28f), 1.15f * L), 0.55f, 2.0f); halo(l, por(v3(0.9f, 0.50f, 0.20f), 0.10f * L), 4.5f, 5); } }
    // La gente: hasta cincuenta en el primer nivel y los del segundo, trabajando.
    const int N1 = (int)(q->gente1 + 0.5f), N2 = (int)(q->gente2 + 0.5f); const float dc = fabsf(CAM.y);
    if (N1 > 0 && dc < 330) { int n = 0; for (int f = 0; f < 5 && n < N1; f++) for (int i = 0; i < 10 && n < N1; i++, n++) { const float x = -8.4f + 1.86f * i + 0.93f * (f & 1) + 0.75f * (azar(n, 1, 31) - 0.5f), y = 7.0f + 2.5f * f + 0.9f * (azar(n, 2, 31) - 0.5f), a = 6.2832f * azar(n, 3, 31); de_pie(v3(x, y, S1 + 0.02f), n % 3 ? -1.57f + 1.1f * (azar(n, 4, 31) - 0.5f) * 2 : a, n, 0, 0); const Cuerpo *g = G + NGE - 1; const V L = mas(g->cab, mas(por(g->fre, 0.13f), v3(0, 0, 0.09f))); const float k = fmaxf(0.25f, -g->fre.y); halo(L, por(v3(1.0f, 0.95f, 0.82f), 0.85f * k), 0.07f, 1.6f); halo(L, por(v3(0.9f, 0.85f, 0.72f), 0.10f * k), 0.42f, 3); }
        for (int i = 0; i < 5; i++) FC[NFC++] = (Foco){v3(-7 + 3.6f * i, 3.5f, S1 + 2.2f), v3(0.42f, 0.40f, 0.35f)}; }
    if (N2 > 0 && dc < 330) for (int i = 0; i < N2; i++) { static const float X2[6] = {-92, -89.4f, -94.8f, -87.6f, -97.2f, -90.6f}, Y2[6] = {9, 11.5f, 12, 8, 9.5f, 14.5f}; const float a = mezcla(i % 2 ? 2.5f : 3.5f, 0.05f, q->miran); de_pie(v3(X2[i], Y2[i], S2 + 0.02f), a, i + 2, q->miran > 0.5f ? 0 : 1, 5 * TT + 2 * i); const Cuerpo *g = G + NGE - 1; const V L = mas(g->cab, mas(por(g->fre, 0.13f), v3(0, 0, 0.09f))); halo(L, v3(0.85f, 0.80f, 0.68f), 0.09f, 1.8f); halo(L, v3(0.10f, 0.095f, 0.08f), 0.6f, 4); if (NFC < 12) FC[NFC++] = (Foco){mas(g->cab, mas(por(g->fre, 0.9f), v3(0, -0.4f, -0.1f))), v3(1.0f, 0.93f, 0.78f)}; if (!i) punto("hondos", g->cab); }
    if (COX < 900) for (int i = -1; i < 2; i += 2) { const V L = v3(COX - 2.62f, COY + 0.68f * i, S2 + 0.85f); halo(L, v3(1.5f, 1.35f, 1.05f), 0.16f, 3); halo(L, v3(0.16f, 0.145f, 0.11f), 0.9f, 8); halo(v3(COX + 2.6f, COY + 0.76f * i, S2 + 0.85f), v3(0.9f, 0.05f, 0.02f), 0.16f, 2); punto("coche", v3(COX, COY, S2 + 1.9f)); } else punto("coche", v3(0, 0, S2));
    // El edificio de ocho pisos, dibujado con luz dentro de la galería.
    if (q->pisos > 0) { const float X0 = -5.6f, X1 = 5.6f, Y = 12; const V n = v3(1.5f, 0.50f, 0.10f); for (int i = 0; i < 8; i++) { const float k = lim(q->pisos - i, 0, 1); if (k <= 0) continue; const float z = S1 + 3 * i, s = z + 3 * k; linea(v3(X0, Y, z), v3(X0, Y, s), 0.13f, 3, n); linea(v3(X1, Y, z), v3(X1, Y, s), 0.13f, 3, n); if (k > 0.98f) { linea(v3(X0, Y, s), v3(X1, Y, s), 0.13f, 3, n); for (int v = 0; v < 4; v++) { const float x = X0 + 1.4f + 2.8f * v; if (i == 0 && v == 1) { linea(v3(x - 0.2f, Y, z), v3(x - 0.2f, Y, z + 2.2f), 0.09f, 2, n); linea(v3(x + 1.0f, Y, z), v3(x + 1.0f, Y, z + 2.2f), 0.09f, 2, n); linea(v3(x - 0.2f, Y, z + 2.2f), v3(x + 1.0f, Y, z + 2.2f), 0.09f, 2, n); continue; } linea(v3(x - 0.55f, Y, z + 0.9f), v3(x + 0.55f, Y, z + 0.9f), 0.08f, 1.8f, n); linea(v3(x - 0.55f, Y, z + 2.2f), v3(x + 0.55f, Y, z + 2.2f), 0.08f, 1.8f, n); linea(v3(x - 0.55f, Y, z + 0.9f), v3(x - 0.55f, Y, z + 2.2f), 0.08f, 1.8f, n); linea(v3(x + 0.55f, Y, z + 0.9f), v3(x + 0.55f, Y, z + 2.2f), 0.08f, 1.8f, n); } } } punto("azotea", v3(X1, Y, S1 + 3 * q->pisos)); punto("portal", v3(X1, Y, S1)); }
    // Donde cae el chorro, el agua salta.
    if (CHO > 0.95f && q->llena < T1 && dc < 330) for (int i = 0; i < 24; i++) { float a = 6.2832f * azar(i, 1, 41), e = TT * (1.1f + 0.7f * azar(i, 2, 41)) + azar(i, 3, 41); e -= floorf(e); const float r = (0.8f + 1.6f * ANC) * (0.4f + 1.4f * e), h = (1.2f + 1.1f * ANC) * 3.4f * e * (1 - e) * azar(i, 4, 41); halo(v3(r * cosf(a), 7 + 0.6f * r * sinf(a), fmaxf(q->llena, S1) + h), por(v3(0.12f, 0.10f, 0.075f), (1 - e) * LU1), 0.5f + 0.9f * e + 0.15f * ANC, 3); }
}
static void inicia(void) {}
