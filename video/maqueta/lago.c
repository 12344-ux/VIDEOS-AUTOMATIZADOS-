// El lago Peigneur (Luisiana) visto desde fuera, el 20 de noviembre de 1980 (corto 46): la plataforma con su torre de 45 m sobre tres metros de agua, que se
// inclina y desaparece; el remolino de 400 m de ancho, que se traga once barcazas; el fondo de barro cuando el lago se vacía, y nueve de las once, que
// vuelven a salir. La torre, el lago y las barcazas van a escala; la hondura del remolino es dibujo (nadie la midió). El agua no es una simulación: es una
// superficie con su embudo, su espuma en espiral y sus reflejos. x a la derecha, y al fondo, z arriba, en metros; el origen, en la plataforma.
#define CAMPOS(X) \
    X(ox, 0) X(oy, -150) X(oz, 5) X(cx, 0) X(cy, 0) X(cz, 16) X(fov, 40) X(giro, 0) X(expo, 1) \
    X(solaz, 62) X(solel, 17) X(noche, 0) X(gris, 0.30) X(alto, 0) X(dx, 0) X(dy, 0) X(nubes, 0) X(nubez, 900) X(nubeh, 500)   /* cielo.h */ \
    X(torre, 1)     /* 1: la plataforma, con su torre */ \
    X(ladea, 0)     /* grados que se inclina, hacia la derecha */ \
    X(hunde, 0)     /* metros que se ha hundido */ \
    X(hombres, 0)   /* 1: los siete, en la plataforma */ \
    X(viento, 0.6)  /* el oleaje: 0, un espejo */ \
    X(hierve, 0)    /* 0-1: el agua, blanca, donde se hunde la torre */ \
    X(remo, 0)      /* 0-1: el remolino */ \
    X(radio, 200) X(hondo, 24) X(gira, 1) \
    X(turbia, 0)    /* 0-1: el agua, marrón de barro */ \
    X(nivel, 0)     /* lo que ha bajado el lago (el fondo está a -3) */ \
    X(traga, -1)    /* segundos desde que empiezan a caer las once barcazas; -1: no hay */ \
    X(corchos, -1)  /* segundos desde que empiezan a salir las nueve; -1: no hay */ \
    X(costa, 900)   /* a qué distancia está la otra orilla */
#include "base.h"
#include "cielo.h"

// ---- Las piezas: cajas orientadas, en grupos con su esfera. ----
enum { CHAPA, CUBIERTA, CASETA, TUBOS, BODEGA, NEGRO, GENTE };
typedef struct { V c, x, y, z, h, col; int m; } Caja;
typedef struct { V cen; float r; int a, b; } Grupo;
static Caja CJ[600]; static int NCJ; static Grupo GP[24]; static int NGP;
static V OG, XG, YG, ZG;   // el marco del grupo que se está montando
static inline V EN(float x, float y, float z) { return mas(OG, mas(por(XG, x), mas(por(YG, y), por(ZG, z)))); }
static void marco(V o, float rumbo, float cabeceo, float balanceo) {   // rumbo desde +x; cabeceo: la proa (x) hacia abajo; balanceo: la banda de y arriba
    const float a = rumbo, b = cabeceo, c = balanceo; V x = v3(cosf(a) * cosf(b), sinf(a) * cosf(b), -sinf(b)), y = v3(-sinf(a), cosf(a), 0), z = cruz(x, y);
    OG = o; XG = x; YG = mas(por(y, cosf(c)), por(z, sinf(c))); ZG = cruz(XG, YG);
}
static void abre(void) { GP[NGP].a = NCJ; }
static void cierra(V c, float r) { GP[NGP].cen = c; GP[NGP].r = r; GP[NGP].b = NCJ; NGP++; }
static void caja(float x, float y, float z, float a, float b, float c, int m, V col) { if (NCJ >= 600) return; CJ[NCJ++] = (Caja){EN(x, y, z), XG, YG, ZG, v3(a, b, c), col, m}; }
typedef struct { float t; V n, l; const Caja *c; int quien, mat; } Toque;
static inline void rcaja(const Caja *c, V o, V d, Toque *q) {
    V s = men(o, c->c); const float O[3] = {pe(s, c->x), pe(s, c->y), pe(s, c->z)}, D[3] = {pe(d, c->x), pe(d, c->y), pe(d, c->z)}, H[3] = {c->h.x, c->h.y, c->h.z}; float a = -1e9f, b = 1e9f; int e = 0;
    for (int i = 0; i < 3; i++) { float v = 1 / (fabsf(D[i]) > 1e-9f ? D[i] : 1e-9f), t0 = (-H[i] - O[i]) * v, t1 = (H[i] - O[i]) * v; if (t0 > t1) { float k = t0; t0 = t1; t1 = k; } if (t0 > a) { a = t0; e = i; } if (t1 < b) b = t1; }
    if (a > b || a < 1e-3f || a >= q->t) return; q->t = a; q->c = c; q->l = v3(O[0] + D[0] * a, O[1] + D[1] * a, O[2] + D[2] * a); V n = e == 0 ? c->x : e == 1 ? c->y : c->z; q->n = por(n, D[e] > 0 ? -1 : 1);
}
static Cuerpo G[8]; static int NGE; static V CG; static float RG;   // los siete hombres y la esfera que los contiene
static void objetos(V o, V d, Toque *q, int con_gente) {
    for (int g = 0; g < NGP; g++) { V s = men(GP[g].cen, o); float k = pe(s, d), l = pe(s, s) - k * k; if (l > GP[g].r * GP[g].r || (k < 0 && pe(s, s) > GP[g].r * GP[g].r)) continue; for (int i = GP[g].a; i < GP[g].b; i++) rcaja(CJ + i, o, d, q); }
    if (!con_gente || !NGE) return; V s = men(CG, o); float k = pe(s, d), l = pe(s, s) - k * k; if (l > RG * RG) return; float h = sqrtf(RG * RG - l), t = fmaxf(k - h, 0.05f), f = fminf(k + h, q->t);
    for (int i = 0; i < 90 && t < f; i++) { int c, m; V p = mas(o, por(d, t)); float e = gente(p, G, NGE, &c, &m); if (e < 0.004f) { q->t = t; q->c = NULL; q->quien = c; q->mat = m; const float x = 0.006f; q->n = uni(v3(gente(v3(p.x + x, p.y, p.z), G, NGE, 0, 0) - e, gente(v3(p.x, p.y + x, p.z), G, NGE, 0, 0) - e, gente(v3(p.x, p.y, p.z + x), G, NGE, 0, 0) - e)); return; } t += fmaxf(e * 0.9f, 0.004f); }
}

// ---- El agua y el fondo. ----
static float RN, AR, AW;   // el radio del embudo; sus brazos
static inline float fondo_lago(const Cuadro *q, float x, float y, float r) {
    float b = -3.05f + 1.0f * (fbm(x / 70 + 3, y / 70, 1.5f, 4) - 0.5f) + 0.22f * (fbm(x / 7, y / 7, 4.5f, 3) - 0.5f);
    if (q->remo > 0) b -= q->remo * q->hondo * 1.25f / (1 + powf(r / (RN * 0.95f), 2.2f)); return b;
}
static inline float eta(const Cuadro *q, float x, float y, float r) {
    float z = q->nivel; if (q->remo <= 0 || r > q->radio * 1.6f) return z; const float u = r / RN, e = paso(q->radio * 1.6f, q->radio * 0.5f, r) * q->remo;
    z -= e * q->hondo / (1 + u * u); float f = 3 * (atan2f(y, x) + 3.4f * logf(u + 0.05f) - AW); return z + e * AR * u / (1 + u * u) * (0.6f * sinf(f) + 0.4f * sinf(2 * f + 1.3f));
}
static inline float sup(const Cuadro *q, float x, float y, int *barro) {   // lo que se ve desde arriba: el agua o, donde ya no llega, el barro
    const float r = sqrtf(x * x + y * y), a = eta(q, x, y, r); *barro = 0; if (q->nivel > -1.6f) return a; const float b = fondo_lago(q, x, y, r); if (b > a) { *barro = 1; return b; } return a;
}
static float al_agua(const Cuadro *q, V o, V d, float tm, int *barro) {   // a qué distancia da el rayo en el agua (o en el barro); -1, si no da
    *barro = 0; const float alto = q->nivel + (q->nivel > -1.6f ? 0.6f + AR * 0.5f : 1.4f); float t = o.z > alto ? (d.z < -1e-5f ? (alto - o.z) / d.z : 1e9f) : 0; if (t > tm || t > 60000) return -1;
    if (q->remo <= 0 && q->nivel > -1.6f) { t = d.z < -1e-5f ? (q->nivel - o.z) / d.z : -1; return t > 0 && t < tm && t < 60000 ? t : -1; }
    const float dh = sqrtf(d.x * d.x + d.y * d.y), S = q->nivel > -1.6f ? 0.62f : 0.95f; float ta = t, ha = 1e9f;
    for (int i = 0; i < 90 && t < tm && t < 60000; i++) { V p = mas(o, por(d, t)); float h = p.z - sup(q, p.x, p.y, barro); if (h < 0.004f + 0.0004f * t) { if (h < 0 && ha < 1e8f) t = ta + (t - ta) * ha / (ha - h); return t; } if (h > 40 && d.z > 0) return -1; ta = t; ha = h; t += fmaxf(h / (fmaxf(0, -d.z) + S * dh + 1e-4f), 0.02f + 0.0003f * t); }
    return t < tm && t < 60000 && d.z < 0 ? t : -1;
}
static V onda(float x, float y, float pie, float f) {   // el oleaje, como inclinación de la superficie; las olas más finas que un píxel se quitan
    static const float LA[6] = {60, 21, 7.5f, 2.7f, 1.0f, 0.38f}, PE[6] = {0.006f, 0.012f, 0.020f, 0.030f, 0.036f, 0.036f}; V n = v3(0, 0, 0);
    for (int i = 0; i < 6; i++) { float k = (1 - paso(0.10f, 0.45f, pie / LA[i])) * f; if (k <= 0) continue; float u = x / LA[i] * 0.75f + 1.7f * i + TT * 0.42f / sqrtf(LA[i]), v = y / LA[i] * 1.3f + TT * 0.18f / sqrtf(LA[i]), w = 2.3f * i + TT * 0.35f / sqrtf(LA[i]), a = ruido3(u, v, w); n.x += k * PE[i] * 5 * (ruido3(u + 0.2f, v, w) - a); n.y += k * PE[i] * 5 * (ruido3(u, v + 0.2f, w) - a); }
    return n;
}
static float vetas(float r, float th, float *grueso) {   // la espuma del remolino: vetas en espiral que giran más deprisa cuanto más adentro
    const float L = logf(r / RN + 0.04f), T = 1.7f; float s = 0, g = 0;
    for (int i = 0; i < 2; i++) { float ph = TT / T + 0.5f * i; ph -= floorf(ph); const float w = 1 - fabsf(2 * ph - 1), om = 2.3f / (0.55f + powf(r / RN, 1.15f)), u = th - om * AW * 0 - om * (ph - 0.5f) * T + 3.4f * L - AW, v = L * 1.3f + 0.55f * (ph - 0.5f) + 5 * i, c = cosf(u), e = sinf(u);
        s += w * (0.55f * ruido3(c * 6, e * 6, v * 1.6f) + 0.30f * ruido3(c * 15, e * 15, v * 4.0f) + 0.15f * ruido3(c * 36, e * 36, v * 9.0f)); g += w * ruido3(c * 2.2f, e * 2.2f, v * 0.8f + 9); }
    *grueso = g; return s;
}

// ---- El horizonte: una plancha (horizonte.ppm en la carpeta de datos, con la línea del agua a la mitad de su alto) o, sin ella, una arboleda dibujada. ----
static uint8_t *HO; static int HW, HH; static V PL_HOR, PL_CIE;   // la plancha y sus dos luces: la de junto a los árboles y la de lo alto
#define H_PX 4000.0f   /* píxeles de la plancha por radián, junto al agua (unos árboles de 20 m a 900 m); hacia arriba, el cielo se va comprimiendo para que llegue a todo el cuadro */
static V horizonte(V d) {
    const float e = asinf(lim(d.z, -1, 1)), a = atan2f(d.x, d.y); V c = cielo(v3(d.x, d.y, fmaxf(d.z, 0.0f)), 0);
    if (!HO || CAM.z > 40) { float h = 0.010f + 0.012f * fbm(a * 38, 3, 1, 4); if (e < h) c = por(mix3(v3(0.030f, 0.040f, 0.022f), v3(0.060f, 0.065f, 0.035f), ruido3(a * 420, e * 420, 1)), 1.6f * C_HOR.y + 0.2f); return c; }
    const float g = H_PX / (1 + 3.2f * fmaxf(e, 0)), gx = H_PX / (1 + 3.2f * fmaxf(e - 0.045f, 0)); float x = 0.5f * HW + (a + 0.10f) * gx, y = 0.5f * HH - fmaxf(e, 0) * g; x = fabsf(fmodf(fabsf(x), 2.0f * HW)); if (x > HW - 1.001f) x = fmaxf(0, 2 * HW - 2.002f - x); const float arriba = paso(0.0f, 0.10f, y / (0.5f * HH)); y = lim(y, 0, HH - 1.001f);
    const int i = (int)x, j = (int)y; x -= i; y -= j; const uint8_t *p = HO + 3 * ((long)j * HW + i); float s[3];
    for (int k = 0; k < 3; k++) { float v = ((LIN8[p[k]] * (1 - x) + LIN8[p[k + 3] ] * x) * (1 - y) + (LIN8[p[k + 3 * HW]] * (1 - x) + LIN8[p[k + 3 + 3 * HW]] * x) * y); s[k] = v; }
    return mix3(c, por(v3(s[0], s[1], s[2]), 1.12f), arriba);
}
static V tierra(float x, float y, float pie) {   // la otra orilla, desde el aire: arboledas, cañaverales y caminos
    float a = fbm(x / 420 + 5, y / 420, 2.5f, 4), h = fbm(x / 38, y / 38, 6.5f, 4), f = lim(pie / 30, 0, 1); int i = (int)floorf(x / 310 + 0.25f * sinf(y / 500)), j = (int)floorf(y / 240); float s = azar(i, j, 11), surco = pie < 6 ? 0.5f + 0.5f * sinf((s > 0.5f ? x : y) * 0.9f) : 0.5f;
    V campo = mix3(v3(0.110f, 0.125f, 0.045f), v3(0.190f, 0.150f, 0.080f), s), arbol = por(v3(0.030f, 0.046f, 0.020f), 0.55f + 0.95f * mezcla(h, 0.5f, f)); return mix3(por(campo, 0.85f + 0.25f * surco), arbol, paso(0.47f, 0.53f, a + 0.25f * (h - 0.5f)));
}

// ---- Las líneas (la torre, las barandillas) no las ve el rayo: su reflejo se pinta aparte, del revés, y el agua lo mueve. ----
static Trazo *REF;
static V TOR; static void palo(V a, V b, float w, float m, V c) { linea(a, b, w, m, c); if (REF) { if (a.z < 0 && b.z < 0) return; if (a.z < 0) a = mix3(b, a, b.z / (b.z - a.z)); else if (b.z < 0) b = mix3(a, b, a.z / (a.z - b.z));
        Trazo *l = LIN; LIN = REF; a.z = -a.z; b.z = -b.z; linea(a, b, w, m, por(c, 0.8f)); LIN = l; } }   // solo lo que asoma del agua
static void plataforma(const Cuadro *q) {
    const float b = q->ladea * 0.0174533f; const V pie = v3(9, 0, -2); marco(v3(0, 0, 0), 0, b, -0.30f * b); OG = mas(pie, men(v3(0, 0, -q->hunde), EN(pie.x, pie.y, pie.z))); OG = v3(OG.x, OG.y, OG.z);
    const V oxi = v3(0.165f, 0.060f, 0.036f), gri = v3(0.20f, 0.205f, 0.21f), blan = v3(0.50f, 0.485f, 0.44f), tubo = v3(0.145f, 0.090f, 0.055f), azul = v3(0.050f, 0.095f, 0.150f);
    abre(); caja(0, 0, 0.2f, 26, 8.5f, 2.2f, CHAPA, oxi); caja(0, 0, 2.52f, 26.1f, 8.6f, 0.12f, CUBIERTA, gri);
    for (int i = 0; i < 4; i++) caja(12 + (i & 1 ? 4.6f : -4.6f), i & 2 ? 4.6f : -4.6f, 5.1f, 0.32f, 0.32f, 2.6f, CHAPA, v3(0.34f, 0.26f, 0.07f)); caja(12, 0, 7.75f, 5.6f, 5.6f, 0.22f, CUBIERTA, gri); caja(12, 0, 4.2f, 1.5f, 1.5f, 1.6f, CHAPA, v3(0.09f, 0.09f, 0.10f));
    caja(16.0f, 3.2f, 9.4f, 1.5f, 1.9f, 1.45f, CASETA, blan); caja(-16.5f, 0, 5.0f, 7.0f, 6.4f, 2.4f, CASETA, blan); caja(-18.2f, 0, 9.4f, 4.6f, 5.2f, 2.0f, CASETA, v3(0.46f, 0.45f, 0.42f)); caja(-16.5f, 0, 7.5f, 7.3f, 6.8f, 0.12f, CUBIERTA, gri); caja(-18.2f, 0, 11.5f, 4.9f, 5.5f, 0.12f, CUBIERTA, gri);
    caja(0.5f, 3.7f, 3.5f, 6.8f, 2.6f, 0.85f, TUBOS, tubo); caja(0.5f, -5.0f, 3.7f, 5.2f, 1.9f, 1.05f, CHAPA, azul); caja(21.5f, -4.4f, 3.7f, 2.6f, 2.3f, 1.1f, CHAPA, v3(0.36f, 0.14f, 0.04f)); caja(-5.6f, -5.6f, 5.4f, 0.55f, 0.55f, 2.8f, CHAPA, v3(0.40f, 0.30f, 0.06f)); caja(-5.6f, -5.6f, 8.9f, 1.3f, 1.0f, 0.9f, CASETA, v3(0.42f, 0.32f, 0.07f));
    caja(12, 0, 45.2f, 1.5f, 1.5f, 0.45f, CHAPA, v3(0.10f, 0.10f, 0.11f)); caja(12, 0, 25.5f, 0.55f, 0.55f, 1.1f, CHAPA, v3(0.45f, 0.30f, 0.05f)); cierra(EN(0, 0, 20), 42);
    const V c = TOR, cl = por(c, 1.5f); const int N = 9; const float Z0 = 8.0f, Z1 = 44.8f;
    for (int i = 0; i <= N; i++) {
        float k = (float)i / N, k2 = (float)(i + 1) / N, w = mezcla(4.7f, 1.1f, k), v = mezcla(4.7f, 1.1f, k2), z = mezcla(Z0, Z1, k), s = mezcla(Z0, Z1, k2);
        for (int e = 0; e < 4; e++) { float a0 = e == 0 || e == 3 ? -1 : 1, b0 = e < 2 ? -1 : 1, a1 = e == 0 || e == 1 ? 1 : -1, b1 = e == 1 || e == 2 ? 1 : -1; if (e == 1) a0 = 1, b0 = -1, a1 = 1, b1 = 1; if (e == 2) a0 = 1, b0 = 1, a1 = -1, b1 = 1; if (e == 3) a0 = -1, b0 = 1, a1 = -1, b1 = -1; if (e == 0) a0 = -1, b0 = -1, a1 = 1, b1 = -1; V q0 = e & 1 ? c : cl;
            palo(EN(12 + a0 * w, b0 * w, z), EN(12 + a1 * w, b1 * w, z), 0.20f, 1.1f, q0); if (i == N) continue; palo(EN(12 + a0 * w, b0 * w, z), EN(12 + a0 * v, b0 * v, s), 0.42f, 2.0f, cl); palo(EN(12 + a0 * w, b0 * w, z), EN(12 + a1 * v, b1 * v, s), 0.15f, 0.9f, q0); palo(EN(12 + a1 * w, b1 * w, z), EN(12 + a0 * v, b0 * v, s), 0.15f, 0.9f, q0); }
    }
    palo(EN(12, 0, 45), EN(12, 0, 8), 0.12f, 1.0f, por(c, 0.8f)); palo(EN(12, 0, 24.5f), EN(12, 0, -2), 0.30f, 1.6f, por(c, 1.3f));   // el cable y la sarta de perforación
    palo(EN(-5.6f, -5.6f, 9.6f), EN(4.5f, -13.5f, 20.5f), 0.45f, 1.8f, v3(0.42f, 0.29f, 0.06f)); palo(EN(4.5f, -13.5f, 20.5f), EN(4.5f, -13.5f, 11), 0.05f, 0.8f, c); palo(EN(-5.6f, -5.6f, 12.5f), EN(4.5f, -13.5f, 20.5f), 0.08f, 0.8f, c);
    for (int e = 0; e < 2; e++) for (int i = 0; i < 26; i++) { float x = -26 + 2.08f * i, y = e ? 8.5f : -8.5f; V r = por(v3(0.50f, 0.40f, 0.10f), 0.8f); linea(EN(x, y, 2.6f), EN(x, y, 3.7f), 0.05f, 0.7f, r); linea(EN(x, y, 3.7f), EN(x + 2.08f, y, 3.7f), 0.06f, 0.8f, r); linea(EN(x, y, 3.2f), EN(x + 2.08f, y, 3.2f), 0.04f, 0.6f, r); }
    punto("cima", EN(12, 0, 45.6f)); punto("pie", EN(12, 0, 0)); punto("piso", EN(12, 0, 8)); punto("proa", EN(26, 0, 2.6f)); punto("popa", EN(-26, 0, 2.6f)); punto("casa", EN(-18, -5, 11));
    NGE = 0; if (q->hombres > 0.5f) {   // los siete: cuatro en el piso de la torre y tres en cubierta
        static const float P[7][4] = {{8.2f, -4.9f, 7.97f, 0.5f}, {11.0f, -1.9f, 7.97f, 0.2f}, {13.7f, -2.2f, 7.97f, 2.9f}, {16.0f, -4.9f, 7.97f, 2.5f}, {4.2f, -7.7f, 2.64f, 0.4f}, {8.0f, -7.8f, 2.64f, 2.6f}, {17.8f, -7.7f, 2.64f, 2.2f}}; V m = v3(0, 0, 0);
        for (int i = 0; i < 7; i++) { Cuerpo *g = G + NGE++; memset(g, 0, sizeof *g); g->ropa = 1; g->tela = i; const float a = P[i][3] + 0.10f * sinf(TT * 0.9f + i), s = 0.05f * sinf(TT * 1.7f + 2 * i); V F = mas(por(XG, cosf(a)), por(YG, sinf(a))), L = cruz(ZG, F), b0 = EN(P[i][0], P[i][1], P[i][2]);
            #define Q(f, l, h) mas(b0, mas(por(F, f), mas(por(L, l), por(ZG, h))))
            g->pel = Q(0, 0, 0.95f); g->pec = Q(0.03f, 0, 1.42f); g->cab = Q(0.07f, 0, 1.655f); g->arr = ZG; g->lado = L; g->ti = Q(0.03f, 0.14f, 0.09f); g->td = Q(-0.03f, -0.14f, 0.09f); g->pi = Q(0.20f, 0.17f, 0.05f); g->pd = Q(0.14f, -0.17f, 0.05f); g->ri = Q(0.06f, 0.12f, 0.52f); g->rd = Q(0.03f, -0.12f, 0.52f);
            if (i % 3 == 0) { g->ci = Q(0.10f, 0.30f, 1.20f); g->cd = Q(0.10f, -0.30f, 1.20f); g->mi = Q(0.36f, 0.16f, 1.24f + s); g->md = Q(0.36f, -0.14f, 1.20f - s); } else { g->ci = Q(-0.04f, 0.27f, 1.16f); g->cd = Q(0.06f, -0.27f, 1.16f); g->mi = Q(0.10f, 0.26f, 0.92f); g->md = Q(0.28f, -0.20f, 1.05f + s); }
            ajusta(g); m = mas(m, por(g->cen, 1.0f / 7)); char n[8]; snprintf(n, sizeof n, "h%d", i + 1); punto(n, mas(g->cab, por(ZG, 0.35f))); }
        CG = m; RG = 0; for (int i = 0; i < NGE; i++) RG = fmaxf(RG, lar(men(G[i].cen, m)) + G[i].r);
    }
}
static void barcaza(V p, float rumbo, float cab, float bal, int i, float k) {   // 59 x 10,7 m, abierta por arriba, como las del canal
    static const V COL[5] = {{0.190f, 0.062f, 0.036f}, {0.075f, 0.085f, 0.098f}, {0.200f, 0.110f, 0.050f}, {0.055f, 0.085f, 0.110f}, {0.240f, 0.080f, 0.045f}}; const V c = COL[i % 5], d = por(c, 0.8f); marco(p, rumbo, cab, bal); abre();
    const float L = 29.6f * k, A = 5.35f * k; caja(0, 0, -0.2f * k, L, A, 0.8f * k, CHAPA, c); caja(0, A - 0.45f * k, 1.6f * k, L, 0.45f * k, 1.1f * k, CHAPA, c); caja(0, -A + 0.45f * k, 1.6f * k, L, 0.45f * k, 1.1f * k, CHAPA, c);
    caja(L - 2.4f * k, 0, 1.5f * k, 2.4f * k, A, 1.05f * k, CHAPA, c); caja(-L + 2.4f * k, 0, 1.5f * k, 2.4f * k, A, 1.05f * k, CHAPA, c); caja(0, 0, 0.75f * k, L - 4.8f * k, A - 0.9f * k, 0.15f * k, BODEGA, d); cierra(p, 30.6f * k);
}
static float FOX[24], FOY[24], FOR_[24], FOA[24]; static int NFO;   // manchas de espuma: centro, radio y fuerza
static void mancha(float x, float y, float r, float a) { if (NFO < 24 && a > 0.01f) { FOX[NFO] = x; FOY[NFO] = y; FOR_[NFO] = r; FOA[NFO++] = a; } }
static float CENTRO_Z;
// El agua que salta: nubes de gotas con volumen (centro, radio, alto, fuerza y edad), que se recorren a pasos.
typedef struct { float x, y, r, h, f, e; } Rocio;
static Rocio RO[16]; static int NRO;
static void salpica(float x, float y, float r, float h, float f, float e) { if (NRO < 16 && f > 0.01f && h > 0.2f) RO[NRO++] = (Rocio){x, y, r, h, f, e}; }
static float rocio(const Cuadro *q, V o, V d, float tm, float gx) {   // cuánto tapa, de 0 a 1
    float tr = 1; for (int i = 0; i < NRO; i++) { const Rocio *c = RO + i; const float R = c->r * 1.25f, a = d.x * d.x + d.y * d.y + 1e-9f, ox = o.x - c->x, oy = o.y - c->y, b = ox * d.x + oy * d.y, k = b * b - a * (ox * ox + oy * oy - R * R); if (k <= 0) continue;
        float t0 = fmaxf((-b - sqrtf(k)) / a, 0), t1 = fminf((-b + sqrtf(k)) / a, tm); if (fabsf(d.z) > 1e-5f) { float u = (q->nivel - o.z) / d.z, v = (q->nivel + c->h - o.z) / d.z; if (u > v) { float w = u; u = v; v = w; } t0 = fmaxf(t0, u); t1 = fminf(t1, v); } if (t0 >= t1) continue;
        const int N = 14; const float ds = (t1 - t0) / N, es = 1 / (0.16f * c->h + 0.6f); for (int j = 0; j < N; j++) { V p = mas(o, por(d, t0 + (j + gx) * ds)); const float r = sqrtf((p.x - c->x) * (p.x - c->x) + (p.y - c->y) * (p.y - c->y)) / c->r, z = (p.z - q->nivel) / c->h;
            float n = 0.60f * ruido3(p.x * es + i, p.y * es, p.z * es * 0.55f - 1.6f * c->e) + 0.28f * ruido3(p.x * es * 2.7f, p.y * es * 2.7f + i, p.z * es * 1.5f - 3.5f * c->e) + 0.12f * ruido3(p.x * es * 7, p.y * es * 7, p.z * es * 4 - 8 * c->e);
            const float g = paso(1.15f, 0.25f, r + 0.25f * z) * (1 - paso(0.25f, 1.0f, z)), de = paso(0.60f - 0.30f * g, 0.78f - 0.12f * g, n) * g; tr *= expf(-de * c->f * ds * 0.42f); } }
    return 1 - tr;
}
static void prepara(Cuadro *q) {
    luz_del_dia(q); if (HO && q->oz < 40) { C_HOR = mix3(C_HOR, por(PL_HOR, 0.95f), 0.8f); C_CIE = mix3(C_CIE, por(PL_CIE, 1.0f), 0.8f); } NCJ = NGP = NGE = NFO = NRO = 0; RN = 0.165f * q->radio; AR = 0.10f * q->hondo * q->remo; AW = 0.9f * TT * q->gira; if (!REF) REF = malloc((size_t)ANCHO * ALTO * sizeof(Trazo)); memset(REF, 0, (size_t)ANCHO * ALTO * sizeof(Trazo));
    TOR = mix3(v3(0.060f, 0.062f, 0.070f), v3(0.30f, 0.29f, 0.27f), paso(-0.10f, -0.40f, F_.z)); CENTRO_Z = eta(q, 0, 0, 0); punto("centro", v3(0, 0, CENTRO_Z)); punto("agua", v3(0, 0, q->nivel));
    if (q->torre > 0.5f && q->hunde < 60) plataforma(q);
    if (q->hierve > 0) { mancha(8, 0, 15 + 17 * q->hierve, q->hierve); salpica(9, 0, 9 + 9 * q->hierve, 3 + 11 * q->hierve * q->hierve, q->hierve, TT); salpica(-4, -3, 7 + 7 * q->hierve, 2 + 6 * q->hierve * q->hierve, q->hierve * 0.8f, TT + 3); }
    if (q->traga > -0.5f) for (int i = 0; i < 11; i++) {   // las once caen en espiral, una detrás de otra
        const float T = 1.05f + 0.205f * i, s = T - q->traga; if (s < -0.5f) continue; const float r = s > 0 ? 13 + 58 * powf(s, 0.86f) : 13 + 12 * s, th = 2.399f * i + 0.7f - 1.75f * logf(r / 13), x = r * cosf(th), y = r * sinf(th), cae = paso(0.42f, -0.30f, s);
        const float pen = q->hondo * 2 * (r / RN) / RN / powf(1 + r * r / (RN * RN), 2); const float f = th + 1.5708f + 0.42f + 0.9f * cae, z = eta(q, x, y, r) + 0.5f - 34 * fmaxf(0, -s) - 3 * cae; barcaza(v3(x, y, z), f, 0.35f * atanf(pen) + 0.95f * cae, 0.75f * atanf(pen) * (1 - cae), i, 1);
        char n[8]; snprintf(n, sizeof n, "b%d", i + 1); punto(n, v3(x, y, z)); if (cae > 0) mancha(x, y, 16 + 12 * cae, 0.8f * cae * (s < 0 ? paso(-0.5f, 0, s) : 1)); else mancha(x, y, 13, 0.25f);
    }
    if (q->corchos > -0.5f) for (int i = 0; i < 9; i++) {   // y nueve vuelven a salir: suben de golpe, se pasan y cabecean
        static const float P[9][3] = {{-12, 26, 0.35f}, {46, -34, 2.5f}, {-52, -20, 1.0f}, {20, 84, 2.9f}, {-66, 66, 0.1f}, {74, 40, 1.4f}, {2, -78, 0.5f}, {-34, 122, 2.2f}, {58, 128, 0.7f}}; const float T = 0.10f + 0.27f * i, s = q->corchos - T; if (s < -0.18f) continue;
        const float x = P[i][0], y = P[i][1], z = s < 0 ? -9 * (-s / 0.18f) : 5.2f * expf(-2.0f * s) * sinf(6.2f * s + 0.02f), c = (s < 0 ? -0.75f : -0.75f * expf(-1.9f * s) * cosf(5.0f * s)); barcaza(v3(x, y, z), P[i][2], c, 0.35f * expf(-1.6f * fmaxf(s, 0)) * sinf(7 * s), i, 1);
        char n[8]; snprintf(n, sizeof n, "c%d", i + 1); punto(n, v3(x, y, fmaxf(z, 0) + 4)); if (s > -0.16f) mancha(x, y, 24 + 26 * powf(fmaxf(s + 0.16f, 0), 0.5f), 1.1f * paso(-0.16f, 0.0f, s) * expf(-0.55f * fmaxf(s, 0))); if (s > 0) { if (s < 2.2f) { const float h = 15 * s * 2.2f * expf(-1.7f * s) + 1; salpica(x + 9 * cosf(P[i][2]), y + 9 * sinf(P[i][2]), 10 + 7 * s, h, 1.5f * expf(-1.5f * s), 0.8f * s + i); salpica(x - 11 * cosf(P[i][2]), y - 11 * sinf(P[i][2]), 9 + 6 * s, 0.7f * h, 1.3f * expf(-1.6f * s), 0.8f * s + i + 5); } }
    }
}
static V pinta(const Cuadro *q, V o, V d, const Toque *h, float pix) {   // una pieza de chapa o una persona
    V p = mas(o, por(d, h->t)), n = h->n, k; const float pie = pix * h->t; float bri = 0.04f;
    if (h->c) { const Caja *c = h->c; k = c->col; const V l = h->l; float u = l.x, v = fabsf(pe(n, c->x)) > 0.5f ? l.y : u; if (fabsf(pe(n, c->x)) > 0.5f) u = l.y; (void)v;
        float s = fbm(l.x * 0.35f + 7, l.y * 0.35f, l.z * 1.3f, 4), g = pie < 0.3f ? ruido3(l.x * 3, l.y * 3, l.z * 1.2f) : 0.5f; k = por(k, 0.62f + 0.55f * s + 0.25f * g); int cara = fabsf(pe(n, c->z)) > 0.5f;
        if (c->m == CHAPA && !cara && c->h.x > 8) { float f = fabsf(fmodf(u + 90, 3.0f) - 1.5f); k = por(k, 1 - 0.30f * (1 - paso(0.03f, 0.10f + pie, f))); k = mix3(k, v3(0.10f, 0.045f, 0.022f), 0.55f * paso(0.50f, 0.68f, fbm(u * 0.8f, l.z * 0.16f, 3, 4))); }   // las planchas y el óxido que chorrea
        if (c->m == CASETA && !cara) { float a = fmodf(u + 60, 2.3f) - 1.15f, b = l.z - 0.2f * c->h.z, f = (1 - paso(0.50f - pie, 0.50f + pie, fabsf(a))) * (1 - paso(0.42f - pie, 0.42f + pie, fabsf(b))); if (c->h.x > 1.6f || c->h.x < 1.4f) { k = mix3(k, v3(0.020f, 0.026f, 0.034f), f); bri = mezcla(bri, 0.12f, f); } }
        if (c->m == TUBOS) { float f = fmodf((cara ? l.y : l.z) + 40, 0.36f) / 0.18f - 1; k = por(k, 0.35f + 0.75f * sqrtf(fmaxf(0, 1 - f * f)) * (pie < 0.12f ? 1 : 0.9f)); }
        if (c->m == BODEGA) k = por(mix3(k, v3(0.10f, 0.085f, 0.060f), 0.55f), 0.45f);
        if (c->m == CUBIERTA) k = por(k, 0.75f + 0.35f * fbm(l.x * 0.5f, l.y * 0.5f, 2, 3));
    } else { static const V ROP[4] = {{0.070f, 0.110f, 0.190f}, {0.38f, 0.135f, 0.025f}, {0.090f, 0.100f, 0.110f}, {0.22f, 0.19f, 0.13f}}; const int w = G[h->quien].tela;
        k = h->mat == CASCO ? (w % 3 == 1 ? v3(0.62f, 0.44f, 0.05f) : v3(0.62f, 0.62f, 0.60f)) : h->mat == PIEL ? v3(0.36f, 0.20f, 0.125f) : h->mat == CHAQUETA || h->mat == ARNES ? ROP[w % 4] : h->mat == PANTALON ? v3(0.045f, 0.060f, 0.095f) : v3(0.030f, 0.028f, 0.026f); }
    const float nl = fmaxf(pe(n, SOL), 0), ci = 0.5f + 0.5f * n.z, ao = lim(0.45f + 0.10f * (p.z - q->nivel), 0.45f, 1); V a = mas(por(C_SOL, 0.32f * nl), por(mas(por(mas(C_CIE, C_HOR), 0.60f * ci), por(v3(0.10f, 0.095f, 0.07f), 1 - ci)), ao)); V c = mul(k, a);
    const V R = men(d, por(n, 2 * pe(d, n))); const float F = bri + (1 - bri) * powf(1 - fmaxf(0, -pe(d, n)), 5) * 0.4f; return mix3(c, cielo(v3(R.x, R.y, fmaxf(R.z, 0)), 0), F);
}
static V detras(const Cuadro *q, V o, V d, float pix, float *prof) {
    Toque h = {.t = 1e9f, .c = NULL, .quien = -1}; objetos(o, d, &h, 1); int barro; const float ta = al_agua(q, o, d, h.t, &barro); *prof = 1e9f; V c; float t;
    if (ta < 0) { if (h.t < 1e8f) { *prof = t = h.t; c = pinta(q, o, d, &h, pix); } else return horizonte(d); }
    else {
        *prof = t = ta; V p = mas(o, por(d, t)); const float r = sqrtf(p.x * p.x + p.y * p.y), pie = t * pix / fmaxf(0.06f, -d.z), or_ = q->costa * (1 + 0.10f * sinf(3 * atan2f(p.y, p.x) + 1) + 0.05f * (fbm(p.x / 90, p.y / 90, 3, 3) - 0.5f));
        const V L = mas(por(C_SOL, 0.30f * fmaxf(SOL.z, 0.12f)), por(mas(C_CIE, C_HOR), 0.62f));
        if (r > or_ && o.z > 40) c = mul(tierra(p.x, p.y, t * pix), por(L, 1.15f));
        else {
            const float e = fmaxf(0.35f, pie * 0.8f); int b1, b2; V n = v3(0, 0, 1); if (q->remo > 0 || q->nivel < -1.6f) { const float z = sup(q, p.x, p.y, &barro); n = uni(v3(-(sup(q, p.x + e, p.y, &b1) - z) / e, -(sup(q, p.x, p.y + e, &b2) - z) / e, 1)); }
            const V nm = n; V w = onda(p.x, p.y, pie, q->viento * (1 + 1.5f * q->remo * paso(q->radio, 30, r))); if (barro) w = por(v3(ruido3(p.x * 0.8f, p.y * 0.8f, 1) - 0.5f, ruido3(p.x * 0.8f, p.y * 0.8f, 7) - 0.5f, 0), 0.16f * (1 - lim(pie / 1.5f, 0, 1))); n = uni(v3(n.x - w.x, n.y - w.y, 1 * n.z));
            float co = fmaxf(0.02f, -pe(d, n)), F = 0.02f + 0.80f * powf(1 - co, 5); V R = men(d, por(n, 2 * pe(d, n))); if (R.z < 0.012f) R.z = 0.012f + 0.3f * (0.012f - R.z); R = uni(R);
            V rf; Toque g = {.t = 1e9f, .c = NULL, .quien = -1}; if (NGP) objetos(mas(p, v3(0, 0, 0.05f)), R, &g, 0); rf = g.c ? pinta(q, p, R, &g, pix) : horizonte(R);
            if (!g.c && q->torre > 0.5f) { float x, y, z; if (pantalla(p, &x, &y, &z)) { const float kk = ANCHO * 0.9f; int i = (int)(x + (w.x - w.y * 0.25f) * kk), j = (int)(y + w.y * kk * 0.55f); if (i >= 0 && j >= 0 && i < ANCHO && j < ALTO) { const Trazo *s = REF + (long)j * ANCHO + i; if (s->a > 0) rf = mix3(rf, s->c, s->a * 0.85f); } } }
            const float tb = fmaxf(q->turbia, 0); V agua0 = mix3(v3(0.020f, 0.026f, 0.017f), v3(0.105f, 0.066f, 0.034f), tb), cu = barro ? por(mix3(v3(0.085f, 0.056f, 0.034f), v3(0.150f, 0.105f, 0.066f), fbm(p.x / 22, p.y / 22, 2, 4)), 0.75f + 0.5f * ruido3(p.x / 2.5f, p.y / 2.5f, 4)) : agua0;
            const float lu = 0.72f + 0.28f * lim(pe(nm, SOL) / fmaxf(SOL.z, 0.15f), 0, 1.6f); c = mas(por(mul(cu, L), lu * (1 - F)), por(rf, F * (barro ? 0.55f : 1))); { V H = uni(men(SOL, d)); float s = fmaxf(0, pe(H, n)); c = mas(c, por(C_SOL, 0.05f * (1 - GR) * powf(s, 220) * (barro ? 0.5f : 1))); }
            float es = 0; if (q->remo > 0 && !barro) { float gr, th = atan2f(p.y, p.x), f = vetas(r, th, &gr), dn = 0.10f + 0.30f * expf(-powf((r - 1.2f * RN) / (1.1f * RN), 2)) + 0.16f * paso(q->radio * 1.5f, q->radio * 0.35f, r); es = paso(0.66f - dn * 0.62f, 0.80f - dn * 0.42f, f) * paso(q->radio * 1.7f, q->radio * 0.8f, r + 40 * (gr - 0.5f)) * q->remo * (0.35f + 0.65f * gr); }
            for (int i = 0; i < NFO; i++) { float a = p.x - FOX[i], b = p.y - FOY[i], s = sqrtf(a * a + b * b) / FOR_[i]; if (s < 1.3f) { float f = fbm(p.x / 2.6f + 0.4f * TT, p.y / 2.6f, TT * 0.7f, 4), g2 = paso(1.25f, 0.35f, s) * FOA[i]; es = fmaxf(es, paso(0.72f - 0.55f * g2, 0.86f - 0.42f * g2, f) * lim(g2 * 1.5f, 0, 1)); } }
            if (es > 0) c = mix3(c, por(mul(v3(0.70f, 0.69f, 0.64f), L), 0.85f * lu), lim(es, 0, 0.92f));
            if (q->remo > 0) { const float ho = (q->nivel - p.z) / q->hondo; c = por(c, 1 - 0.80f * paso(0.35f, 0.98f, ho)); }   // hacia el centro, casi negro
            if (NGP && q->torre > 0.5f && q->hunde < 3 && fabsf(p.x) < 30 && fabsf(p.y) < 12) c = por(c, 0.70f + 0.30f * paso(0, 3.5f, fmaxf(fabsf(p.x) - 26, fabsf(p.y) - 8.5f)));
        }
    }
    return mix3(c, HO && o.z < 40 ? por(PL_HOR, 0.55f) : horizonte(uni(v3(d.x, d.y, 0.02f))), 1 - expf(-t / (o.z > 40 ? 5200.0f : 4200.0f)));
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    V c = detras(q, o, d, pix, prof); if (!NRO) return c; const float a = rocio(q, o, d, fminf(*prof, 5000), azar((int)(d.x * 1e5f), (int)(d.y * 1e5f), (int)(d.z * 1e5f)));
    return a > 0 ? mix3(c, mul(v3(0.74f, 0.74f, 0.71f), mas(por(C_SOL, 0.22f), por(mas(C_CIE, C_HOR), 0.62f))), a) : c;
}
static void inicia(void) {
    for (int i = 0; i < 256; i++) { float v = i / 255.0f; LIN8[i] = v < 0.04045f ? v / 12.92f : powf((v + 0.055f) / 1.055f, 2.4f); }
    const char *c = getenv("MAQUETA_DATOS"); if (!c) return; char r[600]; snprintf(r, sizeof r, "%s/horizonte.ppm", c); FILE *f = fopen(r, "rb"); if (!f) return; int m;
    if (fscanf(f, "P6 %d %d %d", &HW, &HH, &m) == 3) { fgetc(f); HO = malloc((size_t)HW * HH * 3); if (fread(HO, 3, (size_t)HW * HH, f) != (size_t)HW * HH) HO = NULL; }
    if (HO) for (int k = 0; k < 2; k++) { const int a = k ? 0 : HH / 2 - 280, b = k ? 240 : HH / 2 - 130; double s[3] = {0, 0, 0}; for (int j = a; j < b; j++) for (int i = 0; i < HW; i++) for (int e = 0; e < 3; e++) s[e] += LIN8[HO[3 * ((long)j * HW + i) + e]]; const float n = 1.0f / ((float)(b - a) * HW); V v = v3(s[0] * n, s[1] * n, s[2] * n); if (k) PL_CIE = v; else PL_HOR = v; }
    fclose(f);
}
