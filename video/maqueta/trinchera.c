// La tierra de nadie de la tregua de Navidad (corto 48; Flandes, del 24 al 26 de diciembre de 1914): dos trincheras en zigzag a menos de cien metros, los
// cráteres con hielo, las alambradas, los arbolitos con velas del lado alemán y los soldados de los dos bandos, con abrigo largo y gorra o casco de pincho.
// x a lo largo de las trincheras; y, de la inglesa (−42) a la alemana (+42); z arriba, en metros. El suelo y las sombras van en rejillas de 7 cm.
#define CAMPOS(X) \
    X(ox, 0) X(oy, -80) X(oz, 50) X(cx, 0) X(cy, 0) X(cz, 0) X(fov, 34) X(giro, 0) X(expo, 1) \
    X(hora, 0)      /* 0, de noche; 1, el amanecer del 25; 2, la mañana gris del 26 */ \
    X(luces, 0)     /* 0-1: arbolitos encendidos en el lado alemán, del centro hacia fuera */ \
    X(faroles, 0)   /* 0-1: faroles en el lado inglés */ \
    X(guardia, 0)   /* 1: soldados asomados a las dos trincheras; 2: solo la inglesa */ \
    X(salen, 0)     /* cuántos han salido ya, a pares desde el centro (0-420) */ \
    X(kx, 0) X(ky, 0) X(kz, 0) X(mx, 0) X(my, 0) X(mz, 0) X(mf, 30)   /* la cámara cuando empieza a llenarse: quien cae fuera de ese cuadro ya está allí */ \
    X(capitanes, 0) /* 1: los dos capitanes, cada uno de pie en su parapeto */ \
    X(saluda, 0)    /* 0-1: la mano a la visera */ \
    X(inclina, 0)   /* 0-1: la reverencia */ \
    X(baja, 0)      /* 0-1: cada uno baja a su trinchera */ \
    X(tiro, -1)     /* segundos desde el último disparo al aire del alemán */ \
    X(canones, 0)   /* 1: los fogonazos de los cañones en el horizonte */ \
    X(niebla, 1)
#include "base.h"

enum { BARRO, SACO, FONDO, HIELO };
#define NX 4000
#define NY 2160
static const float DM = 0.07f, GX = -140, GY = -75, YT = 42, PZ = 9.0f, AZ = 1.5f;
static float *AL, *SO; static uint8_t *TI;   // la altura, la sombra de la gente (0-1) y de qué es el suelo
static int HORA; static V SOL, KSOL, AMB, REB; static float TT;

// ---- El suelo. ----
static float eje_t(float x, float y, float Y, int *trav, float *esq) {   // a cuánto está el eje de la trinchera: tramos rectos y traveses; esq, 0 en las esquinas
    const int k = (int)floorf(x / PZ); float da = 1e9f, db = 1e9f;
    for (int i = k - 1; i <= k + 1; i++) {
        const float y0 = Y + (i & 1 ? AZ : -AZ), dx = fmaxf(fmaxf(i * PZ - x, x - (i + 1) * PZ), 0), ex = x - (i + 1) * PZ, ey = fmaxf(fabsf(y - Y) - AZ, 0);
        da = fminf(da, hypotf(dx, y - y0)); db = fminf(db, hypotf(ex, ey));
    }
    *trav = db < da; *esq = fabsf(da - db); return fminf(da, db);
}
static float altura(float x, float y, int *tipo) {
    float h = 0.9f * (fbm(x * 0.045f + 9, y * 0.045f, 1, 3) - 0.5f) + 0.20f * (fbm(x * 0.55f, y * 0.55f, 2, 4) - 0.5f) + 0.05f * (fbm(x * 3.1f, y * 3.1f, 5, 3) - 0.5f); *tipo = BARRO;
    const float C = 8.5f; const int I = (int)floorf(x / C), J = (int)floorf(y / C);
    for (int i = I - 1; i <= I + 1; i++) for (int j = J - 1; j <= J + 1; j++) {
        if (azar(i, j, 3) > 0.70f) continue; const float cx = (i + 0.15f + 0.7f * azar(i, j, 4)) * C, cy = (j + 0.15f + 0.7f * azar(i, j, 5)) * C, r = 1.0f + 2.1f * azar(i, j, 6) * azar(i, j, 7); if (fabsf(cy) + r > YT - 5) continue;
        const float d = hypotf(x - cx, y - cy) / r * (1 + 0.20f * (ruido3(x * 0.9f, y * 0.9f, 4) - 0.5f)); if (d > 1.8f) continue;
        h += -0.34f * r * (1 - paso(0.15f, 1.0f, d)) + 0.12f * r * expf(-powf((d - 1.08f) / 0.24f, 2)); if (d < 0.52f && azar(i, j, 8) < 0.65f) { h = fmaxf(h, -0.30f * r * 0.75f); if (d < 0.42f) *tipo = HIELO; }
    }
    for (int l = -1; l < 2; l += 2) {   // las dos trincheras; el parapeto, más alto hacia el enemigo
        int tv; float eq; const float d = eje_t(x, y, l * YT, &tv, &eq); if (d > 4.5f) continue; const int del = (y - l * YT) * l < 0; const float an = del ? 2.15f : 1.75f, mu = paso(0.82f, 0.96f, d) * (1 - paso(an - 0.55f, an + 0.35f, d));
        if (mu > 0.02f) { const float u = (tv ? y : x) / 0.62f + 0.5f * ((int)floorf(d / 0.34f) & 1), v = d / 0.34f, a = 2 * (u - floorf(u)) - 1, b = 2 * (v - floorf(v)) - 1, s = powf(fmaxf(0, 1 - a * a * a * a) * fmaxf(0, 1 - b * b), 0.45f);   // sacos terreros
            h = mezcla(h * 0.4f, (del ? 0.52f : 0.34f) + (0.13f * s + 0.10f * (azar((int)floorf(u), (int)floorf(v), l + 5) - 0.5f)) * (0.15f + 0.85f * paso(0.05f, 0.45f, eq)), mu); if (mu > 0.45f) *tipo = SACO; }
        const float ho = 1 - paso(0.64f, 0.88f, d); if (ho > 0) { h = mezcla(h, -1.95f + 0.10f * (fbm(x * 2, y * 2, 7, 3) - 0.5f), ho); if (ho > 0.3f) *tipo = FONDO; }
    }
    return h * paso(0, 9, fminf(fminf(x - GX, GX + NX * DM - x), fminf(y - GY, GY + NY * DM - y)));   // en el borde de la rejilla, llano
}
static inline float alto(float x, float y) {   // la rejilla, suavizada; fuera de ella, el borde
    const float u = lim((x - GX) / DM, 0, NX - 1.001f), v = lim((y - GY) / DM, 0, NY - 1.001f); const int i = (int)u, j = (int)v; const float a = u - i, b = v - j, *p = AL + (long)j * NX + i;
    return (p[0] * (1 - a) + p[1] * a) * (1 - b) + (p[NX] * (1 - a) + p[NX + 1] * a) * b;
}
static inline float en(const float *g, float x, float y) { const float u = (x - GX) / DM, v = (y - GY) / DM; if (u < 0 || v < 0 || u >= NX - 1 || v >= NY - 1) return 0; const int i = (int)u, j = (int)v; const float a = u - i, b = v - j, *p = g + (long)j * NX + i; return (p[0] * (1 - a) + p[1] * a) * (1 - b) + (p[NX] * (1 - a) + p[NX + 1] * a) * b; }
static void inicia(void) {
    AL = malloc(sizeof(float) * NX * NY); SO = malloc(sizeof(float) * NX * NY); TI = malloc((long)NX * NY);
    #pragma omp parallel for schedule(dynamic, 8)
    for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) { int t; AL[(long)j * NX + i] = altura(GX + i * DM, GY + j * DM, &t); TI[(long)j * NX + i] = t; }
}

// ---- Los soldados: abrigo largo con sus pliegues, cinto, botas, manoplas y gorra de plato o casco de pincho. ----
enum { ABRIGO, CINTO, BOTAS, MANOPLA, CARA, GORRA, CUERO, PUNTA, BUFANDA, NMS };
typedef struct { V p, ci, cd, mi, md, cen; float c, s, r, inc, paso; int bando, tela; } Sold;   // bando: 0 inglés, 1 alemán; las articulaciones, en su sistema (x delante, y izquierda)
#define MAXS 1000
static Sold S[MAXS]; static int NS;
static V codo(V h, V a, float l1, float l2, V hacia) { V e = men(a, h); float L = lar(e) + 1e-6f, k = fminf(L, (l1 + l2) * 0.998f); e = por(e, 1 / L); float x = (k * k + l1 * l1 - l2 * l2) / (2 * k), y = sqrtf(fmaxf(l1 * l1 - x * x, 0)); V p = men(hacia, por(e, pe(hacia, e))); return mas(h, mas(por(e, x), por(uni(p), y))); }
// pose: 0, quieto; 1, da la mano; 2, anda; 3, saluda (k: cuánto); 4, las manos abiertas a los lados.
static void soldado_en(V p, float ang, int bando, int pose, float k, float inc, int tela) {
    if (NS >= MAXS) return; Sold *g = S + NS++; memset(g, 0, sizeof *g); g->p = p; g->c = cosf(ang); g->s = sinf(ang); g->bando = bando; g->tela = tela; g->inc = inc; const V hi = v3(0, 0.185f, 1.40f), hd = v3(0, -0.185f, 1.40f);
    g->mi = v3(0.06f, 0.285f, 0.86f); g->md = v3(0.06f, -0.285f, 0.86f);
    if (pose == 1) g->md = v3(0.44f, -0.05f, 1.07f); else if (pose == 2) { g->paso = 0.20f * sinf(k); g->mi.x += 0.20f * sinf(k); g->md.x -= 0.20f * sinf(k); } else if (pose == 3) g->md = mix3(g->md, v3(0.115f, -0.125f, 1.70f), k); else if (pose == 4) { g->mi = v3(0.16f, 0.42f, 0.98f); g->md = v3(0.16f, -0.42f, 0.98f); }
    g->ci = codo(hi, g->mi, 0.29f, 0.27f, v3(-0.6f, 0.7f, -0.6f)); g->cd = codo(hd, g->md, 0.29f, 0.27f, pose == 3 ? v3(0.1f, -1, -0.3f) : v3(-0.6f, -0.7f, -0.6f)); g->cen = mas(p, v3(0, 0, 0.95f)); g->r = pose == 1 || pose == 4 ? 1.08f : 1.02f;
}
static inline float elipse(float x, float y, float z, float a, float b, float c) { const float k = sqrtf(x * x / (a * a) + y * y / (b * b) + z * z / (c * c)); return (k - 1) * fminf(a, fminf(b, c)); }
static float soldado(V P, const Sold *g, int *mat) {
    const V w = men(P, g->p); float x = w.x * g->c + w.y * g->s, y = -w.x * g->s + w.y * g->c, z = w.z, m[NMS]; for (int i = 0; i < NMS; i++) m[i] = 9;
    if (g->inc > 0.01f && z > 0.98f) { const float a = g->inc * paso(0.98f, 1.25f, z), c = cosf(a), s = sinf(a), u = x, v = z - 0.98f; x = u * c - v * s; z = 0.98f + u * s + v * c; }   // la reverencia
    const float u = lim((z - 0.40f) / 1.07f, 0, 1), an = 0.270f - 0.085f * paso(0, 0.55f, u) + 0.052f * paso(0.58f, 0.90f, u) - 0.105f * paso(0.91f, 1.03f, u), fo = 0.215f - 0.075f * paso(0, 0.55f, u) + 0.020f * paso(0.58f, 0.85f, u) - 0.045f * paso(0.91f, 1.03f, u);
    float dl = (sqrtf(x * x / (fo * fo) + y * y / (an * an)) - 1) * fo; const float dv = fabsf(z - 0.935f) - 0.535f, cu = pe(v3(x, y, 0), v3(x, y, 0)); if (dl < 0.1f) { const float a = atan2f(y, x); dl += 0.016f * (1 - u) * sinf(a * 8 + 3 * ruido3(z * 2, g->tela, 1)) + 0.010f * (ruido3(x * 14, y * 14, z * 9 + g->tela) - 0.5f); } (void)cu;
    float t = fminf(fmaxf(dl, dv + 0.03f), 0) + hypotf(fmaxf(dl, 0), fmaxf(dv + 0.03f, 0)) - 0.03f; const V q = v3(x, y, z);
    t = smin(t, smin(cap(q, v3(0, 0.180f, 1.40f), g->ci, 0.078f, 0.064f), cap(q, g->ci, g->mi, 0.064f, 0.054f), 0.02f), 0.035f); t = smin(t, smin(cap(q, v3(0, -0.180f, 1.40f), g->cd, 0.078f, 0.064f), cap(q, g->cd, g->md, 0.064f, 0.054f), 0.02f), 0.035f); m[ABRIGO] = t; { const float ra = hypotf(x + 0.004f, y) - 0.082f, zb = z - 1.500f - 0.10f * x; m[BUFANDA] = hypotf(ra, fmaxf(fabsf(zb) - 0.022f, 0)) - 0.034f - 0.006f * sinf(atan2f(y, x) * 5 + z * 60); }   // la bufanda, enrollada
    m[CINTO] = fmaxf(dl - 0.012f, fabsf(z - 1.02f) - 0.026f);
    for (int l = -1; l < 2; l += 2) { const float a = g->paso * l, X = x - a * (z < 0.5f ? 1 : 0); m[BOTAS] = fminf(m[BOTAS], fminf(cap(v3(X, y, z), v3(-a * 0.6f, 0.10f * l, 0.50f), v3(0, 0.105f * l, 0.10f), 0.070f, 0.056f), cap(v3(X, y, z), v3(-0.02f, 0.105f * l, 0.052f), v3(0.150f, 0.120f * l, 0.045f), 0.050f, 0.044f))); }
    const V ai = uni(men(g->mi, g->ci)), ad = uni(men(g->md, g->cd)); m[MANOPLA] = fminf(cap(q, g->mi, mas(g->mi, por(ai, 0.085f)), 0.050f, 0.040f), cap(q, g->md, mas(g->md, por(ad, 0.085f)), 0.050f, 0.040f));
    m[CARA] = fminf(elipse(x - 0.006f, y, z - 1.632f, 0.104f, 0.085f, 0.120f), elipse(x - 0.002f, fabsf(y) - 0.087f, z - 1.622f, 0.018f, 0.011f, 0.032f));
    if (g->bando == 0) { const float zt = z - 1.760f - 0.10f * x; float d = fmaxf(hypotf(x / 1.12f, y) - 0.099f, fabsf(z - 1.700f) - 0.034f); d = smin(d, elipse(x + 0.005f, y, zt + 0.012f, 0.146f, 0.136f, 0.036f), 0.018f); m[GORRA] = d; m[CUERO] = elipse(x - 0.115f, y, z - 1.676f + 0.35f * (x - 0.115f), 0.062f, 0.080f, 0.016f); }
    else { float d = fmaxf(elipse(x, y, z - 1.685f, 0.134f, 0.112f, 0.132f), 1.668f - z); d = smin(d, elipse(x, y, z - 1.676f + 0.22f * fabsf(x), 0.182f, 0.118f, 0.016f), 0.012f); m[CUERO] = d; m[PUNTA] = fminf(cap(q, v3(0, 0, 1.815f), v3(0, 0, 1.915f), 0.017f, 0.005f), elipse(x, y, z - 1.812f, 0.036f, 0.036f, 0.013f)); }
    int n = 0; for (int i = 1; i < NMS; i++) if (m[i] < m[n]) n = i; if (mat) *mat = n; return m[n];
}
// Cada bloque de 16 x 16 píxeles, con la lista de los que asoman en él: con ochocientos, cada rayo mira a unos pocos.
#define BL 16
static int *LI, *LN, LW, LH; enum { PORB = 40 };
static void reparte(void) {
    LW = ANCHO / BL + 1; LH = ALTO / BL + 1; if (!LI) { LI = malloc(sizeof(int) * PORB * LW * LH); LN = malloc(sizeof(int) * LW * LH); } memset(LN, 0, sizeof(int) * LW * LH);
    for (int i = 0; i < NS; i++) {
        const V v = men(S[i].cen, CAM); const float z = pe(v, F_), r = S[i].r; if (z < -r) continue; int a = 0, b = LW - 1, c = 0, e = LH - 1;
        if (z > r + 0.3f) { const float k = ANCHO / (2 * TH), px = ANCHO / 2.0f + pe(v, D_) / z * k, py = ALTO / 2.0f - pe(v, U_) / z * k, R = r * k / (z - r) + 2; a = (int)floorf((px - R) / BL); b = (int)floorf((px + R) / BL); c = (int)floorf((py - R) / BL); e = (int)floorf((py + R) / BL); }
        for (int y = c < 0 ? 0 : c; y <= e && y < LH; y++) for (int x = a < 0 ? 0 : a; x <= b && x < LW; x++) { int *n = LN + y * LW + x; if (*n < PORB) LI[(y * LW + x) * PORB + (*n)++] = i; }
    }
}
static float PX;   // lo que mide un píxel a un metro: con teleobjetivo, una tolerancia fija engorda a los de lejos
static int da_soldado(V o, V d, float tm, float *t, V *n, int *cual, int *mat) {
    const float zz = pe(d, F_), k = ANCHO / (2 * TH); const int bx = (int)((ANCHO / 2.0f + pe(d, D_) / zz * k) / BL), by = (int)((ALTO / 2.0f - pe(d, U_) / zz * k) / BL); if (bx < 0 || by < 0 || bx >= LW || by >= LH) return 0;
    const int *L = LI + (by * LW + bx) * PORB, N = LN[by * LW + bx]; int si = 0;
    for (int i = 0; i < N; i++) {
        const Sold *g = S + L[i]; const V s = men(g->cen, o); const float c = pe(s, d), e = pe(s, s) - c * c, r = g->r; if (e > r * r || c + r < 0) continue; const float h = sqrtf(r * r - e); float u = fmaxf(c - h, 0.02f); const float f = fminf(c + h, tm); if (u > f) continue; const float tol = fmaxf(0.0012f, 0.30f * PX * u);
        for (int j = 0; j < 90 && u < f; j++) { const V p = mas(o, por(d, u)); int m; const float q = soldado(p, g, &m); if (q < tol) { const float x = fmaxf(0.004f, 0.0006f * u); tm = *t = u; *cual = L[i]; *mat = m; *n = uni(v3(soldado(v3(p.x + x, p.y, p.z), g, 0) - q, soldado(v3(p.x, p.y + x, p.z), g, 0) - q, soldado(v3(p.x, p.y, p.z + x), g, 0) - q)); si = 1; break; } u += fmaxf(q * 0.85f, tol); }
    }
    return si;
}

// ---- La luz. ----
typedef struct { V p; float k; } Lampara;
static Lampara LA[80]; static int NLA;
static float sombra_suelo(V p, float h0) {   // de lo que sobresale del suelo; la de la gente va en SO
    float r = 1, t = 0.15f; for (int i = 0; i < 34 && t < 26; i++) { const V s = mas(p, por(SOL, t)); const float h = s.z + h0 - alto(s.x, s.y); if (h < 0) return 0.0f; r = fminf(r, 7 * h / t); if (s.z > 1.2f) break; t += fmaxf(0.12f, h * 0.8f); } return lim(r, 0, 1);
}
static V lamparas(V p, V n) { V s = v3(0, 0, 0); for (int i = 0; i < NLA; i++) { const V e = men(LA[i].p, p); const float r2 = pe(e, e); if (r2 > 200) continue; const float c = lim(0.35f + 0.65f * pe(e, n) / sqrtf(r2), 0, 1); s = mas(s, por(v3(1.0f, 0.56f, 0.20f), LA[i].k * c / (r2 + 0.5f))); } return s; }
static V cielo0(V d) {
    if (HORA == 1) { const float s = fmaxf(0, pe(d, SOL)); V c = mix3(v3(0.74f, 0.47f, 0.27f), v3(0.13f, 0.20f, 0.34f), paso(0.0f, 0.42f, d.z)); c = por(c, 0.80f + 0.40f * fbm(d.x * 2 / (d.z + 0.2f), d.y * 2 / (d.z + 0.2f), 3, 4)); return mas(c, mas(por(v3(1.0f, 0.62f, 0.28f), 0.55f * powf(s, 6)), por(v3(1.0f, 0.85f, 0.6f), 2.5f * powf(s, 260)))); }
    if (HORA == 2) return por(mix3(v3(0.50f, 0.53f, 0.57f), v3(0.27f, 0.31f, 0.37f), paso(0, 0.6f, d.z)), 0.85f + 0.3f * fbm(d.x * 3 / (d.z + 0.25f), d.y * 3 / (d.z + 0.25f), 3, 4));
    V c = mix3(v3(0.040f, 0.062f, 0.120f), v3(0.0065f, 0.0125f, 0.0360f), paso(-0.02f, 0.55f, d.z)); if (d.z > 0) { const float a = atan2f(d.x, d.y) * 150, b = asinf(d.z) * 150; const int i = (int)floorf(a), j = (int)floorf(b); if (azar(i, j, 1) > 0.968f) { const float u = a - i - 0.5f - 0.6f * (azar(i, j, 2) - 0.5f), v = b - j - 0.5f - 0.6f * (azar(i, j, 3) - 0.5f), l = azar(i, j, 4); c = mas(c, por(v3(0.8f, 0.88f, 1.0f), (0.10f + 1.1f * l * l * l) * expf(-(u * u + v * v) * 40))); } } return c;
}
static V bruma(void);
static V cielo_(V d) {   // y, en el horizonte, los árboles pelados de lejos
    V c = cielo0(d); const float dz = d.z + CAM.z / 420; if (dz > 0.03f || dz < -0.001f) return c; const float a = atan2f(d.x, d.y), n = fbm(a * 9, 3, 1, 3); float al = 0.0030f * paso(0.42f, 0.60f, n) * (0.7f + 0.6f * fbm(a * 420, 7, 2, 2)); const int I = (int)floorf(a / 0.0042f);
    for (int i = I - 2; i <= I + 2; i++) { if (azar(i, 2, 31) > 0.25f + 0.9f * paso(0.40f, 0.62f, n)) continue; const float h = 0.0045f + 0.0065f * azar(i, 3, 31), x = (a - (i + azar(i, 4, 31)) * 0.0042f) / (0.42f * h), y = dz / h; if (fabsf(x) < 1.1f && y < 1.05f) { const float copa = paso(1.0f, 0.55f, hypotf(x, (y - 0.62f) / 0.42f)) * (0.30f + 0.70f * paso(0.25f, 0.75f, 0.6f * ruido3(a * 2600, d.z * 2600, i) + 0.4f * ruido3(a * 9000, d.z * 9000, i))), tr = fabsf(x) < 0.05f && y < 0.7f; const float o = fmaxf(copa, tr); c = mix3(c, HORA == 0 ? v3(0.008f, 0.012f, 0.026f) : HORA == 1 ? v3(0.30f, 0.17f, 0.10f) : v3(0.150f, 0.158f, 0.172f), 0.62f * o); } }
    if (dz < al) c = mix3(c, HORA == 0 ? v3(0.008f, 0.012f, 0.026f) : HORA == 1 ? v3(0.34f, 0.20f, 0.12f) : v3(0.20f, 0.21f, 0.225f), 0.6f); return c;
}
static V bruma(void) { return HORA == 1 ? v3(0.62f, 0.42f, 0.27f) : HORA == 2 ? v3(0.40f, 0.43f, 0.47f) : v3(0.026f, 0.041f, 0.080f); }
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    float t = 0, tm = 420; int cae = 0; if (o.z > 1.3f && d.z < 0) t = (1.3f - o.z) / d.z; else if (o.z > 1.3f) t = tm;
    float ta = t; for (int i = 0; i < 420 && t < tm; i++) { const float x = o.x + d.x * t, y = o.y + d.y * t, z = o.z + d.z * t; if (z > 1.35f && d.z >= 0) { t = tm; break; } const float h = z - alto(x, y); if (h < 0.0015f) { cae = 1; break; } ta = t; float pa = h * 0.62f; if (fabsf(fabsf(y) - YT) < 4.2f && z < 1.0f) pa = fminf(pa, 0.13f); t += fmaxf(pa, 0.008f + 0.75f * PX * t); }
    if (cae) { for (int i = 0; i < 7; i++) { const float m = 0.5f * (ta + t); if (o.z + d.z * m > alto(o.x + d.x * m, o.y + d.y * m)) ta = m; else t = m; } } else t = tm;
    float ts; V n, c; int cu, ma; const int hay = NS && da_soldado(o, d, t, &ts, &n, &cu, &ma); V l;
    if (hay) {
        t = ts; const V p = mas(o, por(d, t)); const Sold *g = S + cu; const float va = 0.80f + 0.4f * azar(g->tela, 3, 3); V k = g->bando == 0 ? por(v3(0.175f, 0.122f, 0.062f), va) : por(v3(0.118f, 0.130f, 0.122f), va); float bri = 0.02f;
        if (ma == CINTO) k = g->bando == 0 ? v3(0.15f, 0.12f, 0.07f) : v3(0.040f, 0.026f, 0.016f); else if (ma == BOTAS) k = v3(0.030f, 0.022f, 0.016f); else if (ma == MANOPLA) k = g->bando == 0 ? v3(0.14f, 0.10f, 0.06f) : v3(0.10f, 0.10f, 0.10f); else if (ma == CARA) k = v3(0.40f, 0.235f, 0.160f); else if (ma == GORRA) k = por(v3(0.165f, 0.115f, 0.060f), va); else if (ma == CUERO) { k = v3(0.020f, 0.018f, 0.018f); bri = 0.5f; } else if (ma == PUNTA) { k = v3(0.60f, 0.45f, 0.20f); bri = 0.6f; }
        if (ma == ABRIGO) { const V w = men(p, g->p); const float x = w.x * g->c + w.y * g->s, y = -w.x * g->s + w.y * g->c, z = w.z; k = por(k, 0.78f + 0.44f * fbm(x * 9, y * 9, z * 6 + g->tela, 3)); if (x < 0 && z > 1.03f && z < 1.44f && fabsf(fabsf(y) - 0.045f - 0.20f * (z - 1.03f)) < 0.020f) k = g->bando == 0 ? v3(0.17f, 0.14f, 0.09f) : v3(0.045f, 0.030f, 0.018f); if (x < 0 && fabsf(y) < 0.006f && z < 1.0f) k = por(k, 0.55f); }   // los tirantes y la costura
        if (ma == CARA) { const V w = men(p, g->p); const float x = w.x * g->c + w.y * g->s, y = -w.x * g->s + w.y * g->c; k = mix3(k, por(v3(0.085f, 0.050f, 0.026f), 0.6f + azar(g->tela, 5, 5)), paso(0.030f, 0.012f, x) * paso(1.565f, 1.600f, w.z) * (fabsf(y) > 0.088f ? 0 : 1)); }   // por detrás, el pelo corto
        if (ma == BUFANDA) { static const float B[4][3] = {{0.20f, 0.045f, 0.035f}, {0.16f, 0.16f, 0.15f}, {0.075f, 0.105f, 0.060f}, {0.19f, 0.145f, 0.085f}}; const float *b = B[(int)(azar(g->tela, 9, 2) * 3.99f)]; k = por(v3(b[0], b[1], b[2]), 0.75f + 0.5f * ruido3(p.x * 60, p.y * 60, p.z * 90)); }
        const float so = p.z < 1.2f ? sombra_suelo(p, 0.05f) : 1; l = mas(mas(por(KSOL, fmaxf(0, pe(n, SOL)) * so), mix3(REB, AMB, 0.5f + 0.5f * n.z)), lamparas(p, n)); c = mul(k, l); const V R = men(d, por(n, 2 * pe(d, n)));
        c = mas(c, por(KSOL, bri * powf(fmaxf(0, pe(R, SOL)), 24) * so)); c = mas(c, por(HORA == 1 ? v3(0.95f, 0.62f, 0.34f) : HORA == 2 ? v3(0.22f, 0.24f, 0.27f) : v3(0.050f, 0.075f, 0.140f), 0.15f * powf(1 - fmaxf(0, -pe(d, n)), 3) * so)); if (NLA) c = mas(c, por(lamparas(p, por(d, -1)), 0.05f));
    } else if (cae) {
        const V p = mas(o, por(d, t)); const float e = fmaxf(0.075f, pix * t * 0.9f); n = uni(v3(alto(p.x - e, p.y) - alto(p.x + e, p.y), alto(p.x, p.y - e) - alto(p.x, p.y + e), 2 * e)); const int ix = (int)lim((p.x - GX) / DM, 0, NX - 1), iy = (int)lim((p.y - GY) / DM, 0, NY - 1), ti = TI[(long)iy * NX + ix]; const float pie = pix * t, fz = fabsf(fabsf(p.y) - YT) < 4.5f ? paso(-0.06f, -0.45f, p.z) : 0;   // fz: dentro de la trinchera
        const float f1 = fbm(p.x * 0.8f, p.y * 0.8f, 3, 4), f2 = pie < 0.05f ? fbm(p.x * 13, p.y * 13, 4, 3) : 0.5f, f3 = pie < 0.02f ? ruido3(p.x * 55, p.y * 55, 6) : 0.5f; n = uni(mas(n, v3(0.35f * (f2 - 0.5f), 0.35f * (f1 - 0.5f), 0)));
        c = por(mix3(v3(0.066f, 0.047f, 0.031f), v3(0.125f, 0.096f, 0.066f), f1), 0.55f + 0.5f * f2 + 0.4f * f3); if (ti == SACO) c = por(v3(0.205f, 0.170f, 0.115f), 0.55f + 0.9f * f1); c = mix3(c, por(v3(0.060f, 0.043f, 0.030f), 0.6f + 0.8f * f2), fz);
        const float ce = fmaxf(0, 1 - fabsf(fabsf(p.y) - YT) / 13), gr = fbm(p.x * 0.085f, p.y * 0.085f, 8, 4), le = paso(22, 62, t), cu = mezcla(paso(0.40f, 0.68f, 0.62f * f1 + 0.38f * f2 + 0.10f * (gr - 0.5f) + (ti == SACO ? 0.05f : 0.03f - 0.10f * ce)), lim(0.12f + 0.95f * paso(0.30f, 0.72f, gr) + 0.25f * (f1 - 0.5f) - 0.25f * ce, 0, 1), le), es = lim(1.25f * paso(0.74f, 0.97f, n.z) * cu * (1 - fz) * (ti == SACO && HORA == 2 ? 0.45f : 1), 0, 1); c = mix3(c, por(v3(0.52f, 0.57f, 0.63f), 0.75f + 0.45f * f3), 0.72f * es);   // la escarcha
        const float so = sombra_suelo(mas(p, v3(0, 0, 0.03f)), 0) * (1 - 0.86f * en(SO, p.x, p.y)); l = mas(mas(por(KSOL, fmaxf(0, pe(n, SOL)) * so), mix3(REB, AMB, 0.5f + 0.5f * n.z)), lamparas(p, n)); c = mul(c, por(l, 1 - 0.70f * fz));
        if (ti == HIELO) { V R = men(d, v3(0, 0, 2 * d.z)); R.x += 0.05f * (f2 - 0.5f); const float F = 0.10f + 0.80f * powf(1 - fmaxf(0, -d.z), 4); c = mas(mix3(por(c, 0.6f), cielo_(uni(R)), F), por(KSOL, 0.7f * powf(fmaxf(0, pe(uni(R), SOL)), 90) * so)); }
    } else { *prof = tm; c = cielo_(d); t = tm; }
    *prof = t; const float den = q->niebla * (HORA == 1 ? 0.0060f : HORA == 2 ? 0.0036f : 0.0034f), hb = HORA == 1 ? 7.0f : 14.0f, zf = o.z + d.z * t, k = fabsf(d.z) * t > 0.01f ? hb * (expf(-fmaxf(0, fminf(o.z, zf)) / hb) - expf(-fmaxf(o.z, zf) / hb)) / fabsf(d.z) : t * expf(-o.z / hb), tr = expf(-den * k); V b = bruma(); if (HORA == 1) b = mas(b, por(v3(1.0f, 0.62f, 0.28f), 0.45f * powf(fmaxf(0, pe(d, SOL)), 5))); c = mix3(b, c, tr); return c;
}

// ---- Lo fino: alambradas y arbolitos. ----
static void alambrada(float Y) {
    const V m = HORA == 0 ? v3(0.055f, 0.066f, 0.090f) : v3(0.10f, 0.085f, 0.070f), f = HORA == 0 ? v3(0.17f, 0.21f, 0.30f) : HORA == 1 ? v3(0.62f, 0.50f, 0.38f) : v3(0.30f, 0.31f, 0.33f); V a[3], b[3];
    for (int i = -34; i <= 34; i++) { const float x = i * 3.1f + 0.7f * (azar(i, 1, (int)Y) - 0.5f), y = Y + 0.9f * (azar(i, 2, (int)Y) - 0.5f) + (i & 1 ? 0.7f : -0.7f), z = alto(x, y); if (men(v3(x, y, z), CAM).x * F_.x + (y - CAM.y) * F_.y + (z - CAM.z) * F_.z < 1) { for (int k = 0; k < 3; k++) a[k] = v3(x, y, z + 0.35f + 0.36f * k); continue; }
        const V pt = v3(x + 0.14f * (azar(i, 3, 3) - 0.5f), y, z + 1.25f); linea(v3(x, y, z - 0.1f), pt, 0.075f, 1.0f, m); for (int k = 0; k < 3; k++) { b[k] = v3(x, y, z + 0.35f + 0.36f * k); if (i > -34 && !(fabsf(x - 1.5f) < 4.8f)) { const V c = mas(por(mas(a[k], b[k]), 0.5f), v3(0, 0, -0.10f)); tramo(a[k], c, 0.016f, 0.7f, f, 1, 0); tramo(c, b[k], 0.016f, 0.7f, f, 0, 1); } a[k] = b[k]; } }
}
static void arbolito(int i, V p, float e, float luz) {   // seis pisos de ramas y nueve velas
    const float al = (0.95f + 0.35f * azar(i, 1, 7)) * e; const V ve = HORA == 0 ? v3(0.020f, 0.036f, 0.026f) : v3(0.030f, 0.060f, 0.032f); V v = HORA == 0 ? mas(ve, por(v3(0.16f, 0.11f, 0.04f), luz)) : ve; if (pe(men(p, CAM), F_) < 1) return;
    linea(p, mas(p, v3(0, 0, al)), 0.035f * e, 1.0f, por(v, 0.7f)); for (int k = 0; k < 7; k++) { const float h = al * (0.16f + 0.12f * k), r = 0.40f * e * (1 - k / 7.6f); for (int j = 0; j < 9; j++) { const float a = j * 0.698f + k * 0.35f + i; const V c = mas(p, v3(0, 0, h)), f = mas(p, v3(r * cosf(a), r * sinf(a), h - 0.22f * r)); tramo2(c, f, 0.085f * e, 0.035f * e, 0.8f, por(v, 0.75f + 0.5f * azar(j, k, i)), 0, 1); } }
    if (luz > 0.01f) { for (int j = 0; j < 10; j++) { const float h = al * (0.18f + 0.80f * j / 10.0f), r = 0.38f * e * (1.05f - j / 10.0f), a = j * 2.4f + i, pa = 0.80f + 0.35f * ruido3(TT * 7 + j * 9, i * 3.0f, 2); halo(mas(p, v3(r * cosf(a), r * sinf(a), h + 0.03f)), por(v3(3.4f, 1.9f, 0.70f), luz * pa), 0.022f * e, 1.7f); } halo(mas(p, v3(0, 0, al * 0.5f)), por(v3(0.34f, 0.165f, 0.050f), luz), 0.75f * e, 11); }
}
static void sombra_de(V p, float alt) {   // la sombra de uno en el suelo: larga y cada vez más borrosa
    const float L = alt * hypotf(SOL.x, SOL.y) / fmaxf(SOL.z, 0.05f), lx = -SOL.x / hypotf(SOL.x, SOL.y), ly = -SOL.y / hypotf(SOL.x, SOL.y); const int N = (int)(L / 0.09f);
    for (int k = 0; k < N && k < 160; k++) { const float s = k * 0.09f, h = s / L, an = (h < 0.24f ? 0.19f : h < 0.82f ? 0.25f : 0.12f) + 0.02f * s, x = p.x + lx * s, y = p.y + ly * s; const int R = (int)(an / DM) + 2, ci = (int)((x - GX) / DM), cj = (int)((y - GY) / DM);
        for (int j = cj - R; j <= cj + R; j++) for (int i = ci - R; i <= ci + R; i++) if (i >= 0 && j >= 0 && i < NX && j < NY) { const float e = hypotf(GX + i * DM - x, GY + j * DM - y), a = paso(an + 0.05f + 0.012f * s, an - 0.08f, e) * (1 - 0.35f * h); float *f = SO + (long)j * NX + i; if (a > *f) *f = a; } }
}
static int ya_se_ve(const Cuadro *q, V p) {   // ¿cae dentro del cuadro de la cámara k (con algo de margen)?
    const V C = v3(q->kx, q->ky, q->kz), f = uni(men(v3(q->mx, q->my, q->mz), C)), d = uni(cruz(f, v3(0, 0, 1))), u = cruz(d, f); const float th = tanf(q->mf * 0.00872665f);
    for (int h = 0; h < 2; h++) { const V v = men(mas(p, v3(0, 0, 1.8f * h)), C); const float z = pe(v, f); if (z > 0.3f && fabsf(pe(v, d)) < 1.15f * z * th && fabsf(pe(v, u)) < 1.10f * z * th * ALTO / ANCHO) return 1; }
    return 0;
}
static void prepara(Cuadro *q) {
    PX = 2 * TH / ANCHO; TT = q->t; HORA = (int)(q->hora + 0.5f); NS = NLA = 0; memset(SO, 0, sizeof(float) * NX * NY);
    if (HORA == 1) { SOL = uni(v3(0.70f, 0.62f, 0.235f)); KSOL = v3(3.0f, 1.78f, 0.86f); AMB = v3(0.150f, 0.190f, 0.290f); REB = v3(0.11f, 0.085f, 0.065f); }
    else if (HORA == 2) { SOL = uni(v3(-0.45f, 0.55f, 0.70f)); KSOL = v3(0.66f, 0.68f, 0.72f); AMB = v3(0.36f, 0.40f, 0.46f); REB = v3(0.12f, 0.115f, 0.11f); }
    else { SOL = uni(v3(-0.62f, 0.55f, 0.46f)); KSOL = v3(0.150f, 0.205f, 0.335f); AMB = v3(0.026f, 0.038f, 0.074f); REB = v3(0.010f, 0.013f, 0.020f); }
    punto("ingles", v3(0, -YT, 0.6f)); punto("aleman", v3(0, YT, 0.6f)); punto("medio", v3(0, 0, 0));
    for (int i = -18; i <= 18; i++) {   // los arbolitos, en el parapeto alemán
        const float x = i * 3.5f + 1.4f * (azar(i, 4, 4) - 0.5f), y = YT + (((int)floorf(x / PZ)) & 1 ? AZ : -AZ) - 1.55f, e = lim(q->luces * 20 - fabsf((float)i) - 1.2f * azar(i, 6, 6), 0, 1); const V p = v3(x, y, alto(x, y) - 0.05f); if (q->capitanes > 0.5f && fabsf(x - 2.7f) < 1.5f) continue; if (q->luces > 0 || HORA > 0) arbolito(i, p, 1.15f, HORA == 0 ? e : 0);
        if (HORA == 0 && e > 0.01f) LA[NLA++] = (Lampara){mas(p, v3(0, -0.15f, 0.75f)), 2.1f * e * (0.88f + 0.24f * ruido3(TT * 5, i * 7.0f, 1))};
    }
    if (q->faroles > 0) for (int i = -12; i <= 12; i++) { const float x = i * 5.0f + 2.4f * (azar(i, 8, 4) - 0.5f), y = -YT + (((int)floorf(x / PZ)) & 1 ? AZ : -AZ) + 1.25f, e = lim(q->faroles * 14 - fabsf((float)i) - azar(i, 9, 6), 0, 1); const V p = v3(x, y, alto(x, y) + 0.20f); if (e <= 0.01f || pe(men(p, CAM), F_) < 1) continue;
        linea(mas(p, v3(0, 0, -0.17f)), mas(p, v3(0, 0, 0.13f)), 0.13f, 1.4f, v3(0.05f, 0.04f, 0.03f)); halo(p, por(v3(3.2f, 1.7f, 0.60f), e), 0.060f, 2.2f); halo(p, por(v3(0.30f, 0.15f, 0.045f), e), 0.75f, 11); LA[NLA++] = (Lampara){mas(p, v3(0, 0, 0.35f)), 2.0f * e}; }
    if (q->guardia > 0) for (int l = -1; l < (q->guardia > 1.5f ? 0 : 2); l += 2) for (int i = -22; i <= 22; i++) {   // asomados, sobre el escalón de tiro
        if (azar(i, l, 12) > 0.80f && !(q->guardia > 1.5f)) continue; const float x = i * 2.3f + 1.1f * (azar(i, l, 13) - 0.5f), k = x / PZ - floorf(x / PZ); if (k < 0.12f || k > 0.88f) continue; const float y = l * YT + (((int)floorf(x / PZ)) & 1 ? AZ : -AZ) - l * 0.36f; soldado_en(v3(x, y, -0.86f - 0.10f * azar(i, l, 15)), (l < 0 ? 1.5708f : -1.5708f) + 0.5f * (azar(i, l, 14) - 0.5f), l > 0, 0, 0, 0, i + 60 + 100 * (l > 0)); }
    if (q->guardia > 1.5f) { NS = 0; static const float X[4][3] = {{3.05f, -0.80f, 0.10f}, {3.95f, -0.93f, -0.18f}, {5.35f, -0.84f, 0.05f}, {6.35f, -0.90f, 0.22f}}; for (int i = 0; i < 4; i++) soldado_en(v3(X[i][0], -YT + (((int)floorf(X[i][0] / PZ)) & 1 ? AZ : -AZ) + 0.30f, X[i][1]), 1.5708f + X[i][2], 0, 0, 0, 0, i + 31); }   // cuatro, de espaldas, en primer plano
    const int N = q->salen > 3.6f ? 420 : (int)ceilf(q->salen); for (int i = 0; i < N; i++) {   // uno de cada lado: van al medio y se dan la mano; los primeros, en el centro
        if (i < 6 && i >= q->salen) continue; const float r = powf(i / 420.0f, 0.80f), x = (i == 0 ? 0.0f : (i & 1 ? 1 : -1) * (2.4f + 104 * r)) + (i > 4 ? 5.0f * (azar(i, 21, 1) - 0.5f) : 0), y = i == 0 ? 0 : (i < 5 ? 5.0f : 40.0f) * (azar(i, 22, 1) - 0.5f), g = i == 0 ? 0.25f : 6.2832f * azar(i, 23, 1), an = i == 0 ? 0.0f : 0.55f * sinf(g);
        const float ta = i < 40 ? 1.5f + 0.5f * sqrtf(fmaxf(0, i - 3.5f) / 36.5f) : 2.0f + (i - 40) / 380.0f; const int ve = i > 5 && ya_se_ve(q, v3(x, y, alto(x, y)));   // los que se verían aparecer llegan andando; a los demás los descubre la cámara
        if (ve && q->t < ta) continue; const float u = i < 6 ? lim(q->salen - i, 0, 1) : ve ? lim((q->t - ta) / 0.9f, 0, 1) : 1;
        for (int l = -1; l < 2; l += 2) { const float du = lim(u * 1.12f - 0.12f * azar(i, 24, l + 2), 0, 1); const V fin = v3(x + 0.485f * l * cosf(an), y + 0.485f * l * sinf(an), 0), ini = i < 6 ? v3(fin.x + 1.5f * (azar(i, 25, l + 3) - 0.5f), fin.y + l * 5.5f, 0) : v3(fin.x + 1.6f * (azar(i, 25, l + 3) - 0.5f), fin.y + l * 3.2f, 0);   /* ya cerca: andan, no vuelan */ V p = mix3(ini, fin, du); p.z = alto(p.x, p.y); const int lle = du > 0.985f; const V v = men(fin, ini); const float a = lle ? an + (l < 0 ? 0 : 3.1416f) : atan2f(v.y, v.x); soldado_en(p, a, l > 0, lle ? (azar(i, 26, 1) < 0.62f || i == 0 ? 1 : 0) : 2, lle ? 0 : TT * 9 + i * 2.1f + l, 0, i * 2 + (l > 0) + 200); if (HORA == 1) sombra_de(p, 1.8f); }
    }
    for (int l = -1; l < 2 && q->capitanes > 0.5f; l += 2) {   // cada uno en su parapeto; al bajar, se hunde en la trinchera
        const float x = l < 0 ? -1.75f : 2.7f, yp = l * YT + (((int)floorf(x / PZ)) & 1 ? AZ : -AZ) - l * 1.45f, b = q->baja; V p = v3(x, yp + l * 1.45f * paso(0.0f, 0.45f, b), 0); p.z = mezcla(alto(x, yp), -1.95f, paso(0.30f, 0.85f, b)); const float a = l < 0 ? 1.5708f - 0.03f : -1.5708f - 0.03f, vu = paso(0.0f, 0.16f, b) * (l < 0 ? 0.9f : 0.9f);
        soldado_en(p, a + vu, l > 0, 3, q->saluda, 0.55f * q->inclina, l > 0 ? 7 : 4); punto(l < 0 ? "capI" : "capA", mas(p, v3(0, 0, 1.0f))); if (HORA) sombra_de(p, 1.8f);
    }
    if (q->tiro >= 0 && q->tiro < 0.9f) { const V p = v3(2.7f, YT, 0.9f); const float e = expf(-q->tiro * 26); halo(mas(p, v3(0, 0, 0.5f)), por(v3(7.0f, 4.2f, 1.7f), e), 0.26f, 11); halo(mas(p, v3(0, 0, 0.6f)), por(v3(0.42f, 0.23f, 0.09f), e), 1.5f, 40); halo(mas(p, v3(0.3f * q->tiro, 0, 1.0f + 1.6f * q->tiro)), por(v3(0.16f, 0.165f, 0.175f), expf(-q->tiro * 3.2f) * paso(0, 0.05f, q->tiro)), 0.35f + 0.9f * q->tiro, 9); } punto("tiro", v3(2.7f, YT, 1.4f));
    if (q->canones > 0.5f) for (int i = 0; i < 9; i++) {   // los cañones, detrás del horizonte
        const float t0 = 0.04f + 0.21f * i + 0.10f * azar(i, 40, 1), dt = q->t - t0; if (dt < 0 || dt > 0.45f) continue; const float e = expf(-dt * 13) * (0.55f + 0.45f * azar(i, 41, 1)); const V p = v3(-62 + 124 * azar(i, 42, 7), 330, 2.0f);
        halo(p, por(v3(6.0f, 3.2f, 1.2f), e), 2.4f, 9); halo(mas(p, v3(0, 0, 2)), por(v3(0.95f, 0.46f, 0.16f), e), 26, 150); }
    alambrada(-31); alambrada(31); reparte();
}
