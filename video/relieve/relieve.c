// Dibuja un terreno real (las mallas de terreno.py) visto desde una cámara que vuela: roca y nieve, luz rasante con sombras,
// aire, un mar de nubes, el penacho de la cima, estrellas y una ruta pintada sobre el relieve. Un rayo por muestra, en la CPU.
//   gcc -O3 -march=native -ffast-math -fopenmp relieve.c -o relieve -lm
//   relieve carpeta ancho alto muestras < cuadros.txt > cuadros.rgb       (lo lanza volar.py)
// Cada línea de cuadros.txt: t  ox oy oz  tx ty tz  fov  az el fuerza calidez  expo  mar  penacho  ruta  noche  bruma  cierre
// Unidades: metros (x al este, y al norte, z la altura sobre el mar, 0,0 el centro del lugar); ángulos en grados.
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float x, y, z; } V;
static inline V v3(float x, float y, float z) { V r = {x, y, z}; return r; }
static inline V mas(V a, V b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V por(V a, float k) { return v3(a.x * k, a.y * k, a.z * k); }
static inline V mul(V a, V b) { return v3(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float pe(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cruz(V a, V b) { return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
static inline V uni(V a) { return por(a, 1.0f / sqrtf(pe(a, a) + 1e-20f)); }
static inline V mix3(V a, V b, float k) { return mas(por(a, 1 - k), por(b, k)); }
static inline float lim(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float paso(float a, float b, float x) { x = lim((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }

#define NIV 7
typedef struct { int w[NIV], h[NIV]; float x0, y0, p; float *c[NIV]; } Malla;   // c: una capa y sus versiones a la mitad

static float *lee(const char *dir, const char *n, long tam) {
    char r[1024]; snprintf(r, sizeof r, "%s/%s", dir, n);
    FILE *f = fopen(r, "rb"); if (!f) return NULL;
    float *d = malloc(tam * 4); if (fread(d, 4, tam, f) != (size_t)tam) { fprintf(stderr, "%s: tamaño\n", r); exit(1); }
    fclose(f); return d;
}
static int abre(Malla *m, const char *dir, const char *n, int w, int h, float x0, float y0, float p) {
    m->x0 = x0; m->y0 = y0; m->p = p; m->w[0] = w; m->h[0] = h; m->c[0] = lee(dir, n, (long)w * h);
    if (!m->c[0]) return 0;
    for (int k = 1; k < NIV; k++) {
        int W = m->w[k] = m->w[k - 1] / 2, H = m->h[k] = m->h[k - 1] / 2, A = m->w[k - 1];
        float *s = m->c[k - 1], *d = m->c[k] = malloc((size_t)W * H * 4);
        #pragma omp parallel for
        for (int j = 0; j < H; j++) for (int i = 0; i < W; i++)
            d[j * W + i] = 0.25f * (s[2 * j * A + 2 * i] + s[2 * j * A + 2 * i + 1] + s[(2 * j + 1) * A + 2 * i] + s[(2 * j + 1) * A + 2 * i + 1]);
    }
    return 1;
}
static inline float bil(const Malla *m, int k, float x, float y) {
    float e = m->p * (1 << k), u = (x - m->x0) / e - 0.5f + 0.5f / (1 << k), v = (m->y0 - y) / e - 0.5f + 0.5f / (1 << k);
    int W = m->w[k], H = m->h[k];
    u = lim(u, 0, W - 1.001f); v = lim(v, 0, H - 1.001f);
    int i = (int)u, j = (int)v; float a = u - i, b = v - j; const float *c = m->c[k] + (long)j * W + i;
    return (c[0] * (1 - a) + c[1] * a) * (1 - b) + (c[W] * (1 - a) + c[W + 1] * a) * b;
}
// Muestra filtrada según lo que ocupa un píxel (fp, en metros).
static inline float mues(const Malla *m, float x, float y, float fp) {
    float q = fp / m->p; if (q <= 1) return bil(m, 0, x, y);
    float l = log2f(q); if (l > NIV - 1.001f) l = NIV - 1.001f;
    int k = (int)l; float f = l - k;
    return bil(m, k, x, y) * (1 - f) + bil(m, k + 1, x, y) * f;
}
static Malla Zc, Zl, Nc, Nl, Rd, Ru;
static int hay_ruta, ANCHO;
static float cx0, cx1, cy0, cy1;
static inline int dentro(float x, float y) { return x > cx0 && x < cx1 && y > cy0 && y < cy1; }
static inline float alt(float x, float y, float fp) { return mues(dentro(x, y) ? &Zc : &Zl, x, y, fp); }

static inline float azar(int x, int y, int z) {
    uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u + (uint32_t)z * 2147483647u;
    h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return (h & 0xffffff) / 16777216.0f;
}
static float ruido3(float x, float y, float z) {
    int i = (int)floorf(x), j = (int)floorf(y), k = (int)floorf(z); x -= i; y -= j; z -= k;
    x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y); z = z * z * (3 - 2 * z);
    float a = azar(i, j, k) * (1 - x) + azar(i + 1, j, k) * x, b = azar(i, j + 1, k) * (1 - x) + azar(i + 1, j + 1, k) * x;
    float c = azar(i, j, k + 1) * (1 - x) + azar(i + 1, j, k + 1) * x, d = azar(i, j + 1, k + 1) * (1 - x) + azar(i + 1, j + 1, k + 1) * x;
    return (a * (1 - y) + b * y) * (1 - z) + (c * (1 - y) + d * y) * z;
}
static float fbm(float x, float y, float z, int n) {
    float s = 0, a = 0.5f; for (int i = 0; i < n; i++) { s += a * ruido3(x, y, z); x = x * 2.03f + 7.1f; y = y * 2.03f + 3.7f; z = z * 2.03f + 1.3f; a *= 0.5f; }
    return s / (1 - powf(0.5f, n));
}

typedef struct { float t; V o, c; float fov, az, el, fuerza, calor, expo, mar, penacho, ruta, noche, bruma, cierre; } Cuadro;
static V SOL, CSOL, CIELO, HORIZ;

static float sombra(V p, float fp) {
    float s = 1, t = 18;
    for (int i = 0; i < 44; i++) {
        V q = mas(p, por(SOL, t)); if (q.z > 9000) break;
        float d = q.z - alt(q.x, q.y, fp + t * 0.012f);
        if (d < 0) return 0;
        s = fminf(s, 14 * d / t); t += lim(d * 0.45f, 0.10f * t + 6, 420); if (t > 14000) break;
    }
    return lim(s, 0, 1);
}
// La altura del mar de nubes: un mapa por cuadro alrededor de lo que se mira (calcularla en cada paso de cada rayo era lo más caro).
#define NB 1200
static float *NUB, nx0, ny0;
static const float NP = 38;
static void nubes(const Cuadro *q, V F) {
    if (!NUB) NUB = malloc(NB * NB * 4);
    nx0 = q->o.x + F.x * 13000 - NB * NP / 2; ny0 = q->o.y + F.y * 13000 - NB * NP / 2;
    #pragma omp parallel for
    for (int j = 0; j < NB; j++) for (int i = 0; i < NB; i++) {
        float u = nx0 + i * NP + 14 * q->t, v = ny0 + j * NP - 5 * q->t;
        float w = 700 * (fbm(u / 1900 + 40, v / 1900, 2, 2) - 0.5f);   // deformado: sin él, el ruido deja ver su cuadrícula
        NUB[j * NB + i] = q->mar + 640 * (fbm((u + w) / 2300, (v - w) / 2300, q->t * 0.01f, 3) - 0.5f) + 230 * (fbm((u - w) / 520, (v + w) / 520, 5 + q->t * 0.03f, 4) - 0.5f);
    }
}
static inline float tapa(const Cuadro *q, float x, float y) {
    float u = (x - nx0) / NP, v = (y - ny0) / NP; if (u < 0 || v < 0 || u > NB - 1.01f || v > NB - 1.01f) return q->mar;
    int i = (int)u, j = (int)v; float a = u - i, b = v - j, *c = NUB + j * NB + i;
    return (c[0] * (1 - a) + c[1] * a) * (1 - b) + (c[NB] * (1 - a) + c[NB + 1] * a) * b;
}
static V cielo(const Cuadro *q, V d) {
    float a = lim(d.z, -0.05f, 1), g = powf(1 - lim(a, 0, 1), 5);
    V c = mix3(CIELO, HORIZ, g * 0.9f);
    float s = fmaxf(pe(d, SOL), 0);
    c = mas(c, por(CSOL, (0.10f * powf(s, 6) + 0.35f * powf(s, 60)) * (1 - q->noche)));
    if (q->noche > 0.01f && d.z > 0) {
        float u = atan2f(d.x, d.y) * 260, v = asinf(d.z) * 260; int i = (int)floorf(u), j = (int)floorf(v);
        float h = azar(i, j, 9); if (h > 0.985f) {
            float dx = u - i - 0.2f - 0.6f * azar(i, j, 3), dy = v - j - 0.2f - 0.6f * azar(i, j, 4), b = (h - 0.985f) / 0.015f;
            c = mas(c, por(v3(0.9f, 0.95f, 1.1f), q->noche * (0.15f + 1.6f * b * b) * expf(-(dx * dx + dy * dy) * 60)));
        }
    }
    return c;
}
static V rayo(const Cuadro *q, V o, V d, float pix, float cima) {
    float t = 5, tp = 5, tmax = 65000; int dio = 0;
    if (o.z > 9200 && d.z < 0) t = tp = (o.z - 9200) / -d.z;
    for (int i = 0; i < 520 && t < tmax; i++) {
        V p = mas(o, por(d, t)); if (p.z > 9200 && d.z >= 0) break;
        float dz = p.z - alt(p.x, p.y, t * pix);
        if (dz < 0.0004f * t) { dio = 1; break; }
        tp = t; t += lim(dz * 0.36f, 0.0012f * t + 0.6f, 900);
    }
    V col; float tf = tmax;
    if (dio) {
        for (int i = 0; i < 9; i++) { float m = 0.5f * (tp + t); V p = mas(o, por(d, m)); if (p.z < alt(p.x, p.y, m * pix)) t = m; else tp = m; }
        tf = t; V p = mas(o, por(d, t)); float fp = t * pix; int c = dentro(p.x, p.y);
        float e = fmaxf(c ? 3.0f : 26.0f, fp * 1.1f);
        V n = uni(v3(alt(p.x - e, p.y, fp) - alt(p.x + e, p.y, fp), alt(p.x, p.y - e, fp) - alt(p.x, p.y + e, fp), 2 * e));
        // Lo abierto que está el punto al cielo (y no metido en un canal).
        float h = alt(p.x, p.y, fp), ta = 0; const float R[2] = {70, 260};
        for (int k = 0; k < 2; k++) for (int j = 0; j < 4; j++) {
            float a = j * 1.5708f + k * 0.785f, r = R[k]; ta += fmaxf(0, (alt(p.x + r * cosf(a), p.y + r * sinf(a), fmaxf(fp, r * 0.3f)) - h) / r - 0.15f);
        }
        float ab = expf(-ta * 0.33f);
        // Material: nieve o roca (con la banda amarilla del Everest entre 8.200 y 8.500 m).
        float nv = mues(c ? &Nc : &Nl, p.x, p.y, fp), g2 = fbm(p.x / 190, p.y / 190, p.z / 60, 2), zi = p.z + 0.10f * p.y + 9 * g2;
        float emp = paso(0.16f, 0.46f, 1 - n.z), ce = 1 - paso(5, 20, fp);
        float est = fbm(p.x / 95, p.y / 95, zi / 7.5f, 4) - 0.5f, gr = fbm(p.x / 6.5f, p.y / 6.5f, p.z / 4.5f, 3) - 0.5f;
        // Canales: vetas que bajan por la ladera, a lo ancho de la cara (x en la norte, y en la este).
        float e2 = 45, ax = fabsf(alt(p.x - e2, p.y, e2) - alt(p.x + e2, p.y, e2)), ay = fabsf(alt(p.x, p.y - e2, e2) - alt(p.x, p.y + e2, e2)), wy = ay * ay / (ax * ax + ay * ay + 1);
        float can = wy * fbm(p.x / 19 + 1.6f * est, p.z / 210, 3, 4) + (1 - wy) * fbm(p.y / 19 + 1.6f * est, p.z / 210, 8, 4) - 0.5f;
        float val = nv - 0.17f * 1.6f * emp * paso(7000, 8000, p.z) + 0.14f * (g2 - 0.5f) + emp * ce * (0.80f * est + 0.95f * can + 0.40f * gr) + (1 - emp) * 0.12f * ce * gr;
        float s = 0.60f * paso(0.42f, 0.58f, val) + 0.40f * paso(0.18f, 0.82f, val);   // y algo de nieve posada, sin borde
        float vet = 0.65f * fbm(p.x / 300, p.y / 300, zi / 11.0f, 3) + 0.35f * (0.5f + ce * gr);
        V roca = v3(0.150f, 0.138f, 0.135f);
        float ban = paso(8170, 8230, p.z + 60 * (g2 - 0.5f)) * (1 - paso(8470, 8530, p.z + 60 * (g2 - 0.5f)));
        roca = mix3(roca, v3(0.165f, 0.160f, 0.165f), paso(8480, 8540, p.z)); roca = mix3(roca, v3(0.33f, 0.255f, 0.165f), 0.70f * ban);
        roca = por(roca, 0.35f + 1.3f * vet);
        V a = mix3(roca, v3(0.80f, 0.85f, 0.92f), s);
        float nl = fmaxf(pe(n, SOL), 0), so = nl > 0.001f ? sombra(mas(p, por(n, fmaxf(2.5f, fp))), fp) : 0;
        nl = nl * (1 - 0.25f * s) + 0.25f * s * lim((pe(n, SOL) + 0.4f) / 1.4f, 0, 1);
        V amb = mas(por(CIELO, (0.55f + 0.45f * n.z) * 1.9f), por(HORIZ, 0.22f * (0.6f - 0.4f * n.z)));
        amb = mas(amb, por(CSOL, 0.035f * (1 - n.z * 0.5f)));
        col = mul(a, mas(por(CSOL, nl * so), por(amb, ab)));
        if (hay_ruta && q->ruta > 0 && c) {
            float dd = mues(&Rd, p.x, p.y, 0), uu = mues(&Ru, p.x, p.y, 0), an = fmaxf(2.0f, 0.0060f * ANCHO * fp);   // unos 13 px de 1080
            float k = (1 - paso(an * 0.7f, an * 1.25f, dd)) * (1 - paso(q->ruta - 0.004f, q->ruta + 0.004f, uu));
            col = mix3(col, por(v3(2.9f, 0.092f, 0.020f), 1.0f / q->expo), k);   // #ff5e1a, deshecha la curva final
        }
        // Aire: lo lejano se va hacia el color del horizonte.
        float T = expf(-t / 38000 * (1 + q->bruma)); V in = mas(por(HORIZ, 0.75f), por(CSOL, 0.10f * powf(fmaxf(pe(d, SOL), 0), 5)));
        col = mas(por(col, T), por(in, 1 - T));
    } else col = cielo(q, d);

    // El penacho: la nieve que el viento del oeste arranca de la cima.
    if (q->penacho > 0) {
        V w = uni(v3(0.93f, -0.32f, 0.10f)), s0 = v3(0, 0, cima); float t0 = pe(mas(s0, por(o, -1)), d), T = 1, L = 0;
        float a0 = fmaxf(t0 - 1500, 5), a1 = fminf(t0 + 1500, tf);
        if (a1 > a0) {
            float dt = (a1 - a0) / 46;
            for (int i = 0; i < 46; i++) {
                V p = mas(o, por(d, a0 + (i + 0.5f) * dt)), r = mas(p, por(s0, -1)); float u = pe(r, w); if (u < -30 || u > 2600) continue;
                V tr = mas(r, por(w, -u)); float an = 26 + 0.17f * u, rr = pe(tr, tr) / (an * an); if (rr > 6) continue;
                float ww = 60 * (ruido3((p.x - 21 * q->t) / 190, p.y / 190, p.z / 120) - 0.5f), f = fbm((p.x - 21 * q->t + ww) / 125, (p.y + 7 * q->t - ww) / 125, (p.z + ww) / 58 - 0.12f * q->t, 5);
                float de = expf(-rr) * expf(-u / 760) * paso(-25, 70, u) * paso(0.36f, 0.72f, f + 0.12f * expf(-u / 200)) * q->penacho;
                float k = expf(-de * dt * 0.010f); L += T * (1 - k); T *= k;
            }
            col = mas(por(col, T), por(mas(por(CSOL, 0.42f), por(mas(CIELO, HORIZ), 0.42f)), L));
        }
    }
    // El mar de nubes.
    if (q->mar > 0) {
        float hi = q->mar + 420, a0 = o.z > hi ? (d.z < -1e-4f ? (o.z - hi) / -d.z : 1e9f) : 20, a1 = fminf(tf, a0 + 16000), T = 1; V S = v3(0, 0, 0);
        if (a1 > a0) {
            int N = 40; float r = powf((a1 + 400) / (a0 + 400), 1.0f / N), ta = a0;
            for (int i = 0; i < N && T > 0.02f; i++) {
                float tb = (ta + 400) * r - 400, tm = 0.5f * (ta + tb); V p = mas(o, por(d, tm)); float Z = tapa(q, p.x, p.y), hon = Z - p.z;
                if (hon > 0) {
                    float k = expf(-lim(hon / 130, 0.05f, 1.6f) * (tb - ta) * 0.0042f);
                    float cara = lim(0.5f + (Z - tapa(q, p.x + SOL.x * 260, p.y + SOL.y * 260)) / 170, 0, 1);
                    V c = mas(por(CSOL, 0.10f + 0.40f * cara * expf(-hon / 420)), por(mas(CIELO, por(HORIZ, 0.8f)), 0.50f));
                    float A = expf(-tm / 42000); c = mas(por(c, A), por(HORIZ, 0.75f * (1 - A)));
                    S = mas(S, por(c, T * (1 - k))); T *= k;
                }
                ta = tb;
            }
            col = mas(por(col, T), S);
        }
    }
    return col;
}
// Las nubes que cierran el paso (cierre de 0 a 1): tres capas delante de la cámara, en coordenadas de pantalla (sx de −1 a 1), que
// entran por la derecha (el viento del oeste, visto desde el norte). Así la cámara puede cambiar de sitio con todo tapado.
static float cierra(const Cuadro *q, float sx, float sy, V *col) {
    float T = 1, e = q->cierre; V S = v3(0, 0, 0);
    for (int k = 0; k < 3 && T > 0.003f; k++) {
        float z = 1.5f - 0.35f * k, u = sx * z + q->t * (0.10f + 0.05f * k) + 11 * k, v = sy * z - q->t * 0.012f + 5 * k;
        float w = fbm(u * 1.3f, v * 1.3f, 3 + k, 3) - 0.5f, n = fbm(u * 1.7f + 1.4f * w, v * 2.1f - 1.1f * w, 0.5f * k + q->t * 0.06f, 6);
        float c = e * (1.62f - 0.10f * k) - 0.62f + 0.20f * sx * (1 - e) + 0.9f * paso(0.7f, 1, e);
        float a = paso(0.62f - c, 0.98f - c, n + 0.10f * w);
        float l = paso(0.30f, 0.78f, n + 0.45f * w + 0.16f * sy + 0.02f) * (1 - 0.62f * paso(0.35f, 1, e));   // cerradas, son grises
        V x = mix3(mas(por(CIELO, 0.95f), por(HORIZ, 0.26f)), mas(por(CSOL, 0.17f), por(HORIZ, 0.62f)), l);
        float g = (x.x + x.y + x.z) / 3 * (1 - 0.18f * e); x = mix3(x, v3(0.97f * g, g, 1.05f * g), 0.85f * paso(0.2f, 0.9f, e));
        S = mas(S, por(x, T * a)); T *= 1 - a;
    }
    *col = S; return T;
}
static inline float curva(float x) { x = fmaxf(0, x); return lim((x * (2.51f * x + 0.03f)) / (x * (2.43f * x + 0.59f) + 0.14f), 0, 1); }

// El color de una muestra del píxel (i, j), ya con la curva final.
static V muestra(const Cuadro *q, int i, int j, int k, int M, int W, int H, float th, float pix, float cima, V F, V D, V U) {
    static const float JX[4] = {0.125f, 0.625f, 0.375f, 0.875f}, JY[4] = {0.625f, 0.125f, 0.875f, 0.375f};
    float jx = M == 1 ? 0.5f : JX[k], jy = M == 1 ? 0.5f : JY[k], a = (2 * (i + jx) / W - 1) * th, b = (1 - 2 * (j + jy) / H) * th * H / W;
    V c, nu = v3(0, 0, 0); float T = q->cierre > 0 ? cierra(q, a / th, b / th, &nu) : 1;
    c = T > 0.003f ? por(rayo(q, q->o, uni(mas(F, mas(por(D, a), por(U, b)))), pix, cima), T) : v3(0, 0, 0); c = por(mas(c, nu), q->expo);
    return v3(curva(c.x), curva(c.y), curva(c.z));
}
// ¿Cambia la primera muestra con respecto a las de al lado (unos 3 niveles de 255)?
static int borde(const V *luz, int i, int j, int W, int H) {
    const float *a = &luz[(long)j * W + i].x;
    static const int DI[8] = {1, -1, 0, 0, 1, -1, 1, -1}, DJ[8] = {0, 0, 1, -1, 1, -1, -1, 1};
    for (int n = 0; n < 8; n++) {
        int x = i + DI[n], y = j + DJ[n]; if (x < 0 || y < 0 || x >= W || y >= H) continue;
        const float *b = &luz[(long)y * W + x].x;
        for (int k = 0; k < 3; k++) if (fabsf(sqrtf(a[k]) - sqrtf(b[k])) > 0.012f) return 1;
    }
    return 0;
}

int main(int na, char **ar) {
    if (na < 5) { fprintf(stderr, "relieve carpeta ancho alto muestras < cuadros.txt > cuadros.rgb\n"); return 1; }
    const char *dir = ar[1]; int W = atoi(ar[2]), H = atoi(ar[3]), M = atoi(ar[4]);
    char r[1024]; snprintf(r, sizeof r, "%s/mallas.txt", dir); FILE *f = fopen(r, "r"); if (!f) { perror(r); return 1; }
    int w[2], h[2]; float x0[2], y0[2], p[2];
    for (int i = 0; i < 2; i++) if (fscanf(f, "%d %d %f %f %f", w + i, h + i, x0 + i, y0 + i, p + i) != 5) return 1;
    fclose(f);
    abre(&Zl, dir, "lejos.f32", w[0], h[0], x0[0], y0[0], p[0]); abre(&Nl, dir, "lejos_nieve.f32", w[0], h[0], x0[0], y0[0], p[0]);
    abre(&Zc, dir, "cerca.f32", w[1], h[1], x0[1], y0[1], p[1]); abre(&Nc, dir, "cerca_nieve.f32", w[1], h[1], x0[1], y0[1], p[1]);
    hay_ruta = abre(&Rd, dir, "ruta_dist.f32", w[1], h[1], x0[1], y0[1], p[1]) && abre(&Ru, dir, "ruta_u.f32", w[1], h[1], x0[1], y0[1], p[1]);
    cx0 = x0[1] + 12; cx1 = x0[1] + (w[1] - 5) * p[1]; cy1 = y0[1] - 12; cy0 = y0[1] - (h[1] - 5) * p[1];
    float cima = alt(0, 0, 0);
    uint8_t *im = malloc((size_t)W * H * 3); Cuadro q; char lin[1024];
    V *luz = malloc((size_t)W * H * sizeof(V)); ANCHO = W;
    while (fgets(lin, sizeof lin, stdin)) {
        if (sscanf(lin, "%f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f", &q.t, &q.o.x, &q.o.y, &q.o.z, &q.c.x, &q.c.y, &q.c.z, &q.fov, &q.az, &q.el,
                   &q.fuerza, &q.calor, &q.expo, &q.mar, &q.penacho, &q.ruta, &q.noche, &q.bruma, &q.cierre) != 19) continue;
        float az = q.az * 0.0174533f, el = q.el * 0.0174533f; SOL = v3(sinf(az) * cosf(el), cosf(az) * cosf(el), sinf(el));
        CSOL = por(mix3(v3(1.0f, 0.97f, 0.93f), v3(1.0f, 0.56f, 0.26f), q.calor), q.fuerza);
        CIELO = mix3(v3(0.026f, 0.066f, 0.155f), v3(0.006f, 0.011f, 0.028f), q.noche);
        HORIZ = mix3(mix3(v3(0.25f, 0.36f, 0.52f), v3(0.62f, 0.40f, 0.29f), q.calor * 0.70f), v3(0.022f, 0.036f, 0.070f), q.noche);
        V F = uni(mas(q.c, por(q.o, -1))); if (q.mar > 0) nubes(&q, F);
        V D = uni(cruz(F, v3(0, 0, 1))), U = cruz(D, F); float th = tanf(q.fov * 0.00872665f), pix = 2 * th / W;
        // La primera muestra, en todos los píxeles; las demás, solo donde hay un borde (el cielo y las nubes no las necesitan).
        for (int pasada = 0; pasada < 2; pasada++) {
            #pragma omp parallel for schedule(dynamic, 8)
            for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) {
                V *z = luz + (long)j * W + i, c = *z; int n = 1;
                if (pasada == 0) *z = muestra(&q, i, j, 0, M, W, H, th, pix, cima, F, D, U);
                else {
                    if (M > 1 && borde(luz, i, j, W, H)) for (; n < M; n++) c = mas(c, muestra(&q, i, j, n, M, W, H, th, pix, cima, F, D, U));
                    uint8_t *o = im + 3 * ((long)j * W + i); const float *v = &c.x;
                    for (int k = 0; k < 3; k++) o[k] = (uint8_t)lim(powf(v[k] / n, 1 / 2.2f) * 255 + 0.5f * (azar(i, j, (int)(q.t * 60) + k) - 0.5f) + 0.5f, 0, 255);
                }
            }
        }
        fwrite(im, 1, (size_t)W * H * 3, stdout); fflush(stdout);
    }
    return 0;
}
