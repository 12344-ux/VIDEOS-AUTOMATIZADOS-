// El experimento de Louis Slotin (Los Álamos, 21 de mayo de 1946, corto 40), a escala: una bola de plutonio niquelada de 8,9 cm entre dos medias
// esferas de berilio de 22,9 cm (9 pulgadas) y un destornillador que hace palanca para que no se cierren. Los separadores miden una pulgada.
// Traza caminos de luz (metal pulido, madera, una ventana y una lámpara) con profundidad de campo y le quita el grano al cuadro entero antes de la
// curva final: «spp» rayos por píxel (potencia de dos; 16 para mirar, 32 o 64 para entregar). --muestras no cuenta.
// Centímetros; x a la derecha, y hacia el fondo, z hacia arriba; el origen, en el centro de la bola, con el borde de la tapa de abajo en z = 0.
// Datos (opcional): fondo.ppm, una foto desenfocada del laboratorio, que se ve detrás y se refleja en el metal.
#define DIBUJA
#define CAMPOS(X) \
    X(ox, 0) X(oy, -60) X(oz, 10) X(cx, 0) X(cy, 0) X(cz, 0) X(fov, 28) X(giro, 0) X(expo, 1) \
    X(spp, 32)      /* rayos por píxel */ \
    X(foco, 0)      /* cuánto más allá (+) o más acá (−) de lo que mira se enfoca */ \
    X(abre, 0.6)    /* el radio del diafragma */ \
    X(tapas, 1)     /* 0: solo la bola, sobre la mesa; 1: la tapa de abajo; 2: las dos */ \
    X(ang, 10)      /* cuántos grados está abierta la tapa de arriba, apoyada en su borde izquierdo */ \
    X(sube, 0) X(lado, 0) X(fondo, 0)   /* la tapa de arriba, levantada o apartada entera */ \
    X(vuelca, 0)    /* la tapa de arriba, dando la vuelta sobre su borde izquierdo (cuando la tira) */ \
    X(cunas, 0)     /* los separadores: 3, los tres; 2, sin el de la derecha; 0, ninguno */ \
    X(cunax, 0)     /* el de la derecha, retirándose */ \
    X(destor, 1)    /* 0: sin destornillador */ \
    X(dentro, 4.5)  /* cuánto entra la punta, desde el borde */ \
    X(incl, -99)    /* cuántos grados sube el mango; −99: lo que haga falta para que la tapa se apoye en él */ \
    X(baja, 0)      /* la punta, por debajo del borde (cuando cae) */ \
    X(gira, 0)      /* girado sobre su eje, en grados */ \
    X(rumbo, 38)    /* hacia dónde apunta el mango: 0, a la derecha; 90, a la cámara */ \
    X(naranja, 0)   /* 1: una naranja al lado de la bola */ \
    X(rueda, 0)     /* cuántos centímetros le faltan a la naranja para llegar rodando a su sitio */ \
    X(frente, 1)    /* la lámpara, delante a la derecha (1) o detrás (0) */ \
    X(luz, 1) X(flash, 0)
#include "base.h"

static const float RB = 4.45f, RI = 4.62f, RE = 11.4f, HO = 1.3f, MESA = -13.4f, PU = 2.54f;
enum { NADA, NIQUEL, BERILIO, ACERO, MANGO, LATON, MADERA, CUNA, PIEL_N, RABO, SOPORTE };
typedef struct { float t; V n, l; int m; } Toque;   // l: el punto en el sistema del objeto (para la textura)
static float CA, SA, CV, SV, CR_, SR_; static V TA, EJ, EY, EZ, PUNTA, LV, LVA, LVB, LL, LLA, LLB, CB, CN;
static uint8_t *FO; static int FW, FH;

// ---- El azar, repartido: por parejas, cada pareja una secuencia (0,2) revuelta en cada píxel. ----
typedef struct { uint32_t px, i, n, dim, s; } Dado;
static inline uint32_t revu(uint32_t x) { x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; x ^= x >> 16; return x; }
static inline float tira(Dado *d) { d->s = d->s * 747796405u + 2891336453u; uint32_t w = ((d->s >> ((d->s >> 28) + 4)) ^ d->s) * 277803737u; return ((w >> 22) ^ w) * 2.3283064e-10f; }
static inline void dos(Dado *d, float *x, float *y) {
    uint32_t h = revu(d->px + 0x9e3779b9u * ++d->dim), i = d->i ^ (h & (d->n - 1)), a = i, b = 0; a = (a << 16) | (a >> 16); a = ((a & 0x00ff00ffu) << 8) | ((a & 0xff00ff00u) >> 8); a = ((a & 0x0f0f0f0fu) << 4) | ((a & 0xf0f0f0f0u) >> 4); a = ((a & 0x33333333u) << 2) | ((a & 0xccccccccu) >> 2); a = ((a & 0x55555555u) << 1) | ((a & 0xaaaaaaaau) >> 1);
    for (uint32_t v = 1u << 31, k = i; k; k >>= 1, v ^= v >> 1) if (k & 1) b ^= v; h = revu(h); a ^= h; b ^= revu(h); *x = fminf(a * 2.3283064e-10f, 0.999999f); *y = fminf(b * 2.3283064e-10f, 0.999999f);
}
static inline void base_de(V n, V *a, V *b) { *a = uni(fabsf(n.x) > 0.8f ? cruz(n, v3(0, 1, 0)) : cruz(n, v3(1, 0, 0))); *b = cruz(n, *a); }

// ---- Las piezas ----
static inline void mete(Toque *q, float t, V n, V l, int m) { q->t = t; q->n = n; q->l = l; q->m = m; }
static inline void esfera(V o, V d, V c, float r, int m, Toque *q) {
    V s = men(o, c); float b = pe(s, d), k = b * b - pe(s, s) + r * r; if (k < 0) return; k = sqrtf(k); float t = -b - k; if (t < 1e-3f) t = -b + k;
    if (t > 1e-3f && t < q->t) { V l = mas(s, por(d, t)); mete(q, t, por(l, 1 / r), l, m); }
}
// Media esfera hueca (z >= 0) con el borde plano en z = 0 y, si h > 0, un agujero en el polo.
static void tapa(V o, V d, float h, int m, Toque *q) {
    float b = pe(o, d), oo = pe(o, o), k = b * b - oo + RE * RE; if (k < 0) return; const float BI = 0.16f;
    for (int e = 0; e < 2; e++) {
        float r = e ? RI : RE, x = b * b - oo + r * r; if (x < 0) continue; x = sqrtf(x);
        for (int s = -1; s <= 1; s += 2) { float t = -b + s * x; if (t < 1e-3f || t >= q->t) continue; V p = mas(o, por(d, t)); if (p.z < 0 || (h > 0 && p.x * p.x + p.y * p.y < h * h)) continue;
            V n = por(p, (e ? -1 : 1) / r); if (!e && p.z < BI) n = uni(mas(n, v3(0, 0, -0.9f * (1 - p.z / BI)))); mete(q, t, n, p, m); break; }
    }
    if (fabsf(d.z) > 1e-6f) { float t = -o.z / d.z; if (t > 1e-3f && t < q->t) { V p = mas(o, por(d, t)); float r = sqrtf(p.x * p.x + p.y * p.y); if (r > RI && r < RE) { V n = v3(0, 0, -1); if (r > RE - BI) { float w = 0.9f * (1 - (RE - r) / BI); n = uni(v3(p.x / r * w, p.y / r * w, -1)); } mete(q, t, n, p, m); } } }
    if (h > 0) { float a = d.x * d.x + d.y * d.y, bb = o.x * d.x + o.y * d.y, c = o.x * o.x + o.y * o.y - h * h, x = bb * bb - a * c; if (a > 1e-9f && x > 0) { x = sqrtf(x); for (int s = -1; s <= 1; s += 2) { float t = (-bb + s * x) / a; if (t < 1e-3f || t >= q->t) continue; V p = mas(o, por(d, t)); if (p.z < RI * 0.95f || p.z > RE * 0.9935f) continue; mete(q, t, v3(-p.x / h, -p.y / h, 0), p, m); break; } } }
}
static void cilindro(V o, V d, float x0, float x1, float r0, float r1, int m, Toque *q) {   // tronco de cono sobre el eje x
    const float k = (r1 - r0) / (x1 - x0), R = r0 + (o.x - x0) * k, a = d.y * d.y + d.z * d.z - k * k * d.x * d.x, b = o.y * d.y + o.z * d.z - k * R * d.x, c = o.y * o.y + o.z * o.z - R * R, x = b * b - a * c;
    if (x > 0 && fabsf(a) > 1e-9f) { const float s = sqrtf(x); for (int i = -1; i <= 1; i += 2) { float t = (-b + i * s) / a; if (t < 1e-3f || t >= q->t) continue; V p = mas(o, por(d, t)); if (p.x < x0 || p.x > x1) continue; mete(q, t, uni(v3(-k * (r0 + (p.x - x0) * k), p.y, p.z)), p, m); } }
    for (int i = 0; i < 2; i++) { float X = i ? x1 : x0, r = i ? r1 : r0; if (fabsf(d.x) < 1e-7f) continue; float t = (X - o.x) / d.x; if (t < 1e-3f || t >= q->t) continue; V p = mas(o, por(d, t)); if (p.y * p.y + p.z * p.z < r * r) mete(q, t, v3(i ? 1 : -1, 0, 0), p, m); }
}
static void caja3(V o, V d, V c, V h, int m, Toque *q) {
    V s = men(o, c); float a = -1e9f, b = 1e9f; int e = 0; const float O[3] = {s.x, s.y, s.z}, D[3] = {d.x, d.y, d.z}, H[3] = {h.x, h.y, h.z};
    for (int i = 0; i < 3; i++) { float iv = 1 / (fabsf(D[i]) > 1e-9f ? D[i] : 1e-9f), t0 = (-H[i] - O[i]) * iv, t1 = (H[i] - O[i]) * iv; if (t0 > t1) { float z = t0; t0 = t1; t1 = z; } if (t0 > a) { a = t0; e = i; } if (t1 < b) b = t1; }
    if (a > b || a < 1e-3f || a >= q->t) return; V p = mas(s, por(d, a)), n = v3(0, 0, 0); (&n.x)[e] = D[e] > 0 ? -1 : 1;
    const float bi = 0.09f; for (int i = 0; i < 3; i++) if (i != e) { float P = (&p.x)[i], w = 1 - (H[i] - fabsf(P)) / bi; if (w > 0) (&n.x)[i] += (P > 0 ? 0.8f : -0.8f) * w; } mete(q, a, uni(n), p, m);
}
static inline V al_tapa(V p) { p = men(p, TA); V a = v3(p.x * CA + p.z * SA, p.y, -p.x * SA + p.z * CA); V b = v3(a.x * CV + a.z * SV, a.y, -a.x * SV + a.z * CV); b.x -= RE; return b; }
static inline V dir_tapa(V d) { V a = v3(d.x * CA + d.z * SA, d.y, -d.x * SA + d.z * CA); return v3(a.x * CV + a.z * SV, a.y, -a.x * SV + a.z * CV); }
static inline V de_tapa(V n) { V a = v3(n.x * CV - n.z * SV, n.y, n.x * SV + n.z * CV); return v3(a.x * CA - a.z * SA, a.y, a.x * SA + a.z * CA); }
static inline V al_des(V p) { V s = men(p, PUNTA); return v3(pe(s, EJ), pe(s, EY), pe(s, EZ)); }
static inline V dir_des(V d) { return v3(pe(d, EJ), pe(d, EY), pe(d, EZ)); }
static void escena3(const Cuadro *q, V o, V d, Toque *h) {
    h->t = 1e9f; h->m = NADA; esfera(o, d, CB, RB, NIQUEL, h);
    if (q->tapas >= 1) {
        V a = v3(o.x, o.y, -o.z), b = v3(d.x, d.y, -d.z); float t = h->t; tapa(a, b, 0, BERILIO, h); if (h->t < t) h->n.z = -h->n.z;
        V z = v3(o.z - MESA, o.x, o.y), w = v3(d.z, d.x, d.y); t = h->t; cilindro(z, w, 0, 5.9f, 9.0f, 8.62f, SOPORTE, h); if (h->t < t) h->n = v3(h->n.y, h->n.z, h->n.x);
    }
    if (q->tapas >= 2) { float t = h->t; tapa(al_tapa(o), dir_tapa(d), HO, BERILIO, h); if (h->t < t) h->n = de_tapa(h->n); }
    if (q->cunas > 0) for (int i = 0; i < (int)q->cunas; i++) { const float f = (i == 0 ? 180 : i == 1 ? 58 : -40) * 0.0174533f, r = 9.3f + (i == 2 ? q->cunax : 0); caja3(o, d, v3(r * cosf(f), r * sinf(f), PU / 2), v3(0.95f, 0.95f, PU / 2), CUNA, h); }
    if (q->destor > 0.5f) {
        V a = al_des(o), b = dir_des(d), c = v3(14, 0, 0), s = men(a, c); float k = pe(s, b), l = k * k - pe(s, s) + 15.5f * 15.5f;
        if (l > 0) { float t = h->t; caja3(a, b, v3(1.35f, 0, 0), v3(1.35f, 0.56f, 0.10f), ACERO, h); cilindro(a, b, 2.2f, 3.4f, 0.12f, 0.36f, ACERO, h); cilindro(a, b, 3.4f, 14.6f, 0.36f, 0.36f, ACERO, h);
            cilindro(a, b, 14.4f, 16.2f, 0.78f, 0.86f, LATON, h); cilindro(a, b, 16.2f, 18.0f, 1.02f, 1.52f, MANGO, h); cilindro(a, b, 18.0f, 26.4f, 1.52f, 1.44f, MANGO, h); cilindro(a, b, 26.4f, 27.4f, 1.44f, 1.02f, MANGO, h);
            if (h->t < t) h->n = mas(mas(por(EJ, h->n.x), por(EY, h->n.y)), por(EZ, h->n.z)); }
    }
    if (q->naranja > 0) { esfera(o, d, CN, 4.3f, PIEL_N, h); esfera(o, d, mas(CN, v3(-0.5f * CR_ + 4.2f * SR_, -0.6f, 0.5f * SR_ + 4.2f * CR_)), 0.42f, RABO, h); }
    if (d.z < -1e-5f) { float t = (MESA - o.z) / d.z; if (t > 1e-3f && t < h->t) { V p = mas(o, por(d, t)); if (p.y < 62 && fabsf(p.x) < 120) mete(h, t, v3(0, 0, 1), p, MADERA); } }
}
static int tapado(const Cuadro *q, V p, V d) { Toque h; escena3(q, p, d, &h); return h.m != NADA; }

// ---- La luz: una ventana de seis cristales a la izquierda y una lámpara redonda a la derecha. ----
static const float VU = 0.44f, VV = 0.62f, LU = 0.20f;
static V C_VEN, C_LAM, C_AMB;
static inline int cristal(float u, float v) { float a = fmodf((u + VU) / (2 * VU) * 2, 1), b = fmodf((v + VV) / (2 * VV) * 3, 1); return a > 0.05f && a < 0.95f && b > 0.04f && b < 0.96f; }
static V luz_en(V d, float *pdf) {   // lo que brilla en esa dirección y con qué probabilidad la elige directa()
    float k = pe(d, LV); if (k > 0.05f) { float u = pe(d, LVA) / k, v = pe(d, LVB) / k; if (fabsf(u) < VU && fabsf(v) < VV) { *pdf = 1 / (4 * VU * VV * k * k * k); return cristal(u, v) ? por(C_VEN, 0.75f + 0.35f * v / VV) : v3(0, 0, 0); } }
    k = pe(d, LL); if (k > 0.05f) { float u = pe(d, LLA) / k, v = pe(d, LLB) / k; if (u * u + v * v < LU * LU) { *pdf = 1 / (3.14159f * LU * LU * k * k * k); return C_LAM; } }
    *pdf = 0; return v3(0, 0, 0);
}
static V fondo(V d) {   // el laboratorio, desenfocado; da la vuelta en espejo para que el metal también lo refleje por detrás
    float z = d.z * 0.5f + 0.5f; V c = mas(por(C_AMB, 0.25f + 1.5f * z * z), por(v3(0.012f, 0.009f, 0.006f), powf(1 - fabsf(d.z), 6))); if (!FO) return c;
    float u = atan2f(d.x, d.y) * (1 / 1.05f) + 0.5f, v = 0.62f - asinf(lim(d.z, -1, 1)) / 0.78f; u = fabsf(fmodf(fabsf(u) + 1, 2) - 1); v = v < 0 ? -v * 0.6f : v; v = lim(v, 0, 0.999f);
    float x = lim(u, 0, 0.999f) * (FW - 1), y = v * (FH - 1); int i = (int)x, j = (int)y; x -= i; y -= j; const uint8_t *p = FO + 3 * ((long)j * FW + i); const int a = i < FW - 1 ? 3 : 0, b = j < FH - 1 ? 3 * FW : 0; float s[3];
    for (int k = 0; k < 3; k++) { float e = ((p[k] * (1 - x) + p[k + a] * x) * (1 - y) + (p[k + b] * (1 - x) + p[k + a + b] * x) * y) / 255; s[k] = e * e * (0.55f + 1.9f * e * e); } return mas(por(c, 0.25f), v3(s[0], s[1], s[2]));
}
// Lo que llega de las dos luces a un punto: mate (F0 nulo) o brillante, repartido con lo que ya encuentra el reflejo (MIS).
static V directa(const Cuadro *q, V p, V n, V o, V F0, float ru, int brillo, Dado *a) {
    V s = v3(0, 0, 0); float a4 = ru * ru; a4 *= a4;
    for (int e = 0; e < 2; e++) {
        float u, v; dos(a, &u, &v); V d; if (!e) d = mas(LV, mas(por(LVA, (2 * u - 1) * VU), por(LVB, (2 * v - 1) * VV))); else { float g = 6.28318f * v, r = LU * sqrtf(u); d = mas(LL, mas(por(LLA, r * cosf(g)), por(LLB, r * sinf(g)))); }
        d = uni(d); float c = pe(d, n), pl; if (c <= 0) continue; V L = luz_en(d, &pl); if (L.x <= 0 || pl <= 0) continue; V k;
        if (brillo) { V h = uni(men(d, o)); float nh = pe(n, h), vh = -pe(o, h); if (nh <= 0 || vh <= 0) continue; float t = nh * nh * (a4 - 1) + 1, pb = a4 / (3.14159f * t * t) * nh / (4 * vh), g = powf(1 - vh, 5); if (pb < 1e-4f * pl) continue; k = por(mas(por(F0, 1 - g), v3(g, g, g)), (1 - 0.22f * ru) * pb / (pl + pb)); }
        else { float w = c / 3.14159f / pl; k = v3(w, w, w); }
        if (!tapado(q, p, d)) s = mas(s, mul(L, k));
    }
    return s;
}
static const V AZUL = {0.16f, 0.42f, 1.0f};
static V del_flash(const Cuadro *q, V p, V n) {   // el destello sale por la junta de las dos tapas: del punto del borde más cercano
    float r = sqrtf(p.x * p.x + p.y * p.y) + 1e-4f, R = fminf(r, RE * 0.9f); V l = men(v3(p.x / r * R, p.y / r * R, 1.2f), p); float d2 = pe(l, l); return por(AZUL, q->flash * 210 * (0.12f + 0.88f * fmaxf(0, pe(n, l) / sqrtf(d2 + 1e-4f))) / (d2 + 30));
}

// ---- Un camino de luz. De la primera superficie se guarda también el color y la inclinación, que guían al filtro del grano. ----
static V camino(const Cuadro *q, V o, V d, Dado *a, float *prof, V *tinte, V *cara) {
    V L = v3(0, 0, 0), T = v3(1, 1, 1); float pb = -1; *tinte = v3(1, 1, 1); *cara = v3(0, 0, 0);
    for (int b = 0; b < 5; b++) {
        Toque h; escena3(q, o, d, &h); if (b == 0) *prof = h.t;
        if (h.m == NADA) { float pl; V e = luz_en(d, &pl); if (b && pl > 0) e = pb < 0 ? v3(0, 0, 0) : por(e, pb / (pb + pl)); L = mas(L, mul(T, mas(e, fondo(d)))); break; }
        V p = mas(o, por(d, h.t)), n = h.n, l = h.l; if (pe(n, d) > 0) n = por(n, -1); V al = v3(0.5f, 0.5f, 0.5f), F0 = v3(0.04f, 0.04f, 0.04f), ng = n; float ru = 0.3f; int metal = 1;
        if (h.m == NIQUEL) { float z = l.z / RB, m = fbm(l.x * 0.9f + 3, l.y * 0.9f, l.z * 0.9f, 4); F0 = v3(0.74f, 0.69f, 0.62f); ru = 0.12f + 0.20f * m * m; float ju = fabsf(z) < 0.012f ? 1 : 0; F0 = por(F0, (1 - 0.65f * ju) * (0.80f + 0.36f * m)); }
        else if (h.m == BERILIO) { float r = lar(l), pl = fabsf(l.z) < 0.02f && r < RE - 0.01f ? 1 : 0, w = pl ? sqrtf(l.x * l.x + l.y * l.y) + 40 : l.z + 20, m = fbm(l.x * 0.45f, l.y * 0.45f, l.z * 0.45f + 9, 4); F0 = por(v3(0.60f, 0.605f, 0.625f), 0.80f + 0.36f * m); ru = 0.24f + 0.16f * m; V rad = uni(v3(p.x + 1e-4f, p.y, 0)); n = uni(mas(n, por(pl ? rad : v3(0, 0, 1), 0.055f * (ruido3(w * 7, 1, 2) - 0.5f) + 0.050f * (ruido3(w * 19, 3, 5) - 0.5f)))); }
        else if (h.m == ACERO) { F0 = v3(0.62f, 0.62f, 0.63f); ru = 0.17f + 0.15f * ruido3(l.x * 2, l.y * 9, l.z * 9); }
        else if (h.m == LATON) { F0 = v3(0.78f, 0.56f, 0.26f); ru = 0.26f; }
        else if (h.m == CUNA) { F0 = v3(0.80f, 0.50f, 0.30f); ru = 0.34f; }
        else if (h.m == SOPORTE) { F0 = v3(0.16f, 0.165f, 0.18f); ru = 0.36f; }
        else metal = 0;
        if (h.m == MANGO) { float g = atan2f(l.z, l.y); n = uni(mas(n, por(mas(por(EY, -sinf(g)), por(EZ, cosf(g))), 0.55f * sinf(8 * g) * paso(17.6f, 19, l.x) * (1 - paso(25, 26.2f, l.x))))); float d_ = fbm(l.x * 0.5f, g * 2.2f, 1, 4); al = mix3(v3(0.86f, 0.150f, 0.014f), v3(0.52f, 0.07f, 0.008f), paso(0.45f, 0.75f, d_)); ru = 0.16f; }
        if (h.m == PIEL_N) { l = v3(l.x * CR_ - l.z * SR_, l.y, l.x * SR_ + l.z * CR_); V k = por(l, 5.2f); float e = 0.02f, z = ruido3(k.x, k.y, k.z); n = uni(mas(n, por(v3(ruido3(k.x + e, k.y, k.z) - z, ruido3(k.x, k.y + e, k.z) - z, ruido3(k.x, k.y, k.z + e) - z), -0.16f / e * 0.5f))); al = mix3(v3(0.84f, 0.235f, 0.012f), v3(0.90f, 0.33f, 0.03f), fbm(l.x * 0.4f, l.y * 0.4f, l.z * 0.4f, 3)); ru = 0.30f; }
        if (h.m == RABO) { al = v3(0.055f, 0.10f, 0.025f); ru = 0.7f; }
        if (h.m == MADERA) { float x = p.x * 0.055f, y = p.y, tb = floorf(y / 13.0f), v = fbm(x * 1.7f + 7 * tb, y * 0.9f, tb * 3.1f, 5), w = fbm(x * 0.6f + 3 * tb, y * 0.22f, 2 + tb, 3), ju = paso(0.0f, 0.16f, fabsf(y / 13.0f - floorf(y / 13.0f + 0.5f)) * 13); al = por(mix3(v3(0.150f, 0.084f, 0.045f), v3(0.052f, 0.030f, 0.018f), paso(0.3f, 0.72f, 0.65f * v + 0.35f * w)), 0.25f + 0.75f * ju); ru = 0.34f + 0.3f * v; n = uni(mas(n, v3(0.05f * (ruido3(x * 9, y * 5, 3) - 0.5f), 0.12f * (v - 0.5f), 0))); }
        if (b == 0) { *tinte = metal ? F0 : mas(al, v3(0.04f, 0.04f, 0.04f)); *cara = n; }
        if (metal && q->flash > 0) L = mas(L, mul(T, mul(F0, por(del_flash(q, p, n), 0.55f))));
        float nv = fmaxf(0.02f, -pe(n, d)), f5 = powf(1 - nv, 5), u, v; int brillo = metal; V fuera = mas(p, por(ng, 3e-3f));
        if (!metal) { float F = lim(0.04f + 0.96f * f5 * (1 - 0.6f * ru), 0.04f, 0.7f); if (tira(a) < F) brillo = 1; }
        if (brillo) {   // el reflejo, con la rugosidad de la pieza (GGX)
            V f0 = metal ? F0 : v3(1, 1, 1); L = mas(L, mul(T, directa(q, fuera, n, d, f0, ru, 1, a)));
            dos(a, &u, &v); v *= 6.28318f; float a2 = ru * ru; a2 *= a2; float c = sqrtf((1 - u) / (1 + (a2 - 1) * u)), s = sqrtf(fmaxf(0, 1 - c * c)); V x, y; base_de(n, &x, &y); V m = uni(mas(por(n, c), mas(por(x, s * cosf(v)), por(y, s * sinf(v))))); float vh = -pe(d, m); V r = mas(d, por(m, 2 * vh)); if (vh <= 0 || pe(r, ng) <= 0.001f) break;
            float t = c * c * (a2 - 1) + 1, g = powf(1 - vh, 5); pb = a2 / (3.14159f * t * t) * c / (4 * vh); T = por(mul(T, mas(por(f0, 1 - g), v3(g, g, g))), 1 - 0.22f * ru); o = fuera; d = r;
        } else {
            V e = directa(q, fuera, n, d, F0, ru, 0, a); if (q->flash > 0) e = mas(e, del_flash(q, p, n)); L = mas(L, mul(T, mul(al, e))); T = mul(T, al); if (b >= 2) break;
            dos(a, &u, &v); v *= 6.28318f; float s = sqrtf(u); V x, y; base_de(n, &x, &y); d = uni(mas(por(n, sqrtf(1 - u)), mas(por(x, s * cosf(v)), por(y, s * sinf(v))))); if (pe(d, ng) <= 0) break; o = fuera; pb = -1;
        }
        if (fmaxf(T.x, fmaxf(T.y, T.z)) < 0.02f) break;
    }
    return L;
}

// ---- El cuadro entero: los caminos y, después, el filtro del grano (à trous), guiado por el color, la inclinación, la distancia y la varianza. ----
typedef struct { V c, a, n; float z, v, vz, vn, va; } Pix;   // vz, vn, va: cuánto baila la media de la distancia, la inclinación y el color (en un borde, mucho)
static inline float luma(V c) { return 0.27f * c.x + 0.67f * c.y + 0.06f * c.z; }
static void dibuja(const Cuadro *q, V *luz, float pix) {
    static Pix *A, *B; const long NP = (long)ANCHO * ALTO; if (!A) { A = malloc(NP * sizeof(Pix)); B = malloc(NP * sizeof(Pix)); }
    const int N = (int)q->spp; const float lejos = lar(men(v3(q->cx, q->cy, q->cz), CAM)) + q->foco;
    #pragma omp parallel for schedule(dynamic, 4)
    for (int j = 0; j < ALTO; j++) for (int i = 0; i < ANCHO; i++) {
        Pix p; memset(&p, 0, sizeof p); float s1 = 0, s2 = 0, z2 = 0, n2 = 0, a2 = 0;
        for (int k = 0; k < N; k++) {
            Dado a = {revu(i + 65537u * j + 0x51ed27u * (NCUADRO + 1)), k, N, 0, 0}; a.s = revu(a.px ^ (k * 7919u + 13)); float x, y, u, v; dos(&a, &x, &y); dos(&a, &u, &v);
            float fx = (2 * (i + x) / ANCHO - 1) * TH, fy = (1 - 2 * (j + y) / ALTO) * TH * ALTO / ANCHO; V d = uni(mas(F_, mas(por(D_, fx), por(U_, fy)))), o = CAM;
            if (q->abre > 0) { float r = q->abre * sqrtf(u); v *= 6.28318f; V f = mas(CAM, por(d, lejos / pe(d, F_))); o = mas(CAM, mas(por(D_, r * cosf(v)), por(U_, r * sinf(v)))); d = uni(men(f, o)); }
            float z = 400; V t, n, L = camino(q, o, d, &a, &z, &t, &n); float l = luma(L); if (l > 12) { L = por(L, 12 / l); l = 12; } p.c = mas(p.c, L); p.a = mas(p.a, t); p.n = mas(p.n, n); z = fminf(z, 400); p.z += z; s1 += l; s2 += l * l; z2 += z * z; n2 += pe(n, n); a2 += pe(t, t);
        }
        const float w = 1.0f / N; p.vz = fmaxf(0, z2 * w - p.z * w * p.z * w) * w; p.vn = fmaxf(0, n2 * w - pe(p.n, p.n) * w * w) * w; p.va = fmaxf(0, a2 * w - pe(p.a, p.a) * w * w) * w; p.c = por(p.c, w); p.a = mas(por(p.a, w), v3(0.02f, 0.02f, 0.02f)); p.n = por(p.n, w); p.z *= w; p.v = fmaxf(0, s2 * w - s1 * w * s1 * w) * w; const float g = luma(p.a); p.c = v3(p.c.x / p.a.x, p.c.y / p.a.y, p.c.z / p.a.z); p.v /= g * g; A[(long)j * ANCHO + i] = p;
    }
    static const float K[3] = {0.375f, 0.25f, 0.0625f};
    for (int e = 0; e < 5; e++) {
        const int s = 1 << e;
        #pragma omp parallel for schedule(dynamic, 8)
        for (int j = 0; j < ALTO; j++) for (int i = 0; i < ANCHO; i++) {
            const Pix *p = A + (long)j * ANCHO + i; float va = 0, vp = 0; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { int X = i + x, Y = j + y; if (X < 0 || Y < 0 || X >= ANCHO || Y >= ALTO) continue; float k = (x ? 1 : 2) * (y ? 1 : 2); va += k * A[(long)Y * ANCHO + X].v; vp += k; }
            const float sl = 1 / (2.6f * sqrtf(va / vp) + 1e-3f), lp = luma(p->c); V c = v3(0, 0, 0); float ws = 0, vs = 0;
            for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {
                int X = i + x * s, Y = j + y * s; if (X < 0 || Y < 0 || X >= ANCHO || Y >= ALTO) continue; const Pix *r = A + (long)Y * ANCHO + X; V dn = men(p->n, r->n), da = men(p->a, r->a);
                float w = K[abs(x)] * K[abs(y)] * expf(-fabsf(lp - luma(r->c)) * sl - 40 * fmaxf(0, pe(dn, dn) - 4 * (p->vn + r->vn)) - 60 * fmaxf(0, pe(da, da) - 4 * (p->va + r->va)) / (luma(p->a) * luma(p->a) + 0.004f) - 0.9f * fmaxf(0, fabsf(p->z - r->z) - 2 * sqrtf(p->vz + r->vz)) / (1 + 0.6f * s)); c = mas(c, por(r->c, w)); ws += w; vs += w * w * r->v;
            }
            Pix *o = B + (long)j * ANCHO + i; *o = *p; o->c = por(c, 1 / ws); o->v = vs / (ws * ws);
        }
        Pix *t = A; A = B; B = t;
    }
    #pragma omp parallel for
    for (long k = 0; k < NP; k++) {
        V c = mul(A[k].c, A[k].a);
        if (q->flash > 0) {   // el aire, encendido alrededor
            V d = uni(mas(F_, mas(por(D_, (2 * (k % ANCHO + 0.5f) / ANCHO - 1) * TH), por(U_, (1 - 2 * (k / ANCHO + 0.5f) / ALTO) * TH * ALTO / ANCHO)))), w = por(CAM, -1); float b = pe(w, d), r = sqrtf(fmaxf(0, pe(w, w) - b * b)), g = 0.50f * expf(-r * r / 150) + 0.40f * expf(-r / 13) + 0.05f;
            c = mas(c, por(mas(AZUL, por(v3(0.55f, 0.75f, 1.0f), 1.3f * expf(-r * r / 60))), g * q->flash));
        }
        luz[k] = c;
    }
    (void)pix;
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) { (void)q; (void)o; (void)d; (void)pix; *prof = 1; return v3(0, 0, 0); }
static void prepara(Cuadro *q) {
    float a = q->ang * 0.0174533f, w = q->vuelca * 0.0174533f; CA = cosf(a); SA = sinf(a); CV = cosf(w); SV = sinf(w); TA = v3(-RE + q->lado, q->fondo, q->sube); CB = v3(0, 0, q->tapas >= 1 ? 0 : MESA + RB); CN = v3(9.7f + q->rueda, 1.4f, MESA + 4.3f); CR_ = cosf(q->rueda / 4.3f); SR_ = sinf(q->rueda / 4.3f);
    // El destornillador: la punta, sobre el borde de la tapa de abajo; el borde de la de arriba (P) descansa en la caña.
    float f = -q->rumbo * 0.0174533f, g = q->gira * 0.0174533f, r = RE * cosf(f) + RE; V P = v3(-RE + r * CA, RE * sinf(f), r * SA + q->sube), S = v3(cosf(f), sinf(f), 0); PUNTA = mas(por(S, RE - q->dentro), v3(0, 0, 0.12f - q->baja));
    float in = q->incl * 0.0174533f; if (q->incl < -90) { V s = men(P, PUNTA); float x = pe(s, S), l = sqrtf(x * x + s.z * s.z); in = atan2f(s.z, x) - asinf(fminf(0.38f / l, 0.9f)); }
    EJ = mas(por(S, cosf(in)), v3(0, 0, sinf(in))); V y = uni(cruz(v3(0, 0, 1), EJ)), z = cruz(EJ, y); EY = mas(por(y, cosf(g)), por(z, sinf(g))); EZ = mas(por(z, cosf(g)), por(y, -sinf(g)));
    punto("bola", CB); punto("borde", P); punto("punta", PUNTA); punto("mango", mas(PUNTA, por(EJ, 21))); punto("tapa", de_tapa(v3(0, 0, 0))); punto("naranja", CN);
    LV = uni(v3(-0.86f, -0.42f, 0.62f)); LVA = uni(cruz(LV, v3(0, 0, 1))); LVB = cruz(LVA, LV); LL = uni(mix3(v3(0.80f, 0.42f, 0.66f), v3(0.86f, -0.46f, 0.34f), q->frente)); LLA = uni(cruz(LL, v3(0, 0, 1))); LLB = cruz(LLA, LL);
    C_VEN = por(v3(4.4f, 5.4f, 6.8f), q->luz); C_LAM = por(v3(19.0f, 11.2f, 4.8f), q->luz); C_AMB = por(v3(0.030f, 0.036f, 0.046f), 0.4f + 0.6f * q->luz);
}
static void inicia(void) {
    const char *c = getenv("MAQUETA_DATOS"); if (!c) return; char r[600]; snprintf(r, sizeof r, "%s/fondo.ppm", c); FILE *f = fopen(r, "rb"); if (!f) return; int m;
    if (fscanf(f, "P6 %d %d %d", &FW, &FH, &m) == 3 && FW > 0 && FH > 0 && FW < 9000 && FH < 9000 && m == 255) { fgetc(f); FO = malloc((long)FW * FH * 3); if (fread(FO, 3, (long)FW * FH, f) != (size_t)FW * FH) { free(FO); FO = NULL; } } fclose(f);
}
