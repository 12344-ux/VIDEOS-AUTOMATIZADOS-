// La fosa de Joseph Burrus (corto 47; Fresno, California, 31 de octubre de 1990), con las medidas que dio la prensa: 2,1 m de hondo; una caja de plástico
// transparente de unos 2 x 0,6 x 0,6 m; un metro escaso de tierra y otro de cemento fresco. Tres sitios (campo «lugar»): 0, la fosa de noche, entera o en corte;
// 1, un patio de día, donde salta sobre la caja; 2, la caja sola, con ochenta hombres encima (el peso que le echaron). De él, ni la cara ni el cuerpo sin vida:
// cuando la caja cede, dentro no se dibuja a nadie. x a lo largo de la fosa, y hacia dentro, z arriba, en metros; z = 0, la hierba.
#define CAMPOS(X) \
    X(ox, 0) X(oy, -6) X(oz, 2) X(cx, 0) X(cy, 0) X(cz, -1) X(fov, 34) X(giro, 0) X(expo, 1) \
    X(lugar, 0) \
    X(corte, 0)     /* 1: sin el terreno de delante, a ras de la caja */ \
    X(caja, 0)      /* a qué altura está la base de la caja, sobre el fondo de la fosa (2,1: en la hierba) */ \
    X(hombre, 1)    /* 1: él, tumbado dentro, con los pulgares arriba */ \
    X(cuerdas, 0)   /* 1: colgada de las cuerdas */ \
    X(tierra, 0)    /* metros de tierra, desde el fondo */ \
    X(cemento, 0)   /* metros de cemento, encima */ \
    X(cae, 0)       /* 0-1: tierra cayendo */ \
    X(vierte, 0)    /* 0-1: cemento cayendo */ \
    X(canal, 0)     /* 0-1: la canaleta del camión, ya puesta encima */ \
    X(tapa, 0)      /* 0-1: cuánta tierra hay ya sobre la tapa (visto desde dentro) */ \
    X(hunde, 0)     /* metros que baja el cemento de golpe */ \
    X(polvo, -1)    /* segundos desde el golpe */ \
    X(gente, 0)     /* cuántos hay al borde */ \
    X(pose, 0)      /* 0, echan tierra; 1, miran; 2, se echan atrás */ \
    X(luz, 1)       /* los focos */ \
    X(vela, 1)      /* 0-1: la luz de dentro de la caja (en corte) */ \
    X(sube, 0)      /* lugar 1: 0, de pie junto a la caja; 1, encima */ \
    X(salto, 0)     /* metros que se levanta */ \
    X(dobla, 0)     /* 0-1: las rodillas */ \
    X(cede, 0)      /* 0-1: la tapa, combada */ \
    X(filas, 0)     /* lugar 2: cuántas filas de diez han caído ya (0-8) */ \
    X(uno, 1)       /* lugar 2: 1, el primero, solo */
#include "base.h"

static const float LX = 1.25f, LY = 0.55f, HO = 2.1f, CX = 1.02f, CY = 0.31f, CZ = 0.60f;
static float TT, ZC, ZT, ZS, HU, YC, VI; static int CORTE, LUGAR;   // la base de la caja; el alto de la tierra; el del cemento; lo hundido; el plano del corte
enum { SUELO, HIERBA, SUELTA, CEMENTO, GENTE, PLASTICO, VALLA, TABLA, NADA };
static inline float cajad(V p, V c, V h) { const float x = fabsf(p.x - c.x) - h.x, y = fabsf(p.y - c.y) - h.y, z = fabsf(p.z - c.z) - h.z; return sqrtf(fmaxf(x, 0) * fmaxf(x, 0) + fmaxf(y, 0) * fmaxf(y, 0) + fmaxf(z, 0) * fmaxf(z, 0)) + fminf(fmaxf(x, fmaxf(y, z)), 0); }

// ---- El terreno y lo que se echa encima. ----
static inline float sup_tierra(float x, float y) { return ZT + 0.10f * (fbm(x * 2.6f, y * 2.6f, 1.5f, 4) - 0.5f) + 0.035f * (ruido3(x * 13, y * 13, 2) - 0.5f) + (ZS > -9 ? 0 : 0.10f * (1 - x * x / (LX * LX))); }
static inline float sup_cem(float x, float y) { const float b = 1 - paso(0.55f, 1.02f, fmaxf(fabsf(x) / LX, fabsf(y) / LY)) * 0.45f; return ZS - HU * b * (1 + 0.16f * (fbm(x * 2.2f + 3, y * 2.2f, 4, 3) - 0.5f)) + (0.012f + 0.05f * lim(HU * 3, 0, 1)) * (fbm(x * 3.2f, y * 3.2f, 7.5f, 4) - 0.5f) + (VI > 0 ? 0.17f * VI * expf(-9 * ((x - 0.35f) * (x - 0.35f) + (y - 0.10f) * (y - 0.10f))) : 0); }
static float solido(V p, int *m) {
    float d, e; *m = SUELO; if (LUGAR != 0) { *m = LUGAR == 1 ? HIERBA : TABLA; return p.z; }
    const float g = p.z - 0.05f * (fbm(p.x * 1.1f, p.y * 1.1f, 3, 3) - 0.5f) - (p.z < 0.3f ? 0.030f * ruido3(p.x * 85, p.y * 85, 1) * (0.4f + ruido3(p.x * 7, p.y * 7, 4)) : 0);
    const float ru = p.z > -HO - 0.2f && fabsf(p.x) < 1.6f && fabsf(p.y) < 0.9f ? 0.07f * (fbm(p.x * 3.1f, p.y * 3.1f, p.z * 3.1f, 4) - 0.5f) + 0.02f * (ruido3(p.x * 19, p.y * 19, p.z * 19) - 0.5f) : 0;
    const float fo = fmaxf(fmaxf(fabsf(p.x) - LX, fabsf(p.y) - LY), -HO - p.z) + ru; d = fmaxf(g, -fo); if (g > -0.05f && -fo < g) *m = HIERBA;
    if (fo < 0.4f && p.z < 0.5f && (ZT > -HO + 0.005f || ZS > -9)) {   // el relleno, menos el hueco de la caja
        const float hc = cajad(p, v3(0, 0, ZC + 0.5f * CZ), v3(CX, CY, 0.5f * CZ)); const int rota = HU > 0.02f;
        e = fmaxf(fmaxf(fo - 0.03f, p.z - (ZS > -9 ? fminf(sup_tierra(p.x, p.y), sup_cem(p.x, p.y) - 0.1f) : sup_tierra(p.x, p.y))) * 0.8f, rota ? -9 : -hc); if (e < d) { d = e; *m = SUELTA; }
        if (ZS > -9) { e = fmaxf(fmaxf(fo - 0.03f, p.z - sup_cem(p.x, p.y)) * 0.8f, fmaxf(sup_tierra(p.x, p.y) - HU * 0.95f - p.z, rota ? -9 : -hc)); if (e < d) { d = e; *m = CEMENTO; } }
    }
    if (CORTE) d = fmaxf(d, YC - p.y); return d;
}
static V piedras(V p, float e, V base, float cu) {   // tierra con piedras y raíces
    const float x = p.x / e, y = p.y / e, z = p.z / e; float g = fbm(x * 1.3f, y * 1.3f, z * 1.3f, 5); V c = por(base, 0.50f + 1.0f * g); const int i = (int)floorf(x), j = (int)floorf(y), k = (int)floorf(z);
    for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) for (int q = 0; q < 2; q++) { const int I = i + a, J = j + b, K = k + q; if (azar(I, J, K) > cu) continue; const float ex = x - I - 0.4f * (azar(I, J, K + 91) - 0.5f), ey = y - J - 0.4f * (azar(I, J, K + 57) - 0.5f), ez = z - K - 0.4f * (azar(I, J, K + 23) - 0.5f), r = 0.14f + 0.22f * azar(I, J, K + 11), l = sqrtf(ex * ex + ey * ey * 1.6f + ez * ez * 1.8f) + 0.10f * (ruido3(x * 5, y * 5, z * 5) - 0.5f);
        if (l < r) c = mix3(c, por(v3(0.235f, 0.205f, 0.170f), 0.55f + 0.7f * azar(I, J, K + 3) + 0.35f * (r - l) / r), paso(r, r - 0.05f, l)); }
    return c;
}

// ---- La gente. ----
#define MAXG 90
static Cuerpo G[MAXG]; static int NGE; static V PALA[8][3]; static float VUELCA[8]; static int NPA;
static V codo(V h, V a, float l1, float l2, V hacia) { V e = men(a, h); float L = lar(e) + 1e-6f, k = fminf(L, (l1 + l2) * 0.998f); e = por(e, 1 / L); float x = (k * k + l1 * l1 - l2 * l2) / (2 * k), y = sqrtf(fmaxf(l1 * l1 - x * x, 0)); V p = men(hacia, por(e, pe(hacia, e))); return mas(h, mas(por(e, x), por(uni(p), y))); }
static Cuerpo *nuevo(int tela, int ropa) { if (NGE >= MAXG) return G + MAXG - 1; Cuerpo *c = G + NGE++; memset(c, 0, sizeof *c); c->ropa = ropa; c->tela = tela; return c; }
static void articula(Cuerpo *c, V F, V L, V arriba) {   // codos y rodillas, de las manos y los pies ya puestos
    const V hi = mas(c->pec, por(L, 0.175f)), hd = mas(c->pec, por(L, -0.175f)), at = mas(por(F, -0.5f), por(arriba, -1)); c->ci = codo(hi, c->mi, 0.29f, 0.27f, mas(at, por(L, 0.6f))); c->cd = codo(hd, c->md, 0.29f, 0.27f, mas(at, por(L, -0.6f)));
    c->ri = codo(mas(c->pel, por(L, 0.09f)), c->ti, 0.44f, 0.44f, F); c->rd = codo(mas(c->pel, por(L, -0.09f)), c->td, 0.44f, 0.44f, F); c->lado = L; ajusta(c);
}
// De pie en p mirando a ang. do_: rodillas dobladas (0-1); br: 0 caídos, 1 en alto y abiertos, 2 pala, 3 los pulgares arriba.
static float BAJA_CAB;   // cuánto agachan la cabeza (0-1)
static void de_pie(V p, float ang, int tela, int ropa, float dob, int br, float f) {
    Cuerpo *c = nuevo(tela, ropa); const V F = v3(cosf(ang), sinf(ang), 0), L = v3(-sinf(ang), cosf(ang), 0), Z = v3(0, 0, 1); const float b = -0.34f * dob, in = 0.30f * dob;
    #define Q(a, l, h) mas(p, mas(por(F, a), mas(por(L, l), v3(0, 0, h))))
    c->pel = Q(-0.16f * dob, 0, 0.95f + b); c->pec = Q(-0.16f * dob + in * 0.9f + 0.02f, 0, 1.42f + b * 1.18f); c->cab = Q(-0.16f * dob + in * 1.25f + 0.05f, 0, 1.655f + b * 1.24f); c->arr = uni(v3(F.x * (0.4f * dob + 0.9f * BAJA_CAB), F.y * (0.4f * dob + 0.9f * BAJA_CAB), 1)); c->cab = mas(c->cab, mas(por(F, 0.07f * BAJA_CAB), v3(0, 0, -0.035f * BAJA_CAB)));
    c->ti = Q(0.0f, 0.12f, 0.09f); c->td = Q(-0.03f, -0.12f, 0.09f); c->pi = Q(0.17f, 0.15f, 0.05f); c->pd = Q(0.14f, -0.15f, 0.05f);
    if (br == 1) { c->mi = Q(0.10f, 0.58f, 1.46f + b); c->md = Q(0.10f, -0.58f, 1.46f + b); }
    else if (br == 2) {   // echa una palada: la hoja baja, sube y se vuelca hacia la fosa
        const float s = f - floorf(f), v = paso(0.0f, 0.35f, s) - paso(0.55f, 1.0f, s), a = 0.22f + 0.30f * v, h = 0.92f + 0.22f * v; c->mi = Q(0.26f + 0.12f * v, 0.10f, h + 0.10f); c->md = Q(a + 0.34f, -0.02f, h - 0.16f + 0.10f * v); V u = uni(men(c->md, c->mi)); if (NPA < 8) { PALA[NPA][0] = mas(c->mi, por(u, -0.18f)); PALA[NPA][1] = mas(c->md, por(u, 0.62f)); VUELCA[NPA] = 1.35f * paso(0.38f, 0.55f, s) * (1 - paso(0.72f, 0.95f, s)); PALA[NPA++][2] = mas(c->md, por(u, 0.94f)); }
        c->pec = mas(c->pec, por(F, 0.14f)); c->cab = mas(c->cab, por(F, 0.22f)); c->cab.z -= 0.05f; c->pec.z -= 0.03f; }
    else if (br == 3) { c->mi = Q(0.34f, 0.16f, 1.25f + b); c->md = Q(0.34f, -0.16f, 1.25f + b); }
    else { c->mi = Q(0.06f, 0.26f, 0.90f + b); c->md = Q(0.06f, -0.26f, 0.90f + b); }
    articula(c, F, L, Z);
}
static void tumbado(float z) {   // él, boca arriba, con la cabeza a la izquierda, las manos juntas y los pulgares en alto
    Cuerpo *c = nuevo(0, 2); const V L = v3(0, -1, 0); const float b = z + 0.13f; c->pel = v3(0.02f, 0, b); c->pec = v3(-0.45f, 0, b + 0.02f); c->cab = v3(-0.70f, 0, b + 0.05f); c->arr = v3(-1, 0, 0.12f); c->ti = v3(0.86f, -0.09f, z + 0.10f); c->td = v3(0.86f, 0.09f, z + 0.10f); c->pi = v3(0.91f, -0.13f, z + 0.25f); c->pd = v3(0.91f, 0.13f, z + 0.25f);
    c->mi = v3(-0.22f, -0.07f, b + 0.24f); c->md = v3(-0.22f, 0.07f, b + 0.24f); c->ci = v3(-0.26f, -0.245f, b + 0.03f); c->cd = v3(-0.26f, 0.245f, b + 0.03f); c->ri = v3(0.45f, -0.10f, b + 0.05f); c->rd = v3(0.45f, 0.10f, b + 0.05f); c->lado = L; ajusta(c);
}
typedef struct { float t; V n; int cual, mat; } ToqueG;
static int da_gente(V o, V d, float tm, ToqueG *h) {
    int l[MAXG], n = 0; float a = 1e9f, b = 0; for (int i = 0; i < NGE; i++) { V s = men(G[i].cen, o); float k = pe(s, d), e = pe(s, s) - k * k, r = G[i].r; if (e > r * r || k + r < 0) continue; float m = sqrtf(r * r - e); if (k - m > tm) continue; l[n++] = i; a = fminf(a, k - m); b = fmaxf(b, k + m); }
    if (!n) return 0; float t = fmaxf(a, 0.02f); b = fminf(b, tm);
    for (int s = 0; s < 170 && t < b; s++) { V p = mas(o, por(d, t)); float e = 1e9f; int c = 0, m = 0; for (int i = 0; i < n; i++) { const Cuerpo *g = G + l[i]; float w = lar(men(p, g->cen)) - g->r; if (w > e) continue; if (w > 0.4f) { if (w < e) e = w; continue; } int k; float f = persona(p, g, &k); if (f < e) { e = f; c = l[i]; m = k; } }
        if (e < 0.0025f) { const float x = 0.005f; const Cuerpo *g = G + c; h->t = t; h->cual = c; h->mat = m; h->n = uni(v3(persona(v3(p.x + x, p.y, p.z), g, 0) - e, persona(v3(p.x, p.y + x, p.z), g, 0) - e, persona(v3(p.x, p.y, p.z + x), g, 0) - e)); return 1; } t += fmaxf(e * 0.92f, 0.003f); }
    return 0;
}

// ---- Lo que cae: terrones, y el chorro de cemento. ----
typedef struct { V p; float r; } Terron;
static Terron TE[140]; static int NTE;
static int da_terron(V o, V d, float tm, float *t, V *n, int *cual) { int s = 0; *t = tm; for (int i = 0; i < NTE; i++) { V e = men(TE[i].p, o); const float k = pe(e, d), l = pe(e, e) - k * k, r = TE[i].r; if (l > r * r || k < 0) continue; const float q = k - sqrtf(r * r - l); if (q > 0.01f && q < *t) { *t = q; *n = por(men(mas(o, por(d, q)), TE[i].p), 1 / r); *cual = i; s = 1; } } if (s) { V p = por(*n, 3); n->x += 0.9f * (ruido3(p.x + *cual, p.y, p.z) - 0.5f); n->y += 0.9f * (ruido3(p.x, p.y + *cual, p.z + 5) - 0.5f); n->z += 0.9f * (ruido3(p.x + 9, p.y, p.z + *cual) - 0.5f); *n = uni(*n); } return s; }

// ---- La luz: dos focos de obra, o el sol. ----
static V F1, F2, K1, K2, AMB, REB, K3; static int SOLAR;
static float sombra(V p, V l, float tm) {
    float r = 1, t = 0.03f; int m; for (int i = 0; i < 46 && t < tm; i++) { V s = mas(p, por(l, t)); if (LUGAR == 0 && s.z > 0.35f) break; const float h = LUGAR == 0 ? solido(s, &m) : 9; if (h < 0.002f) return 0; r = fminf(r, 9 * h / t); t += lim(h, 0.02f, 0.35f); }
    ToqueG g; if (NGE && LUGAR != 2 && da_gente(mas(p, por(l, 0.05f)), l, tm, &g)) r = fminf(r, 0.78f * paso(0.45f, 1.9f, g.t));   // de lejos, más suave: negra y con ese borde, la del mago parecía un agujero en la pared
    return lim(r, 0, 1);
}
static V luz(V p, V n, int con_sombra) {
    V s = por(mix3(REB, AMB, 0.5f + 0.5f * n.z), 1); if (SOLAR) { const float c = pe(n, F1); if (c > 0) s = mas(s, por(K1, c * (con_sombra ? sombra(p, F1, 8) : 1))); return s; }
    for (int i = 0; i < 2; i++) { V e = men(i ? F2 : F1, p); const float r = lar(e); e = por(e, 1 / r); const float c = pe(n, e); if (c > 0) s = mas(s, por(i ? K2 : K1, c * 60 / (r * r + 12) * (con_sombra ? sombra(p, e, r) : 1))); } return s;
}
static V cielo_(V d) {   // de noche: azul casi negro, con el resplandor de los focos y bombillas de colores a lo lejos; de día, claro
    if (LUGAR == 1) return mix3(v3(0.62f, 0.72f, 0.82f), v3(0.16f, 0.32f, 0.62f), paso(0, 0.6f, d.z)); if (LUGAR == 2) return por(v3(0.012f, 0.012f, 0.014f), 1 + 0.4f * d.z);
    V c = mix3(v3(0.030f, 0.032f, 0.044f), v3(0.0060f, 0.0085f, 0.0190f), paso(-0.02f, 0.45f, d.z)); const float a = atan2f(d.x, d.y); if (d.z < 0.26f && d.z > 0.0f) { for (int f = 0; f < 3; f++) { const float y0 = 0.050f + 0.040f * f + 0.012f * sinf(a * 5 + 2 * f), u = a * (26 - 5 * f), x = u - floorf(u) - 0.5f, com = 0.016f * (1 - 4 * x * x), y = (d.z - y0 + com) * 60, e = 16 * x * x + y * y; static const V B[4] = {{1.0f, 0.55f, 0.18f}, {1.0f, 0.20f, 0.10f}, {0.35f, 0.75f, 0.30f}, {1.0f, 0.75f, 0.30f}}; c = mas(c, por(B[(int)(azar((int)floorf(u), f, 3) * 3.99f)], 0.55f * expf(-e * 2.2f) + 0.05f * expf(-e * 0.25f))); } if (d.z < 0.035f + 0.02f * fbm(a * 14, 1, 2, 3)) c = por(c, 0.25f); }
    return c;
}

// ---- El color de cada cosa. ----
static V tono(V p, V n, int m, float pie, float *bri) {
    *bri = 0.03f; switch (m) {
        case HIERBA: if (LUGAR == 1) { const float g = fbm(p.x * 9, p.y * 9, 1, 4), h = pie < 0.02f ? ruido3(p.x * 70, p.y * 40, 3) : 0.5f; return por(mix3(v3(0.085f, 0.150f, 0.035f), v3(0.170f, 0.210f, 0.060f), g), 0.55f + 0.85f * h); } { const float g = fbm(p.x * 7, p.y * 7, 1, 4), h = pie < 0.02f ? ruido3(p.x * 60, p.y * 60, 3) : 0.5f, bo = paso(0.30f, 0.02f, fmaxf(fabsf(p.x) - LX, fabsf(p.y) - LY) + 0.25f * (g - 0.5f)); return mix3(por(mix3(v3(0.055f, 0.092f, 0.026f), v3(0.105f, 0.125f, 0.045f), g), 0.45f + 1.0f * h), por(v3(0.105f, 0.066f, 0.038f), 0.5f + g), bo); }
        case SUELTA: return piedras(p, 0.055f, v3(0.125f, 0.074f, 0.040f), 0.30f);
        case CEMENTO: { *bri = 0.10f; const float g = fbm(p.x * 5, p.y * 5, p.z * 9, 5), k = ruido3(p.x * 90, p.y * 90, p.z * 90); V c = por(v3(0.300f, 0.295f, 0.280f), 0.62f + 0.55f * g + 0.16f * k); for (int e = 0; e < 2; e++) { const float K = e ? 13 : 27, X = p.x * K + 1.7f * ruido3(p.y * 3, p.z * 3, e), Y = (p.y + p.z) * K + 1.7f * ruido3(p.x * 3, 5, e); const int i = (int)floorf(X), j = (int)floorf(Y); if (azar(i, j, 7 + e) > 0.80f) { const float r = 0.10f + 0.20f * azar(i, j, 9), u = X - i - 0.35f - 0.3f * azar(i, j, 11), v = Y - j - 0.35f - 0.3f * azar(i, j, 12); c = mix3(c, por(v3(0.200f, 0.185f, 0.165f), 0.7f + 0.8f * azar(i, j, 13)), 0.75f * paso(r + 0.05f, r - 0.05f, sqrtf(u * u + 1.5f * v * v + 0.5f * u * v))); } } return c; }
        case TABLA: { *bri = 0.05f; const float r = sqrtf(p.x * p.x + p.y * p.y); return por(v3(0.075f, 0.074f, 0.078f), (0.75f + 0.5f * fbm(p.x * 1.5f, p.y * 1.5f, 2, 4)) * (1 - 0.6f * paso(3, 9, r))); }
        default: { const float h = -p.z; V c = piedras(p, 0.085f, mix3(v3(0.070f, 0.043f, 0.025f), mix3(v3(0.175f, 0.108f, 0.056f), v3(0.215f, 0.145f, 0.082f), paso(0.7f, 1.9f, h + 0.25f * fbm(p.x * 1.5f, 2, p.z, 3))), paso(0.10f, 0.42f, h + 0.20f * (fbm(p.x * 2.5f, 1, 1, 3) - 0.5f))), 0.34f); return c; }
    }
}
static V ropa(const Cuerpo *g, int m) {
    if (g->tela == 0) return m == PIEL || m == GUANTE ? v3(0.42f, 0.245f, 0.165f) : m == CASCO ? v3(0.035f, 0.022f, 0.014f) : m == BOTA ? v3(0.70f, 0.69f, 0.66f) : m == ARNES ? v3(0.30f, 0.30f, 0.31f) : v3(0.72f, 0.71f, 0.68f);   // él, de blanco
    static const V T[8] = {{0.20f, 0.045f, 0.035f}, {0.045f, 0.075f, 0.140f}, {0.120f, 0.115f, 0.105f}, {0.050f, 0.085f, 0.055f}, {0.230f, 0.170f, 0.095f}, {0.085f, 0.055f, 0.040f}, {0.30f, 0.29f, 0.27f}, {0.060f, 0.060f, 0.070f}}; static const V P[4] = {{0.040f, 0.055f, 0.095f}, {0.055f, 0.050f, 0.045f}, {0.115f, 0.095f, 0.065f}, {0.030f, 0.030f, 0.034f}};
    static const V H[4] = {{0.028f, 0.018f, 0.012f}, {0.085f, 0.048f, 0.022f}, {0.020f, 0.018f, 0.018f}, {0.24f, 0.17f, 0.085f}}; static const V S[3] = {{0.42f, 0.245f, 0.165f}, {0.26f, 0.140f, 0.085f}, {0.120f, 0.064f, 0.038f}};
    const int k = g->tela; if (g->tela == 99) return m == PIEL || m == GUANTE ? v3(0.42f, 0.245f, 0.165f) : m == CASCO ? v3(0.035f, 0.022f, 0.014f) : m == CHAQUETA ? v3(0.72f, 0.71f, 0.69f) : m == ARNES ? v3(0.05f, 0.03f, 0.02f) : m == PANTALON ? v3(0.045f, 0.050f, 0.070f) : v3(0.030f, 0.022f, 0.018f);   // él, el día del salto
    return m == PIEL || m == GUANTE ? S[(k * 7) % 3] : m == CASCO ? H[(k * 5) % 4] : m == PANTALON || m == ARNES ? P[(k * 3) % 4] : m == BOTA ? v3(0.030f, 0.024f, 0.020f) : T[(k * 5 + k / 8) % 8];
}
static void hoja_pala(V a, V b, float gira) {   // la hoja de una pala vista desde abajo: hombros, punta, el nervio del medio y el canto más claro
    V u = uni(men(b, a)), l = uni(cruz(u, v3(0, 0, 1))), n = cruz(l, u); l = mas(por(l, cosf(gira)), por(n, sinf(gira))); float ax, ay, az, bx, by, bz, cx, cy, cz; if (!pantalla(a, &ax, &ay, &az) || !pantalla(b, &bx, &by, &bz) || !pantalla(mas(a, por(l, 0.115f)), &cx, &cy, &cz)) return;
    bx -= ax; by -= ay; cx -= ax; cy -= ay; const float D = bx * cy - by * cx, L = sqrtf(cx * cx + cy * cy), R = L + sqrtf(bx * bx + by * by) + 2; if (fabsf(D) < 1e-3f) return;
    for (int j = (int)(ay - R); j <= (int)(ay + R); j++) for (int i = (int)(ax - R); i <= (int)(ax + R); i++) { const float x = i + 0.5f - ax, y = j + 0.5f - ay, h = (x * cy - y * cx) / D, s = fabsf((bx * y - by * x) / D); if (h < -0.05f || h > 1.02f || s > 1.1f) continue;
        const float w = (h < 0.10f ? 0.72f + 2.8f * h : 1) * (h > 0.55f ? sqrtf(fmaxf(0, 1 - powf((h - 0.55f) / 0.45f, 2))) : 1), e = (w - s) * L; toca(i, j, lim(fminf(e, (h + 0.02f) * R) + 0.5f, 0, 1), az, por(v3(0.120f, 0.118f, 0.116f), 0.55f + 0.35f * h + 1.6f * paso(0.16f, 0.02f, w - s) + 0.7f * paso(0.16f, 0.05f, s) * paso(0.55f, 0.3f, h) - 0.25f * paso(0.7f, 0.2f, s))); }
}
static V tierra_tapa(V p) {   // la tierra apretada contra el plástico, vista desde dentro: terrones de tres tamaños, con sus grietas, y alguna piedra
    static const float E[3] = {0.036f, 0.014f, 0.0050f}, K[3] = {0.95f, 0.70f, 0.45f}, B[3] = {0.22f, 0.50f, 0.80f}; float to = 1; V c = v3(0.066f, 0.040f, 0.023f);
    for (int e = 0; e < 3; e++) { const float x = p.x / E[e] + 1.1f * ruido3(p.x * 40, p.y * 40, e), y = p.y / E[e] + 1.1f * ruido3(p.x * 40, p.y * 40, e + 7); const int i = (int)floorf(x), j = (int)floorf(y); float f1 = 9, f2 = 9; int id = 0;
        for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) { const float u = i + a + azar(i + a, j + b, 31 + e) - x, v = j + b + azar(i + a, j + b, 47 + e) - y, d = sqrtf(u * u + v * v); if (d < f1) { f2 = f1; f1 = d; id = (i + a) * 71 + (j + b) * 113; } else if (d < f2) f2 = d; }
        const float z = azar(id, e, 5); to *= (1 + K[e] * (z - 0.5f)) * (B[e] + (1 - B[e]) * paso(0.0f, e ? 0.34f : 0.60f, f2 - f1)); if (e == 1 && z > 0.955f) c = v3(0.082f, 0.073f, 0.061f); }
    return por(c, 1.5f * to * (0.75f + 0.5f * fbm(p.x * 9, p.y * 9, 2, 3)));
}
static int caja_ray(V o, V d, V c, V h, float *t0, float *t1, V *n) { V s = men(o, c); const float O[3] = {s.x, s.y, s.z}, D[3] = {d.x, d.y, d.z}, H[3] = {h.x, h.y, h.z}; float a = -1e9f, b = 1e9f; int e = 0; for (int i = 0; i < 3; i++) { float v = 1 / (fabsf(D[i]) > 1e-8f ? D[i] : 1e-8f), p = (-H[i] - O[i]) * v, q = (H[i] - O[i]) * v; if (p > q) { float w = p; p = q; q = w; } if (p > a) { a = p; e = i; } if (q < b) b = q; } *t0 = a; *t1 = b; *n = v3(0, 0, 0); (&n->x)[e] = D[e] > 0 ? -1 : 1; return a < b && b > 0; }
static V CAJA_C, CAJA_H; static int HAY_CAJA;
static V escena(const Cuadro *q, V o, V d, float pix, float *prof) {   // sin el plástico
    float t = 0, tm = 60; int m = NADA; V p, n, c;
    if (LUGAR != 0) { if (d.z < -1e-5f) { t = -o.z / d.z; if (t < tm) m = LUGAR == 1 ? HIERBA : TABLA; else t = tm; } else t = tm; }
    else { if (CORTE && o.y < YC) t = fmaxf(0, (YC - o.y) / fmaxf(d.y, 1e-4f) - 0.02f); if (o.z > 0.3f && d.z < 0) t = fmaxf(t, (0.3f - o.z) / d.z); else if (o.z > 0.3f) t = tm; int i = 0; for (; i < 190 && t < tm; i++) { p = mas(o, por(d, t)); if (p.z > 0.4f && d.z >= 0) { t = tm; break; } const float e = solido(p, &m); if (e < 0.0008f + 0.35f * pix * t) break; t += fmaxf(e * 0.80f, 0.0015f); } if (t >= tm) { t = tm; m = NADA; } }
    if (LUGAR == 1 && d.y > 1e-4f) { const float w = (4.2f - o.y) / d.y; V v = mas(o, por(d, w)); if (w > 0 && w < t && v.z < 1.9f + 0.02f * azar((int)floorf(v.x / 0.145f), 3, 3)) { t = w; m = VALLA; } }   // la valla del patio
    ToqueG g; int hay = NGE && da_gente(o, d, t, &g), k; float te; V nt; if (NTE && da_terron(o, d, hay ? g.t : t, &te, &nt, &k)) { *prof = te; p = mas(o, por(d, te)); return mul(por(v3(0.125f, 0.074f, 0.040f), 0.7f + 0.8f * azar(k, 2, 2)), luz(p, nt, 0)); }
    if (hay) { *prof = g.t; p = mas(o, por(d, g.t)); const Cuerpo *b = G + g.cual; const int preso = LUGAR == 0 && b->tela == 0; V K = ropa(b, g.mat); if (g.mat == CHAQUETA || g.mat == PANTALON) K = por(K, 0.80f + 0.40f * fbm(p.x * 9, p.y * 9, p.z * 5, 3)); V l = preso && CORTE && ZT > -HO + CZ ? mas(por(AMB, 1.5f), por(K3, 0.30f + 0.70f * lim(0.55f * g.n.z - 0.60f * g.n.y - 0.25f * g.n.x, 0, 1))) : luz(p, g.n, LUGAR != 2 && b->tela != 0); const float bo = powf(1 - fmaxf(0, -pe(d, g.n)), 3); return mas(mul(K, l), por(LUGAR == 1 ? v3(0.10f, 0.12f, 0.15f) : v3(0.05f, 0.05f, 0.055f), bo)); }
    *prof = t; if (m == NADA) return cielo_(d); p = mas(o, por(d, t)); float bri; const float pie = pix * t;
    if (m == VALLA) { const float u = p.x / 0.145f, f = fabsf(u - floorf(u) - 0.5f), w = fbm(p.x * 4, p.z * 0.7f, (int)floorf(u) * 3.0f, 5); c = por(mix3(v3(0.26f, 0.165f, 0.090f), v3(0.40f, 0.29f, 0.18f), w), (0.6f + 0.5f * azar((int)floorf(u), 1, 1)) * (1 - 0.75f * paso(0.44f, 0.49f, f))); n = v3(0, -1, 0); return mul(c, luz(p, n, 1)); }
    if (LUGAR != 0) n = v3(0, 0, 1); else { const float e = fmaxf(0.004f, pie * 0.7f); int x; const float s = solido(p, &x); n = uni(v3(solido(v3(p.x + e, p.y, p.z), &x) - s, solido(v3(p.x, p.y + e, p.z), &x) - s, solido(v3(p.x, p.y, p.z + e), &x) - s)); }
    const int cara = CORTE && p.y < YC + 0.012f && n.y < -0.6f; if (cara) { n = v3(0, -1, 0); if (m == HIERBA) m = SUELO; }
    c = tono(p, n, m, pie, &bri); V l;
    if (cara) { l = mas(por(v3(1.0f, 0.95f, 0.88f), 0.85f * q->luz), por(AMB, 1)); const float bo = LUGAR == 0 && m == SUELO ? paso(0.0f, 0.10f, fmaxf(fabsf(p.x) - LX, -HO - p.z)) : 1; c = por(c, 0.45f + 0.55f * bo); if (m == SUELO) c = por(c, 0.62f); }   // la cara del corte, con luz de estudio
    else { l = luz(p, n, 1); if (LUGAR == 0 && p.z < -0.05f) l = por(l, 0.55f + 0.45f * paso(-2.2f, -0.1f, p.z)); if (HAY_CAJA) { const float s = cajad(p, CAJA_C, CAJA_H); l = por(l, 0.45f + 0.55f * paso(0, 0.35f, s)); } if (LUGAR != 0) for (int i = 0; i < NGE && i < 3; i++) { const float a = p.x - G[i].cen.x, b = p.y - G[i].cen.y; if (G[i].cen.z < 1.2f) l = por(l, 0.45f + 0.55f * paso(0.05f, 0.5f, sqrtf(a * a + b * b))); } }
    c = mul(c, l); if (m == CEMENTO && !cara) { V R = men(d, por(n, 2 * pe(d, n))); const float F = 0.05f + 0.6f * powf(1 - fmaxf(0, -pe(d, n)), 5); V e = uni(men(F1, p)); c = mas(mix3(c, por(cielo_(R), 2), F), por(K1, 0.10f * powf(fmaxf(0, pe(R, e)), 60))); }
    return c;
}
static float chorro(V p) {   // cae a 3,2 m/s con su dibujo, y se rompe más cuanto más abajo
    const float z = p.z + 3.2f * TT, q = lim((0.4f - p.z) / 2.2f, 0, 1), x = p.x - 0.35f - 0.07f * (ruido3(z * 1.3f, 2, 1) - 0.5f) - 0.55f * fmaxf(0, p.z - 0.16f), y = p.y - 0.10f, r = sqrtf(x * x + y * y) + 1e-5f, X = x / r, Y = y / r;
    return fmaxf(p.z - 0.36f, r - VI * (0.075f + (0.085f + 0.055f * q) * fbm(X * 1.1f + 3, Y * 1.1f, z * 2.1f, 4) + (0.020f + 0.030f * q) * (ruido3(X * 3.5f, Y * 3.5f, z * 8) - 0.4f)));
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    V c = escena(q, o, d, pix, prof); float t0, t1; V n;
    if (HAY_CAJA && caja_ray(o, d, CAJA_C, CAJA_H, &t0, &t1, &n)) {   // el plástico: la cara de delante y la de detrás reflejan un poco y tiñen; la tapa combada se dibuja con sus líneas
        const int fuera = t0 > 0; for (int k = fuera ? 0 : 1; k < 2; k++) { const float t = k ? t1 : t0; if (t > *prof + 0.01f) continue; V p = mas(o, por(d, t)), l = men(p, CAJA_C); if (k) { n = v3(0, 0, 0); const float a = fabsf(fabsf(l.x) - CAJA_H.x), b = fabsf(fabsf(l.y) - CAJA_H.y), e = fabsf(fabsf(l.z) - CAJA_H.z); if (a < b && a < e) n.x = l.x > 0 ? -1 : 1; else if (b < e) n.y = l.y > 0 ? -1 : 1; else n.z = l.z > 0 ? -1 : 1; }
            const float ra = fbm(p.x * 6, p.y * 6, p.z * 6, 4), ara = paso(0.985f, 0.999f, 1 - fabsf(ruido3(p.x * 7 + p.z * 9, p.y * 7 + p.x * 3, 3) - 0.5f) * 2) * paso(0.45f, 0.7f, ra);   // las rayas
            const float co = fmaxf(0, fabsf(pe(d, n))), F = 0.05f + 0.75f * powf(1 - co, 5); V R = men(d, por(n, 2 * pe(d, n))), rf = mas(por(cielo_(R), 1.5f), por(REB, 0.35f)); for (int i = 0; i < 2 && !SOLAR; i++) { V e = uni(men(i ? F2 : F1, p)); rf = mas(rf, por(i ? K2 : K1, 1.6f * powf(fmaxf(0, pe(R, e)), 90) + 0.10f * powf(fmaxf(0, pe(R, e)), 6))); } if (SOLAR) rf = mas(rf, por(K1, 0.9f * powf(fmaxf(0, pe(R, F1)), 60)));
            c = mix3(mul(c, v3(0.86f, 0.92f, 0.92f)), rf, F); c = mas(c, por(mas(AMB, por(K1, SOLAR ? 0.05f : 0.12f)), 0.045f + 0.05f * ra + 0.30f * ara)); if (!fuera && q->tapa > 0 && n.z < -0.5f) {   // desde dentro: la tierra que ya cubre la tapa
                const float f = 0.62f * fbm(p.x * 3.4f + 2, p.y * 3.4f, 3, 4) + 0.38f * ruido3(p.x * 17, p.y * 17, 5) + 0.10f * (ruido3(p.x * 75, p.y * 75, 9) - 0.5f) + 0.05f * (ruido3(p.x * 210, p.y * 210, 4) - 0.5f), g = q->tapa * 1.25f + 0.10f * (p.x + 0.2f) * (1 - q->tapa), a = paso(1 - g - 0.012f, 1 - g + 0.012f, f); if (a > 0) { const float fino = expf(-(f - 1 + g) * 26) * powf(1 - lim(q->tapa, 0, 1), 1.2f); c = mix3(c, mas(por(tierra_tapa(p), 1 - 0.62f * paso(0.25f, 0.85f, q->tapa)), por(v3(0.200f, 0.120f, 0.060f), 0.45f * fino)), a); } if (a > 0.5f) *prof = t; }
        }
    }
    if (VI > 0) {   // el chorro de cemento: se busca su superficie dentro de un cilindro y se pinta como la capa, con la misma luz de estudio
        const float a = d.x * d.x + d.y * d.y, b = (o.x - 0.35f) * d.x + (o.y - 0.10f) * d.y, h = (o.x - 0.35f) * (o.x - 0.35f) + (o.y - 0.10f) * (o.y - 0.10f) - 0.30f * 0.30f, k = b * b - a * h;
        if (k > 0) { const float zs = ZS > -9 ? sup_cem(0.35f, 0.10f) : ZT; float t = fmaxf(0, (-b - sqrtf(k)) / a); const float t2 = (-b + sqrtf(k)) / a; for (int i = 0; i < 70 && t < t2 && t < *prof; i++) { V p = mas(o, por(d, t)); const float f = chorro(p); if (f > 0.0015f) { t += fmaxf(0.55f * f, 0.002f); continue; } if (p.z < zs - 0.03f) break;
                const float e = 0.006f; V n = uni(v3(chorro(v3(p.x + e, p.y, p.z)) - f, chorro(v3(p.x, p.y + e, p.z)) - f, chorro(v3(p.x, p.y, p.z + e)) - f)); float x; const float l = 0.30f + 0.85f * fmaxf(0, pe(n, uni(v3(-0.50f, -0.80f, 0.30f))));
                c = mul(tono(v3(p.x, p.y, p.z + 3.2f * TT), n, CEMENTO, 1, &x), mas(por(v3(1.0f, 0.95f, 0.88f), 0.85f * q->luz * l), AMB)); *prof = t; break; } }
    }
    if (q->polvo >= 0 && LUGAR == 0) {   // el golpe levanta polvo por los bordes
        const float s = q->polvo, al = 0.18f + 0.55f * (1 - expf(-2.2f * s)), am = paso(0.08f, 0.35f, s) * expf(-0.9f * s); float tr = 1, ta = 0, tb = *prof; if (fabsf(d.z) > 1e-4f) { float u = (-0.9f - o.z) / d.z, v = (al * 1.3f - o.z) / d.z; if (u > v) { float w = u; u = v; v = w; } ta = fmaxf(ta, u); tb = fminf(tb, v); } if (tb > ta) { tb = fminf(tb, ta + 8); const int N = 20; const float ds = (tb - ta) / N, j = azar((int)(d.x * 1e5f), (int)(d.y * 1e5f), 3); for (int i = 0; i < N; i++) { V p = mas(o, por(d, ta + (i + j) * ds)); const float bx = fabsf(p.x) - LX, by = fabsf(p.y) - LY, e = fmaxf(bx, by), g = expf(-powf(e / (0.10f + 0.45f * s), 2)) * paso(al * 1.3f, 0.1f * al, p.z); if (g < 0.02f) continue; const float f = fbm(p.x * 2.1f - s * tanhf(p.x * 1.5f), p.y * 2.1f - 0.6f * s * tanhf(p.y * 2), p.z * 2.1f - 1.5f * s, 4); tr *= expf(-paso(0.42f, 0.75f, f) * g * am * ds * 3.4f); }
            c = mix3(c, mul(v3(0.40f, 0.36f, 0.31f), mas(por(K1, 1.1f), AMB)), 1 - tr); } }
    return c;
}

static void lineas_caja(float ced) {   // los cantos de metal de la caja, y su tapa (combada hacia abajo)
    const V c = CAJA_C, h = CAJA_H, m = LUGAR == 1 ? v3(0.34f, 0.35f, 0.36f) : v3(0.42f, 0.44f, 0.46f);
    for (int i = 0; i < 4; i++) { const float a = i & 1 ? 1 : -1, b = i & 2 ? 1 : -1; linea(mas(c, v3(a * h.x, b * h.y, -h.z)), mas(c, v3(a * h.x, b * h.y, h.z)), 0.018f, 1.6f, m); linea(mas(c, v3(-h.x, a * h.y, -h.z)), mas(c, v3(h.x, a * h.y, -h.z)), 0.018f, 1.6f, por(m, 0.7f)); linea(mas(c, v3(a * h.x, -h.y, b * h.z)), mas(c, v3(a * h.x, h.y, b * h.z)), 0.018f, 1.6f, m); }
    for (int e = -1; e < 2; e += 2) { V u = mas(c, v3(-h.x, e * h.y, h.z)); for (int i = 1; i <= 16; i++) { const float k = i / 16.0f, y = 4 * k * (1 - k); V v = mas(c, v3(-h.x + 2 * h.x * k, e * h.y, h.z - 0.10f * ced * y)); tramo(u, v, 0.018f, 1.6f, m, i == 1, i == 16); u = v; } }
}
static void prepara(Cuadro *q) {
    TT = q->t; BAJA_CAB = 0; LUGAR = (int)(q->lugar + 0.5f); CORTE = q->corte > 0.5f; NGE = NPA = NTE = 0; HU = q->hunde; VI = LUGAR == 0 ? q->vierte : 0; ZC = (LUGAR == 0 ? -HO : 0) + (LUGAR == 0 ? q->caja : 0); ZT = -HO + q->tierra; ZS = q->cemento > 0.01f ? ZT + q->cemento : -99; YC = -CY + 0.008f; SOLAR = LUGAR == 1;
    if (LUGAR == 1) { F1 = uni(v3(-0.55f, -0.60f, 0.62f)); K1 = v3(1.75f, 1.58f, 1.30f); AMB = v3(0.42f, 0.50f, 0.62f); REB = v3(0.12f, 0.13f, 0.07f); K2 = v3(0, 0, 0); F2 = F1; }
    else if (LUGAR == 2) { F1 = v3(-5.5f, -8, 11); F2 = v3(7, -3, 13); K1 = por(v3(2.6f, 2.4f, 2.1f), 1.9f * q->luz); K2 = por(v3(1.3f, 1.5f, 2.0f), 1.5f * q->luz); AMB = v3(0.090f, 0.095f, 0.110f); REB = v3(0.030f, 0.028f, 0.026f); }
    else { F1 = v3(-4.6f, -3.4f, 4.6f); F2 = v3(4.4f, 3.6f, 5.2f); K1 = por(v3(2.10f, 1.98f, 1.76f), q->luz); K2 = por(v3(1.35f, 1.42f, 1.60f), q->luz); AMB = v3(0.040f, 0.048f, 0.075f); REB = v3(0.045f, 0.034f, 0.024f); K3 = por(v3(0.95f, 0.88f, 0.74f), q->vela); }
    const int rota = HU > 0.02f; HAY_CAJA = !rota; CAJA_C = v3(0, 0, ZC + 0.5f * CZ); CAJA_H = v3(CX, CY, 0.5f * CZ);
    punto("tapa", v3(0, 0, ZC + CZ)); punto("fondo", v3(-LX, YC, -HO)); punto("borde", v3(-LX, YC, 0)); punto("fondo2", v3(LX, YC, -HO)); punto("borde2", v3(LX, YC, 0)); punto("tierra", v3(LX, YC, ZT)); punto("cemento", v3(LX, YC, ZS > -9 ? ZS : ZT)); punto("tierra0", v3(-LX, YC, ZT)); punto("cemento0", v3(-LX, YC, ZS > -9 ? ZS : ZT));
    if (HAY_CAJA) lineas_caja(q->cede);
    if (LUGAR == 0) {
        if (q->hombre > 0.5f && !rota) { tumbado(ZC); const Cuerpo *c = G; const V k = v3(0.40f, 0.42f, 0.45f); for (int i = 0; i < 2; i++) { V m = i ? c->md : c->mi; linea(mas(m, v3(0, 0, 0.03f)), mas(m, v3(-0.01f, 0, 0.115f)), 0.030f, 1.5f, v3(0.55f, 0.33f, 0.22f)); } linea(v3(-0.20f, -0.07f, c->mi.z - 0.04f), v3(-0.20f, 0.07f, c->mi.z - 0.04f), 0.022f, 1.6f, k);
            for (int j = 0; j < 4; j++) { const float x0 = -0.42f + 0.30f * j, x1 = x0 + 0.26f; V u = v3(x0, -0.20f, ZC + 0.12f); for (int i = 1; i <= 7; i++) { const float s = i / 7.0f, a = 3.1416f * s; V v = v3(mezcla(x0, x1, s), -0.205f * cosf(a), ZC + 0.12f + 0.155f * sinf(a)); tramo(u, v, 0.026f, 1.7f, por(k, i & 1 ? 1.25f : 0.75f), 0, 0); u = v; } } }   // esposas y cadenas
        if (q->canal > 0) {   // la canaleta del camión: media caña de chapa, con el cemento dentro
            const V d = por(v3(0.93f, 0.10f, 0.36f), 1), b = mas(v3(0.30f, 0.10f, 0.30f), por(d, 2.2f * (1 - q->canal))), e = mas(b, por(d, 2.6f)), u = v3(-0.36f, 0, 0.93f); const V ch = v3(0.115f, 0.120f, 0.128f);
            tramo(b, e, 0.21f, 2, por(ch, 0.62f), 0, 0); tramo(mas(b, por(u, -0.050f)), mas(e, por(u, -0.050f)), 0.085f, 1.6f, ch, 0, 0); tramo(mas(b, por(u, -0.018f)), mas(e, por(u, -0.018f)), 0.030f, 1.6f, por(ch, 1.7f), 0, 0);
            if (VI > 0) tramo(mas(b, por(u, 0.095f)), mas(e, por(u, 0.095f)), 0.110f * VI, 1, v3(0.300f, 0.290f, 0.268f), 0, 0); tramo(mas(b, por(u, 0.070f)), mas(e, por(u, 0.070f)), 0.024f, 1.8f, por(ch, 2.4f), 0, 0); linea(mas(b, por(u, -0.092f)), mas(b, por(u, 0.080f)), 0.030f, 1.8f, por(ch, 2.0f)); }
        if (q->cuerdas > 0.5f) for (int i = 0; i < 4; i++) { const float a = i & 1 ? 0.72f : -0.72f, b = i & 2 ? CY + 0.02f : -CY - 0.02f; linea(v3(a, b, ZC + 0.02f), v3(a * 1.10f, (i & 2 ? 1 : -1) * (LY + 0.30f), 1.15f), 0.024f, 1.8f, v3(0.52f, 0.42f, 0.26f)); if (!(i & 2)) linea(v3(a, -CY - 0.02f, ZC - 0.01f), v3(a, CY + 0.02f, ZC - 0.01f), 0.024f, 1.8f, v3(0.45f, 0.36f, 0.22f)); }
        static const float P[6][4] = {{-0.80f, 1.02f, -1.45f, 0.10f}, {0.62f, 1.06f, -1.75f, 0.55f}, {1.86f, 0.10f, 3.1f, 0.80f}, {-1.90f, -0.15f, 0.05f, 0.35f}, {1.55f, -0.98f, 2.35f, 0.20f}, {-1.45f, -1.02f, 0.75f, 0.70f}}; const int N = (int)(q->gente + 0.5f), po = (int)(q->pose + 0.5f);
        BAJA_CAB = po == 0 ? 0.5f : po == 1 ? 1.0f : 0.8f; for (int i = 0; i < N && i < 6; i++) { V p = v3(P[i][0], P[i][1], 0); const float a = P[i][2]; if (po == 2) { const float s = paso(0.0f, 0.45f, q->polvo); p = mas(p, por(v3(cosf(a), sinf(a), 0), -0.34f * s)); de_pie(p, a, i + 1, 2, 0.35f * s, s > 0.3f ? 1 : 0, 0); } else de_pie(p, a, i + 1, 2, po == 0 ? 0.12f : 0.02f, po == 0 ? 2 : 0, TT * 0.85f + P[i][3]); }
        for (int i = 0; i < NPA; i++) { linea(PALA[i][0], PALA[i][1], 0.034f, 1.6f, v3(0.30f, 0.20f, 0.10f)); hoja_pala(PALA[i][1], PALA[i][2], VUELCA[i]); }
        if (q->cae > 0) for (int i = 0; i < 130; i++) { const float T = 0.62f + 0.12f * azar(i, 1, 5), s = TT / T + azar(i, 2, 5), e = s - floorf(s); const int v = (int)floorf(s); if (azar(i, v, 9) > q->cae) continue; const float x = (azar(i, v, 6) * 2 - 1) * (LX - 0.18f), y = (azar(i, v, 7) * 2 - 1) * (LY - 0.12f), z0 = 0.45f + 0.4f * azar(i, v, 8), z = z0 - 0.5f * 9.8f * (e * T) * (e * T) * 1.25f, su = fmaxf(ZT, fabsf(x) < CX && fabsf(y) < CY ? ZC + CZ : -HO); if (z < su + 0.01f) continue; if (CORTE && y < YC) continue; TE[NTE++] = (Terron){v3(x, y, z), 0.012f + 0.042f * azar(i, v, 4) * azar(i, v, 3)}; }
        const float ve = powf(1 - lim(q->tapa * 1.40f, 0, 1), 1.5f); if ((!CORTE || CAM.z > 1) && ve > 0.01f) { q->luz *= ve; halo(F1, por(v3(1.0f, 0.95f, 0.85f), 1.6f * q->luz), 0.22f, 8); halo(F1, por(v3(0.30f, 0.28f, 0.25f), q->luz), 1.4f, 30); halo(F2, por(v3(0.95f, 0.97f, 1.0f), 1.6f * q->luz), 0.22f, 8); halo(F2, por(v3(0.27f, 0.28f, 0.30f), q->luz), 1.4f, 30); q->luz /= ve; }
    } else if (LUGAR == 1) {   // se sube y salta
        const float s = q->sube, x = mezcla(-0.15f, 0.0f, s), y = mezcla(-0.62f, 0.0f, s), z = s < 1 ? CZ * paso(0.25f, 0.85f, s) : CZ - 0.07f * q->cede + q->salto; de_pie(v3(x, y, z), 1.45f, 99, 2, q->dobla, q->salto > 0.04f ? 1 : 0, 0);
        if (s > 0.02f && s < 0.98f) { Cuerpo *c = G; const float k = sinf(3.1416f * s); c->td.z += 0.22f * k; c->pd.z += 0.22f * k; c->td = mas(c->td, v3(0, 0.16f * k, 0)); c->pd = mas(c->pd, v3(0, 0.16f * k, 0)); c->ti = v3(c->ti.x, mezcla(c->ti.y, -0.50f, 0.5f * k), fmaxf(0.09f, z - 0.30f * k)); c->pi = mas(c->ti, v3(0.02f, 0.17f, -0.04f)); articula(c, v3(cosf(1.45f), sinf(1.45f), 0), v3(-sinf(1.45f), cosf(1.45f), 0), v3(0, 0, 1)); }
        punto("pies", v3(x, y, z)); punto("cabeza", v3(x, y, z + 1.85f));
    } else {   // uno, o los ochenta: ocho filas de diez, de pie unos sobre los hombros de otros
        const float z0 = CZ - 0.08f * q->cede; if (q->uno > 0.5f && q->filas <= 0) { de_pie(v3(0, 0, z0), 1.57f, 99, 2, 0, 0, 0); punto("pies", v3(0, 0, z0)); }
        const int F = (int)ceilf(q->filas); for (int f = 0; f < F && f < 8; f++) { const float e = lim(q->filas - f, 0, 1), caida = 5.5f * (1 - e) * (1 - e) * (e < 1), z = z0 + 1.44f * f + caida; for (int i = 0; i < 10; i++) { const int k = f * 10 + i; const float x = -0.90f + 0.45f * (i % 5) + 0.02f * (azar(k, 1, 1) - 0.5f), y = (i < 5 ? -0.17f : 0.17f); de_pie(v3(x, y, z), 1.57f + 0.12f * (azar(k, 2, 1) - 0.5f), k == 2 ? 99 : 1 + k, 2, 0, 0, 0); } char n[8]; snprintf(n, sizeof n, "f%d", f + 1); punto(n, v3(1.3f, -0.2f, z + 0.9f)); }
        punto("alto", v3(0, 0, z0 + 1.44f * q->filas + 0.4f));
    }
}
static void inicia(void) {}
