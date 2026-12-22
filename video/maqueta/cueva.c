// La cueva Nutty Putty en corte (corto 26 de supervivencia): el terreno partido por el plano y = 0, las galerías huecas y las lámparas
// de quienes están dentro. La profundidad va a escala (38 m); el recorrido es un esquema. x a la derecha, y hacia dentro, z arriba, en metros.
#define _GNU_SOURCE
#define CAMPOS(X) X(ox, 0) X(oy, -30) X(oz, -20) X(cx, 0) X(cy, 0) X(cz, -20) X(fov, 30) X(giro, 0) X(expo, 1) \
    X(u, 30)        /* John: hasta dónde ha llegado su cabeza, en metros por el recorrido (0, la entrada) */ \
    X(lampara, 1)   /* la luz de su casco */ \
    X(john, 1)      /* 0: no está; 2: en la sala, de rodillas ante el agujero */ \
    X(hermano, 0)   /* 1: su hermano, de rodillas junto al agujero; 2: metido en el túnel, detrás de él */ \
    X(tiran, 0)     /* 1: tres rescatistas en la sala, con la cuerda */ \
    X(cuerda, 0)    /* 0-1: cuánta cuerda hay puesta, desde la sala hasta sus pies */ \
    X(roto, 0)      /* 0-1: el anclaje cae y la cuerda se afloja */ \
    X(polvo, -1)    /* segundos desde que se rompe */ \
    X(luces, 0)     /* lámparas en la superficie */ \
    X(bajan, 0)     /* 0-1: los seis que consiguen bajar */ \
    X(canal, 0)     /* 0-1: luz en el Canal del Parto */ \
    X(sello, 0)     /* 1: la entrada, tapada con cemento */ \
    X(marco, 0)     /* 1: en vez de la cueva, una pared con un hueco de 46 x 25 cm y John dentro, de cabeza hacia la cámara */ \
    X(roca, 1)      /* brillo del corte y de las personas */ \
    X(galeria, 1)   /* luz propia de las galerías */
#include "base.h"
#include <sys/stat.h>
#include <unistd.h>

// ---- El recorrido: x, z, y, radio. Hasta SALA es la bajada; desde ahí, el túnel que no salía en los mapas. ----
static const float R0[][4] = {{-4.0, 0.6, .5, .75}, {-4.0, -2.2, .5, .62}, {-3.9, -4.6, .5, .80}, {-3.1, -6.6, .7, .8}, {0.2, -10.1, .7, .8}, {3.4, -13.2, .6, .80},
    {5.4, -15.4, .5, .62}, {5.6, -17.8, .5, .60}, {3.6, -19.6, .5, .60}, {0.6, -20.6, .5, .58}, {-2.0, -21.9, .5, .65}, {-4.2, -23.8, .55, .90}, {-4.3, -25.80, .5, .8},
    {-2.6, -25.74, .22, .42}, {-1.4, -25.85, .16, .41}, {-0.2, -26.6, .14, .39}, {0.75, -27.8, .13, .37}, {1.05, -29.3, .13, .35}, {0.75, -30.8, .13, .33},
    {1.05, -32.3, .12, .33}, {1.85, -33.7, .12, .31}, {2.5, -35.1, .11, .275}, {2.85, -36.5, .10, .235}, {3.05, -37.7, .10, .13}};
#define NR ((int)(sizeof R0 / sizeof R0[0]))
#define SALA 12
#define SUB 8
#define NP ((NR - 1) * SUB + 1)
static V RP[NP]; static float RR[NP], RS[NP], S_AGUJERO, S_FIN;
static V ruta(float s, float *r, V *tan) {
    s = lim(s, 0, RS[NP - 1] - 1e-3f); int a = 0, b = NP - 1; while (b - a > 1) { int m = (a + b) / 2; if (RS[m] <= s) a = m; else b = m; }
    float k = (s - RS[a]) / (RS[b] - RS[a] + 1e-9f); if (r) *r = mezcla(RR[a], RR[b], k);
    if (tan) *tan = uni(men(RP[b < NP - 1 ? b + 1 : b], RP[a > 0 ? a - 1 : a]));
    return mix3(RP[a], RP[b], k);
}
static void haz_ruta(void) {
    for (int i = 0; i < NP; i++) {
        int k = i / SUB; float s = (float)(i % SUB) / SUB; if (k >= NR - 1) { k = NR - 2; s = 1; }
        const float *a = R0[k > 0 ? k - 1 : k], *b = R0[k], *c = R0[k + 1], *d = R0[k < NR - 2 ? k + 2 : k + 1]; float v[4];
        for (int j = 0; j < 4; j++) v[j] = 0.5f * (2 * b[j] + (c[j] - a[j]) * s + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * s * s + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * s * s * s);
        RP[i] = v3(v[0], v[2], v[1]); RR[i] = v[3]; RS[i] = i ? RS[i - 1] + lar(men(RP[i], RP[i - 1])) : 0;
    }
    S_AGUJERO = RS[13 * SUB]; S_FIN = RS[NP - 1];
}
static inline float suelo(float x, float y) { return 0.35f * sinf(x * 0.21f + 0.6f) - 0.012f * (x + 4) * (x + 4) * 0.35f + 0.10f * y * 0.35f + 0.25f * (fbm(x * 0.5f, y * 0.5f, 3, 3) - 0.5f); }

// ---- El hueco (negativo dentro de una galería), en dos mallas: todo a 8 cm y el fondo a 3 cm. ----
static float hueco0(V p) {
    float d = 1e9f, am = 0.05f;
    V q = v3(p.x, p.y * 0.62f, p.z);   // las galerías son más hondas que altas
    for (int i = 0; i < NP - 1; i++) {
        V a = RP[i], b = RP[i + 1]; if (fabsf(p.z - a.z) > 4 && fabsf(p.z - b.z) > 4) continue;
        float ky = 0.62f + 1.0f * paso(SALA + 5, NR - 3, (float)i / SUB), kd = fmaxf(1, ky); a.y *= ky; b.y *= ky; q.y = p.y * ky; float e = cap(q, a, b, RR[i], RR[i + 1]) / kd;
        if (e < d) am = 0.16f * RR[i];
        d = i / SUB < SALA ? smin(d, e, 0.25f) : smin(d, e, 0.06f);
    }
    q.y = p.y * 0.62f;   // La gran rampa: una sala a 45 grados, con su suelo.
    float r = cap(q, v3(-3.0f, 0.7f, -5.9f), v3(3.0f, 0.7f, -11.9f), 1.35f, 1.65f); r = fmaxf(r, -((p.z + 11.9f + 0.9f) + (p.x - 3.0f)) * 0.7071f); if (r < d) am = 0.22f; d = smin(d, r, 0.3f);
    // La sala de abajo, con el suelo casi llano.
    V c = men(q, v3(-4.55f, 0.66f, -24.95f)); r = (sqrtf(c.x * c.x / 4.2f + c.y * c.y / 2.2f + c.z * c.z / 2.3f) - 1) * 1.45f; r = fmaxf(r, -26.32f - p.z); if (r < d) am = 0.10f; d = smin(d, r, 0.12f);
    // El Canal del Parto de verdad: estrecho, pero se abre a otra sala.
    r = smin(cap(q, v3(-6.1f, 0.12f, -25.75f), v3(-7.2f, 0.08f, -25.95f), 0.42f, 0.32f), cap(q, v3(-7.2f, 0.08f, -25.95f), v3(-8.5f, 0.12f, -25.65f), 0.32f, 0.38f), 0.05f); if (r < d) am = 0.06f; d = smin(d, r, 0.08f);
    c = men(q, v3(-9.55f, 0.55f, -24.95f)); r = (sqrtf(c.x * c.x / 1.9f + c.y * c.y / 1.6f + c.z * c.z / 1.7f) - 1) * 1.25f; r = fmaxf(r, -26.15f - p.z); if (r < d) am = 0.10f; d = smin(d, r, 0.12f);
    return d + am * 2.4f * (fbm(p.x * 1.7f, p.y * 1.7f, p.z * 1.7f, 4) - 0.5f);
}
typedef struct { float x0, y0, z0, e; int nx, ny, nz; float *d; } Malla;
static Malla G1 = {-12, -0.4f, -39.4f, 0.08f, 252, 60, 508, 0}, G2 = {-0.6f, -0.3f, -38.6f, 0.03f, 160, 44, 360, 0};
static void hornea(Malla *m) {
    m->d = malloc((size_t)m->nx * m->ny * m->nz * 4);
    #pragma omp parallel for schedule(dynamic, 4)
    for (int k = 0; k < m->nz; k++) for (int j = 0; j < m->ny; j++) for (int i = 0; i < m->nx; i++)
        m->d[((size_t)k * m->ny + j) * m->nx + i] = hueco0(v3(m->x0 + i * m->e, m->y0 + j * m->e, m->z0 + k * m->e));
}
static inline int en(const Malla *m, V p, float *r) {
    float u = (p.x - m->x0) / m->e, v = (p.y - m->y0) / m->e, w = (p.z - m->z0) / m->e;
    if (u < 0 || v < 0 || w < 0 || u >= m->nx - 1 || v >= m->ny - 1 || w >= m->nz - 1) return 0;
    int i = (int)u, j = (int)v, k = (int)w; float a = u - i, b = v - j, c = w - k; long X = m->nx, Y = (long)m->nx * m->ny; const float *q = m->d + k * Y + j * X + i;
    *r = ((q[0] * (1 - a) + q[1] * a) * (1 - b) + (q[X] * (1 - a) + q[X + 1] * a) * b) * (1 - c) + ((q[Y] * (1 - a) + q[Y + 1] * a) * (1 - b) + (q[Y + X] * (1 - a) + q[Y + X + 1] * a) * b) * c;
    return 1;
}
static float TAPON;   // el cemento con que se cerró la entrada
static inline float tapon(V p) { return fmaxf(fabsf(p.x + 4) - 1.3f, fmaxf(p.z - 0.2f, -2.1f - p.z)); }
static int MARCO;
static float ranura(V p) {   // 46 x 25 cm, a 30 m de hondo, con los cantos de roca, y se abre un poco por detrás
    p.z += 30;
    float a = 0.232f + 0.10f * paso(0.35f, 1.2f, p.y), b = 0.127f + 0.10f * paso(0.30f, 1.0f, p.y), r = 0.075f, x = fabsf(p.x) - a + r, z = fabsf(p.z) - b + r, q = sqrtf(fmaxf(x, 0) * fmaxf(x, 0) + fmaxf(z, 0) * fmaxf(z, 0)) + fminf(fmaxf(x, z), 0) - r;
    return q + 0.045f * (fbm(p.x * 9 + 3, p.y * 5, p.z * 9, 4) - 0.5f) - 0.03f * paso(0.05f, -0.01f, p.y) * fbm(p.x * 22, 1, p.z * 22, 2);
}
static inline float hueco(V p) {
    if (MARCO) return ranura(p);
    float r; if (!en(&G2, p, &r) && !en(&G1, p, &r)) return 1.5f;
    return TAPON > 0 ? fmaxf(r, -tapon(p)) : r;
}
static inline float roca(V p) { return fmaxf(fmaxf(-p.y, MARCO ? -9 : p.z - suelo(p.x, p.y)), -hueco(p)); }   // positivo en el aire

// ---- Quién hay y qué luces ----
#define NG 14
static Cuerpo G[NG]; static int NGE;
typedef struct { V p, c, dir; float cono; } Luz;
static Luz LU[12]; static int NL;
static V FOCO;
static void en_ruta(Cuerpo *c, float s, int ropa) {   // de cabeza por el recorrido y de espaldas a la cámara, con el cuerpo siguiendo la curva
    V t; memset(c, 0, sizeof *c); V Y = v3(0, 1, 0);
    #define PT(a) ruta(s - (a), NULL, NULL)
    c->cab = ruta(s, NULL, &t); V n = uni(cruz(t, Y)); float an; ruta(s - 0.4f, &an, NULL); an = lim(an - 0.075f, 0.12f, 0.20f);   // los codos, hasta donde deja la pared
    #define EN(a, l, y) mas(PT(a), mas(por(n, (l)), por(Y, (y))))
    c->arr = uni(mas(t, por(Y, 0.12f))); c->pec = PT(0.27f); c->pel = PT(0.78f); c->lado = n;
    c->ci = EN(0.02f, an, 0.03f); c->mi = EN(-0.27f, an * 0.62f, 0.03f);          // un brazo por delante
    c->cd = EN(0.55f, -an - 0.03f, 0.02f); c->md = EN(0.80f, -an, -0.02f);        // el otro, pegado al cuerpo
    c->ri = EN(1.21f, 0.095f, 0.01f); c->rd = EN(1.19f, -0.090f, -0.01f); c->ti = EN(1.62f, 0.080f, 0.0f); c->td = EN(1.60f, -0.085f, -0.02f);
    c->pi = EN(1.78f, 0.100f, 0.05f); c->pd = EN(1.76f, -0.110f, 0.03f); c->ropa = ropa; ajusta(c);
}
static void de_pie(Cuerpo *c, V b, float m, int ropa, int pose, float f) {   // m: hacia dónde mira (+1, derecha); pose 0 de pie, 1 de rodillas, 2 tirando
    memset(c, 0, sizeof *c); V Y = v3(0, 1, 0);
    #define P2(x, z, y) mas(b, v3((x) * m, (y), (z)))
    c->lado = por(Y, m); c->arr = v3(0.10f * m, 0, 1); c->ropa = ropa;
    if (pose == 1) {
        c->pel = P2(-0.10f, 0.50f, 0); c->pec = P2(0.12f, 0.93f, 0); c->cab = P2(0.27f, 1.17f, 0); c->ri = P2(0.18f, 0.12f, 0.12f); c->rd = P2(0.22f, 0.14f, -0.12f);
        c->ti = P2(-0.26f, 0.08f, 0.12f); c->td = P2(-0.24f, 0.08f, -0.12f); c->pi = P2(-0.42f, 0.06f, 0.12f); c->pd = P2(-0.40f, 0.06f, -0.12f);
        c->ci = P2(0.32f, 0.72f, 0.2f); c->mi = P2(0.56f, 0.62f, 0.15f); c->cd = P2(0.30f, 0.70f, -0.2f); c->md = P2(0.52f, 0.58f, -0.15f); c->arr = v3(-0.35f * m, 0, 1);
    } else if (pose == 2) {
        float e = 0.07f * sinf(f);
        c->pel = P2(-0.24f + e, 0.84f, 0); c->pec = P2(-0.42f + 1.5f * e, 1.28f, 0); c->cab = P2(-0.43f + 1.6f * e, 1.54f, 0); c->ri = P2(0.10f + e, 0.52f, 0.14f); c->rd = P2(-0.14f + e, 0.46f, -0.14f);
        c->ti = P2(0.24f, 0.09f, 0.14f); c->td = P2(-0.26f, 0.09f, -0.14f); c->pi = P2(0.40f, 0.06f, 0.14f); c->pd = P2(-0.10f, 0.06f, -0.14f);
        c->ci = P2(-0.12f + e, 1.12f, 0.16f); c->mi = P2(0.18f + 0.6f * e, 1.10f, 0.02f); c->cd = P2(-0.20f + e, 1.10f, -0.16f); c->md = P2(0.02f + 0.6f * e, 1.09f, -0.02f);
    } else {
        c->pel = P2(0, 0.95f, 0); c->pec = P2(0.02f, 1.40f, 0); c->cab = P2(0.06f, 1.66f, 0); c->ri = P2(0.06f, 0.52f, 0.11f); c->rd = P2(0.02f, 0.52f, -0.11f);
        c->ti = P2(0.02f, 0.09f, 0.12f); c->td = P2(-0.04f, 0.09f, -0.12f); c->pi = P2(0.17f, 0.05f, 0.12f); c->pd = P2(0.12f, 0.05f, -0.12f);
        c->ci = P2(0.02f, 1.12f, 0.24f); c->mi = P2(0.14f, 0.90f, 0.22f); c->cd = P2(0.0f, 1.12f, -0.24f); c->md = P2(0.12f, 0.90f, -0.22f);
    }
    ajusta(c);
}
static void luz(V p, V c, V dir, float cono) { if (NL < 12) { LU[NL].p = p; LU[NL].c = c; LU[NL].dir = uni(dir); LU[NL].cono = cono; NL++; } }
static const float POL[] = {1.0f, 2.9f, 4.6f, 6.2f, 7.8f};   // las poleas, en metros desde el agujero
static V polea(int i, const Cuadro *q) {
    float r; V t, p = ruta(S_AGUJERO + POL[i], &r, &t), n = uni(cruz(v3(0, 1, 0), t)); if (n.z < -0.1f || (fabsf(n.z) <= 0.1f && n.x > 0)) n = por(n, -1);
    p = mas(p, por(n, r * 0.70f)); p.y += 0.06f;
    if (i == 2 && q->roto > 0) p = mix3(p, mas(ruta(S_AGUJERO + 8.2f, NULL, NULL), v3(0.05f, 0, 0)), q->roto);
    return p;
}
static void prepara(Cuadro *q) {
    NGE = 0; NL = 0; TAPON = q->sello; MARCO = q->marco > 0.5f; const V CAL = v3(1.0f, 0.60f, 0.27f), FRI = v3(0.95f, 0.93f, 0.82f);
    if (MARCO) {
        Cuerpo *c = G + NGE++; memset(c, 0, sizeof *c); c->ropa = 0; FOCO = v3(0, 0, -30); const V O = v3(0, 0, -30);
        #define M3(x, y, z) mas(O, v3(x, y, z))
        c->cab = M3(0.008f, 0.195f, 0.004f); c->arr = v3(0.05f, -1, 0.10f); c->pec = M3(0.004f, 0.385f, -0.004f); c->pel = M3(0, 1.02f, 0.02f); c->lado = v3(1, 0, 0.05f);
        c->ci = M3(0.205f, 0.66f, 0); c->mi = M3(0.18f, 1.0f, 0); c->cd = M3(-0.205f, 0.64f, 0.01f); c->md = M3(-0.18f, 0.98f, 0);
        c->ri = M3(0.09f, 1.45f, 0); c->rd = M3(-0.09f, 1.45f, 0); c->ti = M3(0.09f, 1.85f, 0); c->td = M3(-0.09f, 1.85f, 0); c->pi = M3(0.1f, 2.0f, 0); c->pd = M3(-0.1f, 2.0f, 0); ajusta(c);
        V p = M3(0.014f, 0.06f, -0.106f); if (q->lampara > 0) { luz(M3(0.014f, 0.020f, -0.095f), por(CAL, 0.040f * q->lampara), v3(0, -1, 0), 0); halo(p, por(CAL, 1.5f * q->lampara), 0.022f, 6); halo(p, por(CAL, 0.26f * q->lampara), 0.10f, 6); }
        return;
    }
    if (q->john > 1.5f) {
        de_pie(G + NGE, v3(-3.72f, 0.52f, -26.27f), 1, 0, 1, 0); Cuerpo *c = G + NGE++; V d = v3(1, 0, -0.42f), p = mas(c->cab, por(uni(d), 0.15f)); p.y = fmaxf(p.y - 0.05f, 0.10f);
        luz(p, por(CAL, 1.7f * q->lampara), d, 1); V h = p; h.y = -0.05f; halo(h, por(CAL, 0.7f * q->lampara), 0.16f, 6); punto("john", c->cab); FOCO = c->cab;
    } else if (q->john > 0.5f) {
        en_ruta(&G[NGE], q->u, 0); Cuerpo *c = G + NGE++; V t; ruta(q->u, NULL, &t); V p = mas(c->cab, por(c->arr, 0.10f)); p.y = fmaxf(p.y - 0.02f, 0.10f);
        if (q->lampara > 0) { luz(p, por(CAL, 1.9f * q->lampara), t, 1); V h = p; h.y = -0.05f; halo(h, por(CAL, 0.85f * q->lampara), 0.20f, 7); }
        punto("john", c->cab); punto("pies", c->ti); FOCO = c->cab;
    } else FOCO = v3(q->cx, 0, q->cz);
    if (q->hermano > 0.5f) {
        if (q->hermano < 1.5f) de_pie(G + NGE, v3(-4.95f, 0.62f, -26.28f), 1, 1, 1, 0); else en_ruta(G + NGE, q->u - 2.25f, 1);
        Cuerpo *c = G + NGE++; V p = mas(c->cab, por(uni(c->arr), 0.08f)); V d = q->hermano < 1.5f ? v3(1, 0, -0.35f) : men(FOCO, c->cab); p = mas(p, por(uni(d), 0.13f)); p.y = fmaxf(p.y - 0.05f, 0.10f);
        luz(p, por(FRI, 1.5f), d, 1); V h = p; h.y = -0.05f; halo(h, por(FRI, 0.55f), 0.15f, 5); punto("hermano", c->cab);
    }
    if (q->tiran > 0.5f) {
        const float X[3] = {-4.05f, -4.75f, -5.45f};
        for (int i = 0; i < 3; i++) {
            de_pie(G + NGE, v3(X[i], 0.50f + 0.10f * i, -26.29f), 1, 1, 2, 3.2f * q->t + 0.4f * i); Cuerpo *c = G + NGE++; V p = mas(c->cab, v3(0.14f, -0.08f, 0.06f));
            luz(p, por(FRI, 0.9f), v3(1, 0, -0.25f), 1); V h = p; h.y = -0.05f; halo(h, por(FRI, 0.45f), 0.13f, 4);
        }
    }
    if (q->bajan > 0) for (int i = 0; i < 6; i++) {
        float s = lim(q->bajan * (S_AGUJERO + 9) - i * 5.2f, 0, S_AGUJERO + 3.5f - i * 4.4f); if (s < 1.9f) continue;
        if (NGE < NG) en_ruta(G + NGE++, s, 1); V p = ruta(s + 0.1f, NULL, NULL); p.y = 0.2f; if (NL < 11) luz(p, por(FRI, 2.2f), v3(0, 0, -1), 0); V h = p; h.y = -0.05f; halo(h, por(v3(1.0f, 0.55f, 0.20f), 0.95f), 0.32f, 6);
        char n[8]; snprintf(n, sizeof n, "r%d", i + 1); punto(n, p);
    }
    if (q->canal > 0) { luz(v3(-9.5f, 0.35f, -24.3f), por(v3(0.42f, 0.86f, 1.0f), 3.6f * q->canal), v3(0, 0, -1), 0); luz(v3(-7.3f, 0.16f, -25.85f), por(v3(0.42f, 0.86f, 1.0f), 0.55f * q->canal), v3(0, 0, -1), 0); }
    // Las luces de fuera: una por rescatista, repartidas alrededor de la entrada.
    int n = (int)q->luces; for (int i = 0; i < n; i++) {
        float a = azar(i, 1, 7), b = azar(i, 2, 7), x = -4 + (a - 0.5f) * (5 + 20 * b) + (i % 2 ? 0.8f : -0.8f), y = 0.4f + 11 * azar(i, 3, 7) * b; V p = v3(x, y, 0); p.z = suelo(x, y) + 1.1f + 0.5f * azar(i, 4, 7);
        float te = 0.85f + 0.15f * sinf(q->t * 2 + i); V c = i % 5 == 0 ? v3(1.0f, 0.42f, 0.13f) : v3(1.0f, 0.86f, 0.62f); halo(p, por(c, 0.85f * te), 0.10f, 2.6f);
    }
    // La cuerda: de las manos de los que tiran, por las poleas, a los pies de John.
    if (q->cuerda > 0) {
        V P[24]; int k = 0; const V OR = por(v3(2.7f, 0.165f, 0.034f), 0.12f + 0.88f * q->roca);
        P[k++] = v3(-5.35f, 0.45f, -25.19f); P[k++] = v3(-3.95f, 0.45f, -25.19f); P[k++] = v3(-3.05f, 0.30f, -25.55f);
        int np = 0; while (np < 5 && POL[np] < q->u - 1.7f - S_AGUJERO - 0.5f) np++;
        for (int i = 0; i < np; i++) P[k++] = polea(i, q);
        P[k++] = ruta(q->u - 1.70f, NULL, NULL);
        float L = 0; for (int i = 1; i < k; i++) L += lar(men(P[i], P[i - 1])); float va = q->cuerda * L; 
        for (int i = 1; i < k && va > 0; i++) {
            float l = lar(men(P[i], P[i - 1])); V b = va < l ? mix3(P[i - 1], P[i], va / l) : P[i]; va -= l; float com = q->roto * 0.55f * (i > 3);
            V a0 = P[i - 1]; for (int s = 1; s <= 12; s++) { float h = s / 12.0f; V c = mix3(P[i - 1], b, h); c.x += com * 4 * h * (1 - h) * (0.35f + 0.25f * sinf(9 * h + 5 * q->t)); c.z -= com * 1.2f * h * (1 - h); linea(a0, c, 0.026f, 3.4f, OR); a0 = c; }
        }
        for (int i = 0; i < np; i++) if (q->cuerda > 0.25f + 0.12f * i) { V p = polea(i, q); p.y -= 0.03f; if (i != 2 || q->roto <= 0) { V t, e = ruta(S_AGUJERO + POL[i], NULL, &t); linea(p, mas(p, por(uni(men(p, e)), 0.15f)), 0.035f, 2.4f, v3(0.42f, 0.43f, 0.46f)); } bola(p, 0.075f); if (i == 2) punto("anclaje", p); }
    }
    // El polvo y las piedras del anclaje que se suelta.
    if (q->polvo >= 0 && q->polvo < 2.5f) {
        Cuadro e = *q; e.roto = 0; V o = polea(2, &e);
        float t = q->polvo, ap = paso(0, 0.06f, t) * (1 - paso(0.7f, 2.4f, t));
        for (int i = 0; i < 9; i++) { float a = azar(i, 4, 2) * 6.283f, v = 0.25f + 0.5f * azar(i, 3, 2); V p = mas(o, v3(cosf(a) * v * (1 - expf(-3 * t)), 0, sinf(a) * v * (1 - expf(-3 * t)) - 0.35f * t)); p.y = 0.05f; halo(p, por(v3(0.50f, 0.42f, 0.34f), 0.16f * ap), 0.13f + 0.12f * t, 6); }
        for (int i = 0; i < 46; i++) {   // las piedras: trazos cortos en el sentido en que caen
            float a = azar(i, 5, 1) * 6.283f, v = 0.4f + 2.2f * azar(i, 6, 1), k = 0.5f + azar(i, 8, 1); V q0, q1; float t1 = fmaxf(0, t - 0.016f);
            q0 = mas(o, v3(cosf(a) * v * t * 0.6f, 0, sinf(a) * v * t * 0.5f - 3.4f * k * t * t)); q1 = mas(o, v3(cosf(a) * v * t1 * 0.6f, 0, sinf(a) * v * t1 * 0.5f - 3.4f * k * t1 * t1)); q0.y = q1.y = 0.03f;
            if (hueco(q0) < 0.02f) linea(q1, q0, 0.022f + 0.050f * azar(i, 7, 1), 2.4f, por(v3(0.23f, 0.185f, 0.14f), 0.4f + 0.9f * azar(i, 2, 1)));
        }
    }
    punto("entrada", v3(-4, 0, suelo(-4, 0))); punto("agujero", ruta(S_AGUJERO, NULL, NULL)); punto("fondo", ruta(S_FIN, NULL, NULL));
}

// ---- La luz ----
static float tapado(V p, V l) {   // ¿llega la lámpara? (con el borde de la sombra algo blando)
    V d = men(l, p); float D = lar(d), t = 0.05f, s = 1; d = por(d, 1 / D);
    for (int i = 0; i < 30 && t < D - 0.12f; i++) { V x = mas(p, por(d, t)); float r = -hueco(x); if (r < 0.004f) return 0; s = fminf(s, 9 * r / t); t += fmaxf(r * 0.8f, 0.03f); }
    return lim(s, 0, 1);
}
static const V SOL = {-0.46f, -0.66f, 0.60f};   // la luz del estudio, de arriba a la izquierda
static V cerca(V p) {   // el resplandor que sale del corte junto a una lámpara
    V s = v3(0, 0, 0); for (int i = 0; i < NL; i++) { V l = men(LU[i].p, p); s = mas(s, por(LU[i].c, 1 / (pe(l, l) * 3.0f + 0.35f))); } return s;
}
static float corte(float x, float z, float ce, float *b, float *l, float *w) {   // el relieve de la cara cortada
    *w = fbm(x * 0.16f, z * 0.16f, 4, 3); float s = z * 0.95f + 0.10f * x + 2.6f * *w; *b = fbm(s * 1.15f, 0.06f * x, 9, 4); *l = fbm(s * 5.5f, x * 0.22f, 2, 3);
    float g = 0.55f * fbm(x * 2.3f, z * 2.9f, 1, 4); if (ce > 0.01f) g += ce * (0.30f * fbm(x * 9, z * 12, 6, 4) + 0.10f * fbm(x * 48, z * 55, 3, 3)); else g += 0.20f; if (MARCO) g += 0.055f * (fbm(x * 150, z * 165, 5, 3) - 0.5f) + 0.018f * (fbm(x * 520, z * 560, 7, 2) - 0.5f); return g - 0.28f * paso(0.56f, 0.70f, *l);
}
static V luces(V p, V n, float bri) {
    V s = v3(0, 0, 0);
    for (int i = 0; i < NL; i++) {
        V l = men(LU[i].p, p); float d2 = pe(l, l); if (d2 > 60) continue; float d = sqrtf(d2); l = por(l, 1 / d);
        float nl = lim(pe(n, l) * 0.85f + 0.15f, 0, 1), k = nl / (d2 + 0.10f); if (LU[i].cono > 0) k *= 0.16f + 0.84f * paso(0.15f, 0.92f, -pe(l, LU[i].dir));
        if (k < 0.004f) continue; s = mas(s, por(LU[i].c, k * tapado(mas(p, por(n, 0.03f)), LU[i].p) * bri));
    }
    return s;
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    // Las personas se buscan aparte (cada una con su esfera); la roca, por su malla.
    float t = d.y > 0 ? fmaxf(0.05f, -o.y / d.y - 0.002f) : 0.05f, tr = 1e9f, tg = 1e9f; int m = 0, cual = 0;
    for (int g = 0; g < NGE; g++) {   // rayo contra la esfera de cada persona
        V c = men(G[g].cen, o); float b = pe(c, d), h = pe(c, c) - b * b; if (h > G[g].r * G[g].r) continue;
        float x = b - sqrtf(G[g].r * G[g].r - h), f = b + sqrtf(G[g].r * G[g].r - h); int mm;
        for (int i = 0; i < 48 && x < f && x < tg; i++) { float e = persona(mas(o, por(d, x)), G + g, &mm); if (e < 0.0025f + pix * x * 0.4f) { tg = x; cual = g; m = mm; break; } x += e * 0.92f; }
    }
    int dio = 0; float te = fminf(tg, 140);
    for (int i = 0; i < 220 && t < te; i++) {
        V p = mas(o, por(d, t)); if (p.z > 6 && d.z > -0.02f) break; float e = roca(p); if (e < 0.0012f + pix * t * 0.25f) { dio = 1; tr = t; break; } t += lim(e * 0.78f, 0.004f, p.y > 0.1f && p.z > suelo(p.x, p.y) - 0.1f ? 1.6f : 6);
    }
    V c;
    if (tg < tr) {
        *prof = tg; V p = mas(o, por(d, tg)); const Cuerpo *g = G + cual; const float e = 0.006f;
        V n = uni(v3(persona(mas(p, v3(e, 0, 0)), g, 0) - persona(mas(p, v3(-e, 0, 0)), g, 0), persona(mas(p, v3(0, e, 0)), g, 0) - persona(mas(p, v3(0, -e, 0)), g, 0), persona(mas(p, v3(0, 0, e)), g, 0) - persona(mas(p, v3(0, 0, -e)), g, 0)));
        static const float R_[2][NMAT][3] = {{{.86, .84, .80}, {.56, .36, .25}, {.80, .27, .07}, {.12, .17, .30}, {.10, .07, .05}, {.20, .15, .11}, {.05, .05, .055}},   // John: cazadora naranja y vaqueros
                                             {{.84, .82, .78}, {.56, .36, .25}, {.26, .36, .47}, {.12, .13, .16}, {.08, .07, .06}, {.17, .14, .11}, {.60, .16, .06}}};  // los demás: azul
        const float *k = R_[g->ropa ? 1 : 0][m]; V a = v3(k[0], k[1], k[2]); float fp = tg * pix;
        if (m >= PIEL && fp < 0.02f) {   // arrugas de la ropa, a lo ancho del cuerpo
            V q1 = men(p, g->pel); float h = pe(q1, g->eje), x = pe(q1, g->lado), z = pe(q1, g->fre), F = m == PIEL ? 0 : m == BOTA || m == GUANTE ? 0.3f : 1;
            #define AR(h, x, z) (fbm((h) * 26 + 3 * ruido3((x) * 9, (h) * 7, (z) * 9), (x) * 8, (z) * 8, 3))
            float b0 = AR(h, x, z), d1 = AR(h + 0.008f, x, z) - b0, d2 = AR(h, x + 0.008f, z) - b0; n = uni(men(n, por(mas(por(g->eje, d1), por(g->lado, d2)), 2.2f * F * (1 - paso(0.006f, 0.02f, fp))))); a = por(a, 0.80f + 0.40f * b0);
        }
        if (m == CASCO && g->ropa != 2) { V q1 = por(men(p, g->cab), 13); a = por(a, 0.42f + 0.58f * paso(0.34f, 0.62f, fbm(q1.x, q1.y, q1.z, 4))); if (MARCO) a = por(a, 1 - 0.55f * paso(0.011f, 0.006f, fabsf(fabsf(p.x - g->cab.x) - 0.034f))); }   // el casco, sucio de barro
        // Lo que tapa su propio cuerpo y las paredes: oscurece los pliegues y lo pega al sitio.
        float oc = 1; for (int i = 1; i <= 3; i++) { V x = mas(p, por(n, 0.035f * i)); float e = fminf(persona(x, g, 0), x.y > 0 ? fmaxf(-hueco(x), 0) * 0.9f + 0.02f : 1); oc -= (0.035f * i - e) * (i == 1 ? 7 : i == 2 ? 3.5f : 2); } oc = lim(oc, 0.12f, 1);
        float ll = fmaxf(0, pe(n, SOL)), bor = powf(1 - fabsf(pe(n, d)), 3);
        c = mul(a, mas(luces(p, n, 1.15f), por(v3(0.82f, 0.84f, 0.92f), q->roca * (0.20f + 0.05f * n.z + 0.62f * ll) * oc))); c = mas(c, por(v3(0.30f, 0.25f, 0.20f), bor * oc * 0.7f * q->roca));
        if (m == CASCO && g->ropa != 2) c = mas(c, por(v3(0.5f, 0.5f, 0.5f), powf(fmaxf(0, pe(n, uni(men(SOL, d)))), 40) * 0.8f));
    } else if (dio) {
        *prof = tr; V p = mas(o, por(d, tr)); float su = suelo(p.x, p.y), hu = hueco(p), fp = tr * pix, ce = 1 - paso(0.02f, 0.09f, fp);
        if (p.y < 0.012f + fp && hu > 0.004f && p.z < su - 0.004f) {
            // El corte: la tierra de arriba y la caliza en capas, con el borde de las galerías más claro.
            float h = su - p.z, w, b, l, _b, _l, _w, e = fmaxf(0.006f, 1.2f * fp), g = corte(p.x, p.z, ce, &b, &l, &w), k = 0.35f * lim(0.03f / e, 0.12f, 1);
            V n = uni(v3(-(corte(p.x + e, p.z, ce, &_b, &_l, &_w) - g) * k / e, -1, -(corte(p.x, p.z + e, ce, &_b, &_l, &_w) - g) * k / e)); float lu = fmaxf(0, pe(n, SOL)) / 0.66f;
            V a = mix3(v3(0.074f, 0.064f, 0.058f), v3(0.185f, 0.148f, 0.112f), paso(0.32f, 0.68f, b)); a = por(a, 0.58f + 0.85f * (g + 0.12f)); a = por(a, 1 - 0.40f * paso(0.60f, 0.72f, l));
            a = mix3(v3(0.060f, 0.042f, 0.030f), a, paso(0.35f, 1.3f, h + 0.5f * (w - 0.5f)));
            if (TAPON > 0) { float r; if (tapon(p) < 0 && en(&G1, p, &r) && r < 0.02f) { a = por(v3(0.185f, 0.185f, 0.18f), 0.75f + 0.5f * g); a = por(a, 1 - 0.5f * paso(-0.06f, 0.0f, r)); } }
            float foc = expf(-lar(v3(p.x - FOCO.x, 0, p.z - FOCO.z)) * 0.11f);
            c = por(mul(a, v3(0.95f, 0.98f, 1.10f)), q->roca * (0.17f + 0.62f * foc) * (0.30f + 0.85f * lu));
            float ri = expf(-hu / fmaxf(0.028f, 1.6f * fp)), r2 = expf(-hu / 0.22f); V ce_ = cerca(p);
            c = mas(c, por(v3(0.34f, 0.255f, 0.175f), ri * 0.36f * q->roca)); c = mas(c, por(mul(ce_, v3(0.42f, 0.34f, 0.26f)), (ri * 0.60f + r2 * 0.10f))); c = por(c, 1 - 0.30f * expf(-hu / 0.5f) * (1 - ri));
        } else if (p.z > su - 0.05f - fp * 2 && hu > -0.02f) {
            // La superficie: hierba seca y manchas de nieve bajo la luna.
            float ni = paso(0.50f, 0.62f, fbm(p.x * 0.45f, p.y * 0.45f, 7, 4)); V a = mix3(v3(0.12f, 0.105f, 0.075f), v3(0.27f, 0.27f, 0.27f), ni * 0.8f); a = por(a, 0.65f + 0.7f * fbm(p.x * 5, p.y * 5, 3, 3));
            float ca = q->luces > 0 ? expf(-(p.x + 4) * (p.x + 4) * 0.012f - p.y * 0.05f) * lim(q->luces / 60, 0, 1) : 0;
            c = mul(a, mas(v3(0.20f, 0.23f, 0.30f), por(v3(1.0f, 0.72f, 0.42f), 0.9f * ca))); c = mix3(c, v3(0.020f, 0.027f, 0.045f), paso(8, 60, p.y));
        } else {
            // Dentro: la caliza, a la luz de las lámparas.
            const float e = 0.030f; V n = uni(v3(hueco(mas(p, v3(-e, 0, 0))) - hueco(mas(p, v3(e, 0, 0))), hueco(mas(p, v3(0, -e, 0))) - hueco(mas(p, v3(0, e, 0))), hueco(mas(p, v3(0, 0, -e))) - hueco(mas(p, v3(0, 0, e)))));
            float r1 = fbm(p.x * 7, p.y * 7, p.z * 7, 4), r2 = ce > 0 ? fbm(p.x * 26, p.y * 26, p.z * 26, 3) : 0.5f;
            const float f = 0.012f; if (ce > 0) { V g = v3(fbm((p.x + f) * 26, p.y * 26, p.z * 26, 2), fbm(p.x * 26, (p.y + f) * 26, p.z * 26, 2), fbm(p.x * 26, p.y * 26, (p.z + f) * 26, 2)); float h0 = fbm(p.x * 26, p.y * 26, p.z * 26, 2); n = uni(mas(n, por(v3(h0 - g.x, h0 - g.y, h0 - g.z), 1.7f * ce))); }
            V a = mix3(v3(0.25f, 0.185f, 0.125f), v3(0.56f, 0.44f, 0.31f), 0.65f * r1 + 0.35f * r2); float fo = expf(-fmaxf(p.y, 0) * 0.55f);
            V am = por(v3(0.115f, 0.125f, 0.150f), q->galeria * (0.45f + 0.75f * fo) * (0.75f + 0.35f * n.z)); c = mul(a, mas(luces(p, n, 1), am));
        }
    } else {
        // Noche con estrellas.
        *prof = 1e9f; float a = lim(d.z * 1.6f + 0.1f, 0, 1); c = mix3(v3(0.026f, 0.034f, 0.056f), v3(0.004f, 0.007f, 0.016f), a);
        float u = atan2f(d.x, d.y) * 330, v = asinf(d.z) * 330; int i = (int)floorf(u), j = (int)floorf(v); float h = azar(i, j, 9);
        if (h > 0.975f && d.z > 0) { float dx = u - i - 0.2f - 0.6f * azar(i, j, 3), dy = v - j - 0.2f - 0.6f * azar(i, j, 4), b = (h - 0.975f) / 0.025f; c = mas(c, por(v3(0.9f, 0.95f, 1.1f), (0.10f + 0.9f * b * b) * expf(-(dx * dx + dy * dy) * 40))); }
    }
    return c;
}
// Calcular los huecos lleva unos segundos: se guardan junto al ejecutable y se rehacen si este es más nuevo.
static void inicia(void) {
    haz_ruta(); Malla *m[2] = {&G1, &G2}; char exe[1000], n[1100]; ssize_t l = readlink("/proc/self/exe", exe, 999); exe[l > 0 ? l : 0] = 0; struct stat a, b;
    for (int i = 0; i < 2; i++) {
        size_t N = (size_t)m[i]->nx * m[i]->ny * m[i]->nz; snprintf(n, sizeof n, "%s.hueco%d", exe, i + 1);
        if (!stat(exe, &a) && !stat(n, &b) && b.st_mtime >= a.st_mtime && (size_t)b.st_size == 4 * N) { FILE *f = fopen(n, "rb"); m[i]->d = malloc(4 * N); size_t k = fread(m[i]->d, 4, N, f); fclose(f); if (k == N) continue; free(m[i]->d); }
        hornea(m[i]); char t[1200]; snprintf(t, sizeof t, "%s.%d", n, (int)getpid()); FILE *f = fopen(t, "wb"); if (f) { fwrite(m[i]->d, 4, N, f); fclose(f); rename(t, n); }
    }
    fprintf(stderr, "agujero %.2f, fin %.2f m\n", S_AGUJERO, S_FIN);
}
