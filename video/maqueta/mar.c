// El mar en corte: arriba, la superficie con su barco; abajo, lo que hay hasta el fondo, todo a escala. Con el barco de buceo, la campana, los cables, la
// estructura y los dos buzos (Chris Lemons, corto 43), o con un velero de nueve metros y un pecio en el fondo (Juan Manuel Ballestero, corto 44).
// Metros: x, a lo largo del barco; y, hacia dentro (el corte del agua va en y = −12; de ahí hacia la cámara no hay agua); z, arriba (0, la superficie).
#define CAMPOS(X) \
    X(ox, 0) X(oy, -95) X(oz, -4) X(cx, 0) X(cy, 0) X(cz, -4) X(fov, 36) X(giro, 0) X(expo, 1) \
    X(nave, 1)      /* 1: el barco de buceo, de 107 m; 2: un velero de 9 m; 0: nada */ \
    X(nx, 0)        /* cuánto se ha ido, en metros */ \
    X(ola, 2.2) X(lluvia, 1) \
    X(dia, 0)       /* 0, noche; 1, pleno día */ \
    X(camp, 1) X(bx, -5) X(bz, -78)   /* la campana de buceo */ \
    X(luces, 1)     /* las de la campana y las de los cascos */ \
    X(estr, 1) X(fondo, 91) \
    X(chris, 1)     /* 1: trabaja de rodillas; 2: el cable tira de él y se agarra; 3: acurrucado; 0: no está */ \
    X(dave, 1)      /* 1: a su lado; 2: se lo lleva la campana; 0: no está */ \
    X(tenso, 0)     /* 0-1: el cable, de flojo a tirante */ \
    X(p1, -1) X(p2, -1) X(p3, -1)   /* 0-1: por dónde va cada pulso de luz por el cable (aire, luz y calor) */ \
    X(pecio, 0)     /* 1: un barco hundido en el fondo */ \
    X(foco, 0)      /* una lámpara junto a la cámara */ \
    X(obra, 1)      /* una luz de trabajo sobre la estructura, fuera de cuadro */ \
    X(motas, 1)
#include "base.h"

typedef struct { V p, c, d; float cono, r; } Luz;   // r: hasta dónde llega; cono: el coseno de su borde (−1, en todas direcciones; −2, además no enciende el agua)
static Luz LU[14]; static int NL;
static Cuerpo G[2]; static int NGE; static V CASC[2], MIRA[2], BOT[2][2]; static float CAB_, SEN_, HZ; static V CA, CB, CAMPANA; static float COMBA;
static const V YK = {0, 1, 0};
static inline float olah(float x, float y, float t, float a) {
    float s = 0.50f * sinf(0.085f * x + 1.05f * t + 0.03f * y) + 0.28f * sinf(0.19f * x - 1.45f * t + 0.11f * y + 1) + 0.14f * sinf(0.43f * x + 2.2f * t + 0.3f * y + 2) + 0.08f * sinf(0.93f * x - 3.1f * t + 0.7f * y);
    return a * (s + 0.16f * (1 - fabsf(s)) - 0.08f);
}
static inline float caja(V p, float x0, float x1, float y0, float y1, float z0, float z1) {
    float a = fabsf(p.x - 0.5f * (x0 + x1)) - 0.5f * (x1 - x0), b = fabsf(p.y - 0.5f * (y0 + y1)) - 0.5f * (y1 - y0), c = fabsf(p.z - 0.5f * (z0 + z1)) - 0.5f * (z1 - z0), i = fmaxf(a, fmaxf(b, c));
    if (i <= 0) return i; a = fmaxf(a, 0); b = fmaxf(b, 0); c = fmaxf(c, 0); return sqrtf(a * a + b * b + c * c);
}
enum { AGUA, CASCO_B, QUILLA, BLANCO, NARANJA, ACERO, CUBIERTA, FONDO, TUBO, REJA, CAMPA, BUZO, YELMO, BOTELLA, OXIDO, VELA, VISOR, CARNE };
#define MENOR(e, k) { float _e = (e); if (_e < d) { d = _e; *m = (k); } }

static float nave1(V p, int *m) {   // el barco de buceo: 107 m, la proa a la derecha
    float c = caja(p, -56, 62, -11, 11, -7.5f, 40); if (c > 4) return c; float d = 1e9f, fl = lim((p.z + 3) / 9, 0, 1), fr = paso(18, 54, p.x), b = 9.2f * (1 - powf(fr, 2.2f) * (1 - 0.40f * fl));
    float cas = fmaxf(fmaxf(fabsf(p.y) - b, p.z - 4.6f - 2.6f * paso(14, 20, p.x)), fmaxf(-(p.z + 6.6f - 3.2f * paso(40, 54, p.x) - 4.2f * paso(-40, -53, p.x)), fmaxf(p.x - 47 - 7 * fl, -53 - p.x))) * 0.8f; MENOR(cas, p.z < 0.6f ? QUILLA : CASCO_B)
    MENOR(caja(p, 17, 44, -8, 8, 7, 16.5f), BLANCO) MENOR(caja(p, 23, 41, -9.4f, 9.4f, 16.5f, 20), BLANCO) MENOR(caja(p, 8, 14, -6, 6, 4.6f, 15), BLANCO) MENOR(caja(p, 9.5f, 12.5f, -2.5f, 2.5f, 15, 20), CASCO_B)   // la cubierta de los camarotes, el puente y la chimenea
    if (p.x > 40) { V q = men(p, v3(52, 0, 21)); MENOR(fmaxf(hypotf(q.x, q.y) - 10.5f, fabsf(q.z) - 0.35f), CUBIERTA) MENOR(cap(p, v3(46, -5, 7), v3(50, -6, 21), 0.35f, 0.35f), ACERO) MENOR(cap(p, v3(46, 5, 7), v3(50, 6, 21), 0.35f, 0.35f), ACERO) }
    MENOR(cap(p, v3(31, 0, 20), v3(31, 0, 32), 0.45f, 0.15f), ACERO) MENOR(cap(p, v3(27.5f, 0, 28), v3(34.5f, 0, 28), 0.14f, 0.14f), ACERO)
    MENOR(cap(p, v3(20.5f, -9.3f, 11), v3(27, -9.3f, 11), 1.3f, 1.3f), NARANJA)   // un bote salvavidas
    if (p.x < 6) {
        MENOR(cap(p, v3(-30, 4, 4), v3(-30, 4, 16), 1.5f, 1.2f), BLANCO) MENOR(cap(p, v3(-30, 4, 16), v3(-6, 0, 30), 0.85f, 0.55f), BLANCO) MENOR(cap(p, v3(-6, 0, 30), v3(3, -2, 21), 0.5f, 0.35f), BLANCO)   // la grúa
        for (int i = -1; i < 2; i += 2) for (int j = -1; j < 2; j += 2) MENOR(cap(p, v3(-10 + 3.4f * i, 3.2f * j, 4), v3(-10 + 2.6f * i, 2.6f * j, 17), 0.32f, 0.28f), ACERO)   // la torre por donde baja la campana
        MENOR(caja(p, -13.4f, -6.6f, -3.4f, 3.4f, 16.6f, 18), ACERO) MENOR(caja(p, -47, -38, -6, 5, 4.6f, 7.6f), BLANCO) MENOR(caja(p, -26, -17, -8, -2, 4.6f, 7.2f), NARANJA)
    }
    return d;
}
static float nave2(V p, int *m) {   // un velero de 9 m: casco, quilla, timón, palo y dos velas
    float c = lar(men(p, v3(0, 0, 4))) - 9.5f; if (c > 2) return c; float d = 1e9f, u = p.x / 4.45f, b = 1.45f * sqrtf(fmaxf(0, 1 - u * u * (u > 0 ? 1 : 0.55f))) , fo = 0.62f * (1 - u * u);
    float z = p.z, cz = fmaxf(-(z + fo * sqrtf(fmaxf(0.02f, 1 - lim(p.y * p.y / (b * b + 0.01f), 0, 1)))), z - 0.95f - 0.12f * u * u), cas = fmaxf(fmaxf(fabsf(p.y) - b * lim(0.72f + 0.3f * (z + 0.4f), 0.2f, 1), cz), fabsf(p.x) - 4.45f) * 0.55f;
    MENOR(cas, z < 0.10f ? QUILLA : BLANCO) MENOR(caja(p, -1.1f, 1.9f, -0.75f, 0.75f, 0.9f, 1.45f) - 0.08f, BLANCO) MENOR(fmaxf(caja(p, -0.8f + 0.25f * z, 0.75f + 0.15f * z, -0.07f, 0.07f, -1.62f, -0.4f), -9) - 0.03f, QUILLA) MENOR(caja(p, -4.3f, -3.8f, -0.04f, 0.04f, -1.0f, 0.3f), QUILLA)
    MENOR(cap(p, v3(0.7f, 0, 0.9f), v3(0.7f, 0, 11.6f), 0.075f, 0.05f), ACERO) MENOR(cap(p, v3(0.7f, 0, 1.9f), v3(-3.0f, -0.35f, 1.8f), 0.05f, 0.05f), ACERO)
    if (p.x < -2 && z < 3) { MENOR(cap(p, v3(-3.25f, -0.15f, 1.02f), v3(-3.12f, -0.15f, 1.52f), 0.22f, 0.17f), CASCO_B) MENOR(cap(p, v3(-3.10f, -0.36f, 1.45f), v3(-3.52f, -0.30f, 1.20f), 0.075f, 0.06f), CASCO_B) MENOR(lar(men(p, v3(-3.05f, -0.15f, 1.86f))) - 0.135f, CARNE) MENOR(lar(men(p, v3(-3.09f, -0.15f, 1.90f))) - 0.138f, BOTELLA) MENOR(cap(p, v3(-3.45f, -0.3f, 1.18f), v3(-4.1f, 0, 0.95f), 0.035f, 0.035f), OXIDO) }   // él, a la caña
    float k = lim((z - 2.0f) / 9.3f, 0, 1), an = 3.55f * (1 - k), x = 0.6f - p.x, s = an > 0.01f ? lim(x / an, 0, 1) : 0, y = -0.35f * (1 - k) * s - 0.55f * s * (1 - s) * (1 - 0.6f * k);   // la mayor, con su barriga
    MENOR(fmaxf(fmaxf(fabsf(p.y - y) - 0.02f, fmaxf(-x, x - an)), fmaxf(2.0f - z, z - 11.3f)) * 0.6f, VELA)
    k = lim((z - 1.2f) / 8.8f, 0, 1); float x0 = mezcla(4.2f, 0.85f, k), x1 = mezcla(0.4f, 0.85f, k); s = lim((x0 - p.x) / (x0 - x1 + 0.01f), 0, 1); y = -0.75f * s * (1 - 0.5f * s) * (1 - 0.7f * k);
    MENOR(fmaxf(fmaxf(fabsf(p.y - y) - 0.02f, fmaxf(p.x - x0, x1 - p.x)), fmaxf(1.2f - z, z - 10.0f)) * 0.6f, VELA)
    return d;
}
static float hundido(V p, int *m) {   // un pesquero de 38 m, vencido hacia la cámara y medio enterrado
    float c = lar(p) - 24; if (c > 4) return c; float a = 0.42f, ca = cosf(a), sa = sinf(a); V q = v3(p.x * 0.995f + 0.10f * p.z, p.y * ca + p.z * sa, -p.y * sa + p.z * ca - 0.10f * p.x * 0.6f); q.z += 0.6f; float d = 1e9f;
    float r = 0.22f * (fbm(q.x * 0.9f, q.y * 0.9f, q.z * 1.4f, 3) - 0.5f), fr = paso(6, 19, q.x), b = 4.2f * (1 - powf(fr, 2.0f) * (1 - 0.35f * lim((q.z + 1) / 5, 0, 1))) * (1 - 0.25f * paso(-14, -19, q.x));
    float cas = fmaxf(fmaxf(fabsf(q.y) - b, q.z - 3.0f - 2.2f * paso(7, 18, q.x)), fmaxf(-(q.z + 3.4f), fmaxf(q.x - 17 - 0.5f * q.z, -19 - q.x))), hu = fmaxf(fmaxf(fabsf(q.y) - b + 0.35f, -(q.z - 1.6f)), fabsf(q.x + 3) - 7);   // la cubierta, hundida por el incendio
    cas = fmaxf(cas, -hu); cas = fmaxf(cas, -(lar(men(q, v3(3.5f, -4.2f, 0.4f))) - 1.7f + 0.5f * r * 4)); MENOR((cas + r) * 0.7f, OXIDO)   // y un boquete en el costado
    MENOR((caja(q, -17, -10.5f, -3.0f, 3.0f, 2.6f, 8.2f) + r) * 0.7f, OXIDO) MENOR(cap(q, v3(8, 0, 3), v3(9.5f, 0.5f, 13), 0.28f, 0.16f), OXIDO) MENOR(cap(q, v3(-13, 0, 8), v3(-14.5f, 0.3f, 13), 0.22f, 0.12f), OXIDO) MENOR(cap(q, v3(9.2f, 0.4f, 10.6f), v3(1.5f, -2.5f, 5.2f), 0.16f, 0.12f), OXIDO)
    return d;
}
static float estructura(V p, int *m) {   // el colector del fondo, 13 x 6,4 x 4,6 m: marco, diagonales, rejilla y tubos
    float c = caja(p, -7, 7, -3.6f, 3.6f, -0.5f, 5.4f); if (c > 2) return c; float d = 1e9f, x = fabsf(p.x), y = fabsf(p.y); V q = v3(x, y, p.z);
    MENOR(cap(q, v3(6.4f, 3.1f, -0.4f), v3(6.4f, 3.1f, 4.6f), 0.20f, 0.20f), TUBO) MENOR(cap(q, v3(2.2f, 3.1f, -0.4f), v3(2.2f, 3.1f, 4.6f), 0.17f, 0.17f), TUBO)
    MENOR(cap(q, v3(0, 3.1f, 4.6f), v3(6.4f, 3.1f, 4.6f), 0.20f, 0.20f), TUBO) MENOR(cap(q, v3(0, 3.1f, 1.2f), v3(6.4f, 3.1f, 1.2f), 0.15f, 0.15f), TUBO) MENOR(cap(q, v3(6.4f, 0, 4.6f), v3(6.4f, 3.1f, 4.6f), 0.18f, 0.18f), TUBO) MENOR(cap(q, v3(2.2f, 0, 4.6f), v3(2.2f, 3.1f, 4.6f), 0.15f, 0.15f), TUBO)
    MENOR(cap(q, v3(2.2f, 3.1f, 1.2f), v3(6.4f, 3.1f, 4.6f), 0.11f, 0.11f), TUBO) MENOR(cap(q, v3(0, 1.2f, 2.2f), v3(6.0f, 1.2f, 2.2f), 0.42f, 0.42f), REJA) MENOR(cap(q, v3(4.2f, 1.2f, -0.4f), v3(4.2f, 1.2f, 3.4f), 0.30f, 0.30f), REJA)
    MENOR(fmaxf(caja(p, -6.2f, 6.2f, -3.0f, 3.0f, 4.46f, 4.60f), -fminf(fabsf(fabsf(fmodf(x, 0.7f)) - 0.35f) - 0.0f, fabsf(fabsf(fmodf(y, 0.7f)) - 0.35f)) + 0.05f) * 0.7f, REJA)
    return d;
}
static float campana_(V p, int *m) {   // la campana: un cilindro redondeado, su jaula y el cuello por donde se sale
    float c = lar(p) - 3.6f; if (c > 1.5f) return c; float d = 1e9f, r = hypotf(p.x, p.y); MENOR(cap(p, v3(0, 0, -0.45f), v3(0, 0, 0.65f), 1.18f, 1.18f), CAMPA) MENOR(fmaxf(r - 0.48f, fabsf(p.z + 1.75f) - 0.55f), CAMPA)
    float an = atan2f(p.y, p.x), k = roundf(an / 1.5708f) * 1.5708f; V q = v3(p.x * cosf(k) + p.y * sinf(k), -p.x * sinf(k) + p.y * cosf(k), p.z); MENOR(cap(q, v3(1.55f, 0, -2.35f), v3(1.55f, 0, 1.55f), 0.085f, 0.085f), NARANJA)
    for (int i = -1; i < 2; i++) MENOR(hypotf(r - 1.55f, p.z - 0.25f - 1.55f * i + (i < 0 ? 0.75f : 0) - (i > 0 ? 0.25f : 0)) - 0.075f, NARANJA)
    for (int i = 0; i < 4; i++) { float a = 0.7854f + 1.5708f * i; MENOR(cap(p, v3(1.42f * cosf(a), 1.42f * sinf(a), -1.3f), v3(1.42f * cosf(a), 1.42f * sinf(a), 0.9f), 0.20f, 0.20f), BLANCO) }   // las botellas de gas
    return d;
}
static float buzos(V p, int *m) {
    int c, k; float d = 1e9f; if (!NGE) return d; for (int i = 0; i < NGE; i++) { float e = lar(men(p, G[i].cen)) - G[i].r - 0.35f; if (e > 0.5f) { if (e < d) d = e; continue; }
        float f = persona(p, G + i, &k) - 0.028f; if (f < d) { d = f; V q = men(p, G[i].pel); float h = pe(q, G[i].eje) / G[i].alto, x = fabsf(pe(q, G[i].lado)); *m = k == GUANTE || k == BOTA || (k == CHAQUETA && h > 0.12f && h < 0.95f && x < 0.165f) || fminf(lar(men(p, G[i].ri)), lar(men(p, G[i].rd))) < 0.105f ? BOTELLA : BUZO; } f = lar(men(p, CASC[i])) - 0.195f; if (f < d) { d = f; V q = uni(men(p, CASC[i])); *m = pe(q, MIRA[i]) > 0.62f ? VISOR : YELMO; } f = cap(p, BOT[i][0], BOT[i][1], 0.095f, 0.095f); if (f < d) { d = f; *m = BOTELLA; } } (void)c;
    return d;
}
static const Cuadro *Q;
static inline V aNave(V p) { V q = v3(p.x - Q->nx, p.y, p.z - HZ); return v3(q.x * CAB_ + q.z * SEN_, q.y, -q.x * SEN_ + q.z * CAB_); }
static inline float suelo_(V p) { float a = p.z + Q->fondo; return a > 1.5f ? a - 0.35f : a - 0.5f * (fbm(p.x * 0.16f, p.y * 0.16f, 3, 3) - 0.5f) - 0.10f * (fbm(p.x * 1.3f, p.y * 1.3f, 8, 2) - 0.5f); }
static float mapa(V p, int *m) {
    float d = 1e9f, e; int k = 0; *m = FONDO; e = suelo_(p) * 0.85f; if (e < d) d = e;
    if (Q->nave == 1) { e = nave1(aNave(p), &k); if (e < d) { d = e; *m = k; } } else if (Q->nave == 2) { e = nave2(aNave(p), &k); if (e < d) { d = e; *m = k; } }
    if (Q->camp > 0) { e = campana_(men(p, CAMPANA), &k); if (e < d) { d = e; *m = k; } }
    if (Q->estr > 0) { e = estructura(v3(p.x, p.y, p.z + Q->fondo), &k); if (e < d) { d = e; *m = k; } }
    if (Q->pecio > 0) { e = hundido(v3(p.x - 1, p.y - 6, p.z + Q->fondo - 1.8f), &k); if (e < d) { d = e; *m = k; } }
    e = buzos(p, &k); if (e < d) { d = e; *m = k; } return d;
}
static float libre(V p) { int m; return mapa(p, &m) * 0.92f; }
static void pon(V p, V c, V d, float cono, float r) { if (NL < 14) { Luz l = {p, c, uni(d), cono, r}; LU[NL++] = l; } }
static V luz(V p, V n) {   // lo que llega a p de todas las lámparas (n nula: sin contar la inclinación)
    V s = v3(0, 0, 0); int hay = pe(n, n) > 0.5f;
    for (int i = 0; i < NL; i++) { V v = men(LU[i].p, p); float r2 = pe(v, v) + 0.05f, r = sqrtf(r2); if (r > LU[i].r) continue; v = por(v, 1 / r); float k = hay ? fmaxf(0, 0.12f + 0.88f * pe(v, n)) : 0.6f; if (LU[i].cono > -1) k *= 0.05f + 0.95f * paso(LU[i].cono, LU[i].cono + 0.16f, -pe(v, LU[i].d)); s = mas(s, por(LU[i].c, k / r2 * expf(-r * 0.06f) * paso(LU[i].r, LU[i].r * 0.6f, r))); }
    return s;
}
static V ambiente(float z) { float h = fmaxf(0, -z); return mas(mas(por(v3(0.020f, 0.066f, 0.098f), expf(-h / 34)), v3(0.0030f, 0.0120f, 0.0205f)), por(v3(0.10f * expf(-h / 6), 0.42f * expf(-h / 16), 0.60f * expf(-h / 26)), Q->dia)); }
static V brillo_agua(V o, V d, float t0, float t) {   // el agua que se enciende alrededor de cada lámpara, a lo largo del rayo
    V s = v3(0, 0, 0);
    for (int i = 0; i < NL; i++) {
        if (LU[i].cono < -1.5f || (LU[i].p.z > 1) != (o.z + d.z * t0 > -0.5f)) continue;   // las del barco encienden la lluvia, no el agua
        V v = men(LU[i].p, o); float s0 = pe(v, d), h = sqrtf(fmaxf(1e-4f, pe(v, v) - s0 * s0)) + 0.06f; if (h > LU[i].r * 0.8f || s0 < t0 - LU[i].r) continue; float a;
        if (LU[i].cono <= -1) a = (atanf((t - s0) / h) + atanf((s0 - t0) / h)) / h * expf(-0.16f * h) * 0.30f;
        else { a = 0; float L0 = fmaxf(t0, s0 - 9), L1 = fminf(t, s0 + 9); if (L1 > L0) { for (int k = 0; k < 14; k++) { float u = L0 + (L1 - L0) * (k + 0.5f) / 14; V q = men(mas(o, por(d, u)), LU[i].p); float r2 = pe(q, q) + 0.10f, r = sqrtf(r2); a += paso(LU[i].cono, LU[i].cono + 0.10f, pe(q, LU[i].d) / r) / r2 * expf(-0.13f * r); } a *= (L1 - L0) / 14 * 0.42f; } a += (atanf((t - s0) / h) + atanf((s0 - t0) / h)) / h * expf(-0.8f * h) * 0.10f; }
        s = mas(s, por(LU[i].c, a * 0.085f * paso(LU[i].r * 0.8f, LU[i].r * 0.4f, h)));
    }
    return s;
}
static V cordon(float s) { V p = mix3(CA, CB, s); float a = 4 * s * (1 - s); return mas(p, v3(COMBA * 0.10f * sinf(s * 9 + 0.8f * Q->t) * a, -0.5f * COMBA * 0.35f * a, -COMBA * a * (0.75f + 0.25f * sinf(s * 6.28f)))); }
static void hilo(V a, V b, float ancho, float px, V c) { V g = luz(mix3(a, b, 0.5f), v3(0, 0, 0)), am = ambiente(0.5f * (a.z + b.z)); tramo(a, b, ancho, px, mul(c, mas(por(am, 4.6f), por(g, 0.9f))), 0, 0); }
static void buzo(int quien, int pose, V b, float mira) {   // b: dónde apoya; mira: +1, hacia la derecha
    Cuerpo *c = G + NGE; memset(c, 0, sizeof *c); const float s = mira; float t = Q->t;
    #define B(x, y_, z_) mas(b, v3((x) * s, (y_), (z_)))
    c->lado = por(YK, s); c->arr = v3(0.15f * s, 0, 1);
    if (pose == 1) {   // de rodillas, trabajando con las dos manos
        float m = 0.05f * sinf(t * 5 + quien * 2); c->pel = B(-0.12f, 0, 0.52f); c->pec = B(0.16f, 0, 0.92f); c->cab = B(0.34f, 0, 1.16f); c->ri = B(0.20f, 0.13f, 0.10f); c->rd = B(0.24f, -0.13f, 0.12f); c->ti = B(-0.24f, 0.13f, 0.07f); c->td = B(-0.22f, -0.13f, 0.07f); c->pi = B(-0.42f, 0.13f, 0.06f); c->pd = B(-0.40f, -0.13f, 0.06f);
        c->ci = B(0.40f + m, 0.2f, 0.70f); c->mi = B(0.62f + m, 0.10f, 0.58f); c->cd = B(0.38f + m, -0.2f, 0.68f); c->md = B(0.60f + m, -0.10f, 0.52f); c->arr = v3(-0.30f * s, 0, 1);
    } else if (pose == 2) {   // el cable tira de él hacia la derecha: agarrado, con el cuerpo en el aire
        float m = 0.03f * sinf(t * 23) + 0.02f * sinf(t * 37); c->mi = B(-0.95f, 0.16f, 0.10f); c->md = B(-0.90f, -0.16f, 0.12f); c->cab = B(-0.30f, m, 0.50f); c->pec = B(-0.10f, m, 0.42f); c->pel = B(0.42f, m, 0.62f); c->ci = B(-0.55f, 0.24f, 0.26f); c->cd = B(-0.52f, -0.24f, 0.28f);
        c->ri = B(0.86f, 0.12f, 0.78f + m); c->rd = B(0.84f, -0.12f, 0.70f - m); c->ti = B(1.26f, 0.12f, 0.92f + 2 * m); c->td = B(1.25f, -0.13f, 0.80f - 2 * m); c->pi = B(1.44f, 0.14f, 0.98f + 2 * m); c->pd = B(1.43f, -0.15f, 0.84f - 2 * m); c->arr = v3(-1 * s, 0, 0.25f);
    } else if (pose == 3) {   // acurrucado de lado, las rodillas contra el pecho, de cara a la cámara
        c->pel = B(0.36f, 0.05f, 0.20f); c->pec = B(-0.12f, 0.02f, 0.21f); c->cab = B(-0.40f, -0.06f, 0.22f); c->ri = B(0.10f, -0.42f, 0.27f); c->rd = B(0.08f, -0.40f, 0.12f); c->ti = B(0.46f, -0.44f, 0.18f); c->td = B(0.45f, -0.42f, 0.08f); c->pi = B(0.55f, -0.56f, 0.16f); c->pd = B(0.54f, -0.54f, 0.07f);
        c->ci = B(-0.06f, -0.30f, 0.32f); c->mi = B(0.18f, -0.44f, 0.36f); c->cd = B(-0.04f, -0.30f, 0.10f); c->md = B(0.18f, -0.42f, 0.10f); c->lado = v3(0, 0, 1); c->arr = v3(-1 * s, -0.35f, 0.05f);
    } else {   // en el agua, arrastrado hacia atrás por su cable
        float m = 0.10f * sinf(t * 3 + 1); c->cab = B(0.10f, 0, 0.45f); c->pec = B(0, 0, 0.16f); c->pel = B(-0.22f, 0, -0.32f); c->mi = B(-0.62f, 0.22f, 0.10f + m); c->md = B(-0.58f, -0.26f, 0.02f - m); c->ci = B(-0.32f, 0.26f, 0.06f); c->cd = B(-0.30f, -0.28f, 0.02f); c->ri = B(-0.42f, 0.12f, -0.70f + m); c->rd = B(-0.46f, -0.12f, -0.62f - m); c->ti = B(-0.78f, 0.12f, -0.98f + m); c->td = B(-0.82f, -0.13f, -0.86f - m); c->pi = B(-0.95f, 0.13f, -1.05f + m); c->pd = B(-0.98f, -0.14f, -0.92f - m); c->arr = v3(0.3f * s, 0, 1);
    }
    c->ropa = 2; ajusta(c); V u = c->arr, f = uni(men(c->fre, por(u, pe(c->fre, u)))); if (pose == 3) f = uni(v3(0.1f * s, -1, 0.1f)); MIRA[NGE] = f; CASC[NGE] = mas(c->cab, por(u, 0.015f));   // (c->fre no se toca: es un eje del tronco)
    BOT[NGE][0] = mas(mas(c->pec, por(c->fre, -0.21f)), por(c->eje, 0.06f)); BOT[NGE][1] = mas(mas(c->pel, por(c->fre, -0.20f)), por(c->eje, 0.08f)); NGE++;
    V l = mas(CASC[NGE - 1], mas(por(u, 0.17f), por(f, 0.10f))); float k = Q->luces; if (k > 0 && pose != 3) { pon(l, por(v3(0.95f, 1.0f, 1.0f), 1.9f * k), pose == 2 ? v3(-0.75f, -0.15f, -0.45f) : mas(f, v3(0, 0, -0.35f)), 0.80f, 9); halo(l, por(v3(0.9f, 1.0f, 1.0f), 0.55f * k), 0.10f, 2.2f); }
}
static void prepara(Cuadro *q) {
    Q = q; NL = NGE = 0; const float F = -q->fondo, techo = F + 4.6f, a = 0.016f * (q->ola / 2.2f) * (q->nave == 2 ? 5.0f : 1) * sinf(0.62f * q->t + 0.5f); CAB_ = cosf(a); SEN_ = sinf(a); HZ = q->nave == 2 ? olah(q->nx, 0, q->t, q->ola) - 0.05f : 0.35f * olah(q->nx, 0, q->t, q->ola); CAMPANA = v3(q->bx, 0, q->bz);
    if (q->nave == 1) { V N = v3(q->nx, 0, HZ), w = v3(1.0f, 0.80f, 0.52f); pon(mas(N, v3(5, -13, 15)), por(w, 60), v3(0, 0, 0), -1, 40); pon(mas(N, v3(-22, -13, 14)), por(w, 60), v3(0, 0, 0), -1, 40); pon(mas(N, v3(-46, -13, 13)), por(w, 44), v3(0, 0, 0), -1, 36); pon(mas(N, v3(34, -14, 24)), por(w, 60), v3(0, 0, 0), -1, 40); pon(mas(N, v3(-10, -9, -8)), por(v3(0.45f, 0.85f, 1.0f), 13), v3(0, 0, 0), -1, 24);
        const V F2[6] = {{5, -11, 15}, {-22, -11, 14}, {-46, -11, 13}, {34, -12, 24}, {-10, -4, 18}, {31, 0, 32}}; for (int i = 0; i < 6; i++) halo(mas(N, F2[i]), por(i == 5 ? v3(1.0f, 0.25f, 0.15f) : w, 0.9f), 0.7f, 3); }
    if (q->camp > 0) {
        for (int i = -1; i < 2; i += 2) { V l = mas(CAMPANA, v3(1.45f * i, -0.9f, -1.15f)); pon(l, por(v3(0.86f, 0.97f, 1.0f), 34 * q->luces), v3(0.26f * i, -0.10f, -1), 0.80f, 26); halo(l, por(v3(0.85f, 0.97f, 1.0f), 1.1f * q->luces), 0.22f, 3.5f); }
        if (q->nave == 1) { V c = v3(0.5f, 0.52f, 0.55f); for (int i = -1; i < 2; i++) { V p0 = mas(CAMPANA, v3(1.5f * i, 0, i ? 1.8f : 1.9f)), p1 = v3(q->nx - 10 + 1.5f * i, 0, -5.5f); for (int k = 0; k < 24; k++) hilo(mix3(p0, p1, k / 24.0f), mix3(p0, p1, (k + 1) / 24.0f), i ? 0.05f : 0.09f, i ? 1.3f : 2.2f, c); } punto("cuerda", v3(0.5f * (q->nx - 10 + q->bx), 0, 0.5f * q->bz)); }
        punto("campana", CAMPANA);
    }
    if (q->chris > 0) { int p = (int)(q->chris + 0.5f); V b = v3(3.0f, -2.55f, techo + 0.02f); buzo(0, p, b, p == 1 ? -1 : 1); punto("chris", CASC[0]); }
    if (q->dave > 0) { int p = (int)(q->dave + 0.5f), i = NGE; if (p == 1) buzo(1, 1, v3(-2.2f, -2.5f, techo + 0.02f), 1); else buzo(1, 4, v3(q->bx - 6.5f, -2.4f, q->bz - 4.2f), 1); punto("dave", CASC[i]); }
    if (q->camp > 0 && q->chris > 0 && q->tenso < 1.5f) {   // los cables de los buzos
        CA = mas(CAMPANA, v3(0.3f, -0.4f, -2.3f)); CB = mas(BOT[0][0], v3(0, 0, 0.10f)); COMBA = 2.6f * (1 - lim(q->tenso, 0, 1)); V col = v3(1.0f, 0.70f, 0.13f); for (int k = 0; k < 60; k++) hilo(cordon(k / 60.0f), cordon((k + 1) / 60.0f), 0.085f, 3.0f, col);
        const float u[3] = {q->p1, q->p2, q->p3}; const V cp[3] = {{0.25f, 0.70f, 1.0f}, {1.0f, 1.0f, 0.92f}, {1.0f, 0.42f, 0.10f}};
        for (int i = 0; i < 3; i++) if (u[i] >= 0) for (int k = 0; k < 14; k++) { float s = u[i] - k * 0.018f; if (s < 0 || s > 1) continue; V p = cordon(s); float g = 1 - k / 14.0f; halo(p, por(cp[i], 1.6f * g * g), 0.16f * g, 7 * g); if (k == 0) pon(p, por(cp[i], 5), v3(0, 0, 0), -1, 8); }
        punto("cable", cordon(0.5f)); punto("cable1", cordon(0.28f)); punto("cable2", cordon(0.72f));
        if (NGE > 1) { CB = mas(BOT[1][0], v3(0, 0, 0.10f)); CA = mas(CAMPANA, v3(-0.3f, -0.4f, -2.3f)); COMBA = q->dave > 1.5f ? 0.5f : 2.6f; for (int k = 0; k < 40; k++) hilo(cordon(k / 40.0f), cordon((k + 1) / 40.0f), 0.08f, 2.4f, col); }
    }
    previo(libre, 0.05f, 240);
    if (q->obra > 0 && q->estr > 0) pon(v3(3.2f, -6.5f, techo + 3.4f), por(v3(1.0f, 0.93f, 0.80f), 15 * q->obra), v3(0, 0, 0), -2, 13);
    if (q->foco > 0 && q->pecio > 0) for (int i = -1; i < 2; i += 2) { V l = v3(1 + 17.0f * i, -6, F + 30), w = v3(0.74f, 0.93f, 1.0f); pon(l, por(w, (i < 0 ? 760 : 420) * q->foco), men(v3(1 + 5.0f * i, 6, F + 3), l), 0.90f, 60); pon(v3(1 + 9.0f * i, -9, F + 13), por(w, (i < 0 ? 230 : 150) * q->foco), v3(0, 0, 0), -2, 34); }   // dos focos que bajan sobre el pecio
    if (q->foco > 0) pon(mas(CAM, mas(por(D_, 1.2f), por(U_, 0.8f))), por(v3(0.90f, 0.98f, 1.0f), 420 * q->foco), F_, 0.72f, 70);
    char n[8]; for (int i = 0; i <= 10; i++) { sprintf(n, "m%d", i * 10); punto(n, v3(CAM.x, -12, -10.0f * i)); } punto("barco", v3(q->nx + 8, -9, 12)); punto("fondo", v3(0, 0, F)); punto("pecio", v3(1, 6, F + 5));
    if (q->lluvia > 0) for (int i = 0; i < 420 * q->lluvia; i++) {   // la lluvia, de lado
        float v = 26 + 10 * azar(i, 3, 5), x = 130 * (azar(i, 1, 5) - 0.5f) + CAM.x, y = -11.5f + 14 * azar(i, 2, 5), z = 46 - fmodf(46 * azar(i, 4, 5) + v * (q->t + 9), 46); if (z < olah(x, -12, q->t, q->ola) + 0.4f) continue; linea(v3(x, y, z), v3(x + 0.55f, y, z + 1.3f), 0.012f, 0.9f, v3(0.11f, 0.13f, 0.16f));
    }
    if (q->motas > 0) for (int i = 0; i < 260; i++) {   // lo que flota en el agua, cerca de la cámara
        float r = 3 + 13 * azar(i, 6, 7), x = (azar(i, 7, 7) - 0.5f) * 1.5f * r, y = (azar(i, 8, 7) - 0.5f) * 2.4f * r; V p = mas(CAM, mas(por(F_, r), mas(por(D_, x + 0.10f * sinf(q->t * 0.5f + i)), por(U_, y + 0.12f * sinf(q->t * 0.35f + 2 * i))))); if (p.z > -1.5f || p.y < -12) continue; halo(p, por(mas(por(luz(p, v3(0, 0, 0)), 0.16f), por(ambiente(p.z), 0.5f)), q->motas), 0.010f, 1.2f);
    }
}
static const V TINTE[] = {{0, 0, 0}, {0.030f, 0.075f, 0.17f}, {0.36f, 0.055f, 0.035f}, {0.80f, 0.82f, 0.82f}, {0.88f, 0.28f, 0.05f}, {0.30f, 0.31f, 0.32f}, {0.06f, 0.20f, 0.13f}, {0.30f, 0.29f, 0.24f}, {0.62f, 0.44f, 0.11f}, {0.30f, 0.30f, 0.28f}, {0.86f, 0.88f, 0.86f}, {0.86f, 0.17f, 0.035f}, {1.0f, 0.76f, 0.08f}, {0.06f, 0.06f, 0.065f}, {0.34f, 0.20f, 0.12f}, {0.92f, 0.91f, 0.86f}, {0.02f, 0.03f, 0.04f}, {0.50f, 0.30f, 0.20f}};
static float sobre_el_mar(V o, V d, float t0, float tope, float t, float a) {   // dónde toca el rayo las olas, desde el aire: avanza lo que deja su pendiente y, al cruzarlas, parte el tramo en dos
    const float k = 0.32f * a * hypotf(d.x, d.y) - d.z; float s = t0, s0 = t0; if (k < 1e-4f) return 1e9f; if (o.z + d.z * s > a) { if (d.z > -1e-4f) return 1e9f; s = s0 = (a - o.z) / d.z; }
    for (int i = 0; i < 90 && s < tope; i++) {
        V p = mas(o, por(d, s)); float h = p.z - olah(p.x, p.y, t, a);
        if (h < 0) { for (int j = 0; j < 8; j++) { float m = 0.5f * (s0 + s); p = mas(o, por(d, m)); if (p.z < olah(p.x, p.y, t, a)) s = m; else s0 = m; } return s; }
        s0 = s; s += fmaxf(h / k, 0.01f + 0.006f * (s - t0));
    }
    return s < tope ? s : 1e9f;   // si se le acaban los pasos rozando una cresta, es agua
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    float t0 = 0; if (o.y < -12 && d.y > 1e-4f) t0 = (-12 - o.y) / d.y; V p = mas(o, por(d, t0)); const float h = olah(p.x, p.y, q->t, q->ola); int agua = p.z < h, m = 0; float raya = lim(1.15f - fabsf(p.z - h) / fmaxf(0.16f, 1.3f * pix * t0), 0, 1);
    float t = fmaxf(t0 + 0.001f, salida(d)), dm = 0, FIN = t0 + (agua ? 62 + 60 * q->foco : 130), tm = 1e9f;
    if (!agua) tm = sobre_el_mar(o, d, t0, FIN, q->t, q->ola); else if (d.z > 1e-4f) tm = t0 + fmaxf(0, fmaxf(h, 0) - p.z) / d.z;   // la superficie, desde el aire o desde abajo
    if (tm < FIN) FIN = tm; int dio = 0;
    for (int i = 0; i < 150 && t < FIN; i++) { p = mas(o, por(d, t)); dm = mapa(p, &m); if (dm < fmaxf(0.0015f, 0.55f * pix * t)) { dio = 1; break; } t += fmaxf(dm * 0.92f, 0.003f); }
    if (t > FIN) t = FIN; *prof = t; V c;
    if (dio) {
        const float e = fmaxf(0.003f, 0.9f * pix * t); int z_; V n; { float a = mapa(mas(p, v3(e, 0, 0)), &z_) - dm, b = mapa(mas(p, v3(0, e, 0)), &z_) - dm, g = mapa(mas(p, v3(0, 0, e)), &z_) - dm; n = uni(v3(a, b, g)); }
        V b = TINTE[m]; float ru = fbm(p.x * 1.7f, p.y * 1.7f, p.z * 1.7f, 3); if (m == OXIDO) b = mix3(b, v3(0.10f, 0.13f, 0.12f), paso(0.42f, 0.66f, ru)); else if (m == FONDO) b = por(b, 0.65f + 0.7f * ru); else if (m == TUBO || m == REJA) b = mix3(b, v3(0.22f, 0.15f, 0.09f), paso(0.45f, 0.7f, ru)); else if (m == BUZO) b = por(b, 0.75f + 0.5f * ruido3(p.x * 30, p.y * 30, p.z * 30));
        V E = luz(p, n), am = agua ? ambiente(p.z) : mix3(v3(0.016f, 0.021f, 0.030f), v3(0.75f, 0.80f, 0.85f), q->dia); float sube = 0.55f + 0.45f * n.z; am = por(am, agua ? 0.9f * sube + 0.25f * fmaxf(0, -n.y) : 0.6f + 0.4f * n.z); if (q->dia > 0) E = mas(E, por(v3(1.0f, 0.92f, 0.78f), q->dia * 1.1f * fmaxf(0, pe(n, uni(v3(-0.5f, -0.6f, 0.62f)))) * (agua ? expf(p.z / 7) : 1)));
        c = mul(b, mas(am, E)); if (agua && m != VISOR) c = mas(c, por(ambiente(p.z), 0.35f * powf(1 - fmaxf(0, -pe(n, d)), 3)));   // el borde, contra el agua
        if (m == VISOR) c = mas(c, por(v3(0.6f, 0.8f, 0.9f), 0.10f + 0.5f * powf(fmaxf(0, pe(n, uni(v3(-0.4f, -0.5f, 0.75f)))), 14)));
        if (m == BLANCO && q->nave == 1 && fabsf(n.y) > 0.6f) { V s = aNave(p); if (s.x > 7) { float u = fmodf(s.x + 90, 2.3f), v = fmodf(s.z + 27.4f, 3.1f); int i = (int)((s.x + 90) / 2.3f), j = (int)((s.z + 27.4f) / 3.1f); if (s.z > 16.8f ? (s.z > 17.7f && s.z < 19.1f && u > 0.18f) : (u > 0.6f && u < 1.65f && v > 0.9f && v < 1.95f && azar(i, j, 4) > 0.22f)) c = por(v3(1.0f, 0.80f, 0.46f), s.z > 16.8f ? 0.75f : 1.05f); } }   // las ventanas encendidas
        if (m == VELA) c = mas(c, por(v3(0.8f, 0.78f, 0.7f), 0.25f * q->dia));
    } else if (!agua) {   // la noche y el mar por detrás, o el cielo del día
        if (t >= tm - 0.01f && tm < 1e8f) { V s = mas(o, por(d, t)); float e = 0.5f, a = olah(s.x + e, s.y, q->t, q->ola) - olah(s.x - e, s.y, q->t, q->ola), le = 1 / (1 + 30 * pix * pix * t * t), cr = le * paso(0.55f, 0.8f, fbm(s.x * 0.35f + 0.4f * q->t, s.y * 0.35f, q->t * 0.2f, 4)); c = mas(por(v3(0.010f, 0.022f, 0.034f), 1 + 1.2f * (a *= le)), por(v3(0.09f, 0.11f, 0.13f), cr)); c = mas(c, por(luz(mas(s, v3(0, 0, 0.6f)), v3(0, 0, 1)), 0.09f * (0.5f + a))); c = mix3(c, mas(v3(0.05f, 0.20f, 0.30f), por(v3(0.6f, 0.7f, 0.75f), 0.35f * cr + 0.2f * fmaxf(0, a))), q->dia); }
        else { float nu = fbm(d.x * 5 + 0.02f * q->t, d.z * 9, 4, 4); c = mix3(por(v3(0.017f, 0.023f, 0.034f), 0.6f + nu), mix3(v3(0.72f, 0.82f, 0.88f), v3(0.26f, 0.48f, 0.68f), lim(d.z * 2.2f, 0, 1)), q->dia); }
        c = mas(c, por(brillo_agua(o, d, t0, t), 0.6f));
    } else { V s = mas(o, por(d, t)); c = por(ambiente(s.z), 0.85f); if (t >= tm - 0.01f) c = mas(c, por(v3(0.25f, 0.6f, 0.7f), (0.03f + 0.5f * q->dia) * fbm(s.x * 0.8f, s.y * 0.8f, q->t, 3))); }
    if (agua) { float x = t - t0; V ex = v3(expf(-x * 0.050f), expf(-x * 0.024f), expf(-x * 0.018f)), w = por(ambiente(o.z + d.z * (t0 + 0.4f * fminf(x, 40))), 0.85f); c = mas(mul(c, ex), mul(w, men(v3(1, 1, 1), ex))); c = mas(c, brillo_agua(o, d, t0, t));
        if (q->dia > 0) { V s = mas(o, por(d, t0 + 3)); float r = fbm((s.x + s.z * 0.35f) * 0.55f, q->t * 0.25f, 2, 3); c = mas(c, por(v3(0.25f, 0.6f, 0.7f), 0.20f * q->dia * paso(0.5f, 0.8f, r) * expf(s.z / 9))); } }   // los rayos de sol
    if (t0 > 0.5f) { V f = mas(mul(v3(0.55f, 0.72f, 0.80f), mas(por(v3(1, 1, 1), 0.10f + 0.75f * q->dia), por(luz(mas(o, por(d, t0)), v3(0, 0, 1)), 0.5f))), v3(0.02f, 0.04f, 0.05f)); c = mix3(c, f, 0.85f * raya * (dio && t < t0 + 1 ? 0 : 1)); }   // la espuma del corte
    return c;
}
static void inicia(void) {}
