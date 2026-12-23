// La Tierra vista desde el espacio, con las quince repúblicas de la Unión Soviética encendidas en rojo, cada una con su interruptor (r1 a r15), y una estación
// que da vueltas a 390 km (Serguéi Krikaliov, corto 42). Kilómetros, con el centro de la Tierra en el origen: el punto (lon, lat) mira a la cámara (hacia −y) y
// el norte queda arriba (z). También lleva una ruta por mar (Juan Manuel Ballestero, corto 44: de Porto Santo a Mar del Plata). «datos», en el JSON: la carpeta que escribe canales/supervivencia/cortos/42-krikaliov/tierra.py.
#define CAMPOS(X) \
    X(ox, 0) X(oy, -20000) X(oz, 0) X(cx, 0) X(cy, 0) X(cz, 0) X(fov, 30) X(giro, 0) X(expo, 1) \
    X(lon, 80) X(lat, 40)          /* el punto de la Tierra que mira a la cámara */ \
    X(solaz, 60) X(solel, 35)      /* de dónde viene el sol: grados a la derecha de la cámara y hacia arriba */ \
    X(dia, 1) X(luces, 1) X(aire, 1) X(estrellas, 1) \
    X(rojo, 1)                     /* la fuerza del rojo, en todas */ \
    X(r1, 1) X(r2, 1) X(r3, 1) X(r4, 1) X(r5, 1) X(r6, 1) X(r7, 1) X(r8, 1) X(r9, 1) X(r10, 1) X(r11, 1) X(r12, 1) X(r13, 1) X(r14, 1) X(r15, 1) \
    X(front, 0)                    /* las fronteras entre las quince, en blanco */ \
    X(filo, 1)                     /* el borde de luz de lo que sigue encendido */ \
    X(vuelta, -1) X(nodo, 40) X(estela, 0.3) X(mir, 1)   /* la estación: en qué vuelta va (−1: no está), dónde cruza el ecuador la primera, cuánta estela deja y su brillo */ \
    X(ruta, -1) X(falta, 0)        /* la ruta por mar: cuánto lleva recorrido, de 0 a 1 (−1: no está), y el brillo de los puntos de lo que le falta */
#include "base.h"

#define RT 6371.0f
#define NR 16384
static float LUZ8[256], L0, B1, KG; static uint8_t *TODO, *DIA, *MAR, *NOC, *REL, *REL2, *ID, *BOR, *VEC; static int IW, IH;
static V ESTE, CARA, NORTE, SOL; static float R[17];
#define PG 8                       // el resplandor del país, en una rejilla de 8 puntos por grado que se rehace en cada cuadro
static uint8_t *GID; static float *GL; static int GW, GH;

static uint8_t *lee(const char *n, size_t k) {
    char f[1024]; snprintf(f, sizeof f, "%s/%s", getenv("MAQUETA_DATOS"), n); FILE *a = fopen(f, "rb"); if (!a) { fprintf(stderr, "no está %s\n", f); exit(1); }
    uint8_t *p = malloc(k); if (fread(p, 1, k, a) != k) { fprintf(stderr, "%s: corto\n", f); exit(1); } fclose(a); return p;
}
static void inicia(void) {
    for (int i = 0; i < 256; i++) LUZ8[i] = powf(i / 255.0f, 2.2f);
    char f[1024]; snprintf(f, sizeof f, "%s/globo.txt", getenv("MAQUETA_DATOS")); FILE *a = fopen(f, "r"); if (!a || fscanf(a, "%f %f %f %d %d", &L0, &B1, &KG, &IW, &IH) != 5) { fprintf(stderr, "no está %s\n", f); exit(1); } fclose(a);
    TODO = lee("todo.rgb", 4096L * 2048 * 3); DIA = lee("dia.rgb", 4096L * 2048 * 3); MAR = lee("mar.rgb", 4096L * 2048 * 3); NOC = lee("noche.rgb", 4096L * 2048 * 3); REL = lee("relieve.g", (size_t)NR * NR / 2);
    REL2 = malloc((size_t)NR / 4 * NR / 8);   // el relieve de lejos, a la cuarta parte: el fino, visto entero, sale a motas
    for (int j = 0; j < NR / 8; j++) for (int i = 0; i < NR / 4; i++) { int m = 0; for (int b = 0; b < 4; b++) for (int a = 0; a < 4; a++) m += REL[(size_t)(j * 4 + b) * NR + i * 4 + a]; REL2[(size_t)j * NR / 4 + i] = m / 16; }
    ID = lee("id.g", (size_t)IW * IH); BOR = lee("borde.g", (size_t)IW * IH); VEC = lee("vecino.g", (size_t)IW * IH);
    int p = (int)KG / PG; GW = IW / p; GH = IH / p; GID = malloc(GW * GH); GL = malloc(4L * GW * GH); for (int j = 0; j < GH; j++) for (int i = 0; i < GW; i++) GID[j * GW + i] = ID[(size_t)(j * p + p / 2) * IW + i * p + p / 2];
}
static V tex3(const uint8_t *T, int W, int H, float u, float v) {   // bilineal, en luz
    float x = u * W - 0.5f, y = v * H - 0.5f; int i = (int)floorf(x), j = (int)floorf(y); x -= i; y -= j; int i1 = (i + 1 + W) % W, j1 = j + 1 < H ? j + 1 : H - 1; i = (i + W) % W; if (j < 0) j = 0;
    const uint8_t *a = T + 3 * ((long)j * W + i), *b = T + 3 * ((long)j * W + i1), *c = T + 3 * ((long)j1 * W + i), *d = T + 3 * ((long)j1 * W + i1); float o[3];
    for (int k = 0; k < 3; k++) o[k] = (LUZ8[a[k]] * (1 - x) + LUZ8[b[k]] * x) * (1 - y) + (LUZ8[c[k]] * (1 - x) + LUZ8[d[k]] * x) * y; return v3(o[0], o[1], o[2]);
}
static float tex1(const uint8_t *T, int W, int H, float x, float y) {   // x, y: en puntos de la imagen
    x -= 0.5f; y -= 0.5f; int i = (int)floorf(x), j = (int)floorf(y); x -= i; y -= j; int i1 = i + 1 < W ? i + 1 : W - 1, j1 = j + 1 < H ? j + 1 : H - 1; if (i < 0) i = 0; if (j < 0) j = 0;
    return (T[(long)j * W + i] * (1 - x) + T[(long)j * W + i1] * x) * (1 - y) + (T[(long)j1 * W + i] * (1 - x) + T[(long)j1 * W + i1] * x) * y;
}
static float tex1f(float x, float y) {   // la rejilla del resplandor
    x = lim(x - 0.5f, 0, GW - 1.001f); y = lim(y - 0.5f, 0, GH - 1.001f); int i = (int)x, j = (int)y; x -= i; y -= j; const float *p = GL + (long)j * GW + i; return fmaxf(0, (p[0] * (1 - x) + p[1] * x) * (1 - y) + (p[GW] * (1 - x) + p[GW + 1] * x) * y);   // la suma corrida deja algún −1e-7
}
static int cual(float x, float y) {   // qué hay en ese punto: de los cuatro vecinos, el que más pesa (así el borde no sale a escalones)
    x -= 0.5f; y -= 0.5f; int i = (int)floorf(x), j = (int)floorf(y); x -= i; y -= j; if (i < 0 || j < 0 || i + 1 >= IW || j + 1 >= IH) return 0;
    const uint8_t *p = ID + (size_t)j * IW + i; int k[4] = {p[0], p[1], p[IW], p[IW + 1]}; if (k[0] == k[1] && k[0] == k[2] && k[0] == k[3]) return k[0];
    float w[4] = {(1 - x) * (1 - y), x * (1 - y), (1 - x) * y, x * y}, m = -1; int o = 0; for (int a = 0; a < 4; a++) { float s = 0; for (int b = 0; b < 4; b++) if (k[b] == k[a]) s += w[b]; if (s > m) { m = s; o = k[a]; } } return o;
}
static V mundo(float lon, float lat, float r) {   // un sitio de la Tierra, en la escena
    float a = lon * 0.0174533f, b = lat * 0.0174533f; V e = v3(cosf(b) * cosf(a), cosf(b) * sinf(a), sinf(b)); return por(v3(pe(e, ESTE), -pe(e, CARA), pe(e, NORTE)), r);
}
static int tapado(V p) {   // ¿lo tapa la Tierra?
    V d = men(p, CAM); float l = lar(d); d = por(d, 1 / l); float b = pe(CAM, d), c = pe(CAM, CAM) - RT * RT, h = b * b - c; return h > 0 && -b - sqrtf(h) > 0 && -b - sqrtf(h) < l;
}
static V estacion(const Cuadro *q, float v) {   // por dónde pasa: 51,6 grados de inclinación y 15,6 vueltas al día
    float u = 6.2831853f * v, i = 51.6f * 0.0174533f; return mundo(q->nodo + atan2f(cosf(i) * sinf(u), cosf(u)) / 0.0174533f - 360.0f / 15.6f * v, asinf(sinf(i) * sinf(u)) / 0.0174533f, RT + 390);
}
static const struct { const char *n; float lon, lat; } SITIO[] = {{"Rusia", 94, 62}, {"Ucrania", 31.4f, 49}, {"Bielorrusia", 28.2f, 53.4f}, {"Kazajistan", 67, 48.3f}, {"Uzbekistan", 63.5f, 41.6f}, {"Turkmenistan", 59, 39.2f}, {"Kirguistan", 74.5f, 41.5f}, {"Tayikistan", 71, 38.6f},
    {"Georgia", 43.6f, 42.1f}, {"Armenia", 45, 40.2f}, {"Azerbaiyan", 47.8f, 40.3f}, {"Moldavia", 28.5f, 47.2f}, {"Estonia", 25.6f, 58.7f}, {"Letonia", 25, 56.9f}, {"Lituania", 24, 55.3f}, {"PortoSanto", -16.33f, 33.05f}, {"CaboVerde", -23.8f, 15.6f}, {"Pecio", -23.6f, 11.6f}, {"Ecuador", -28.0f, 0}, {"Vitoria", -40.3f, -20.3f}, {"MarDelPlata", -57.55f, -38.0f}, {"Moscu", 37.6f, 55.75f}, {"Baikonur", 63.3f, 45.95f}, {"Leningrado", 30.3f, 59.9f}};
static void suaviza(float *a, int n, int paso_, int r, float *b) {   // media de 2r + 1 puntos, de punta a punta
    float s = a[0] * r; for (int i = 0; i <= r; i++) s += a[(i < n ? i : n - 1) * (long)paso_]; for (int i = 0; i < n; i++) { b[i] = s / (2 * r + 1); s += a[(i + r + 1 < n ? i + r + 1 : n - 1) * (long)paso_] - a[(i - r > 0 ? i - r : 0) * (long)paso_]; } for (int i = 0; i < n; i++) a[i * (long)paso_] = b[i];
}
static void resplandor(float rojo) {
    #pragma omp parallel
    { float *b = malloc(4L * (GW + GH));
      #pragma omp for
      for (int j = 0; j < GH; j++) { float *f = GL + (long)j * GW; for (int i = 0; i < GW; i++) f[i] = R[GID[(long)j * GW + i]] * rojo; float c = fmaxf(cosf((B1 - (j + 0.5f) / PG) * 0.0174533f), 0.2f); for (int k = 0; k < 3; k++) suaviza(f, GW, 1, (int)(0.42f * PG / c + 0.5f), b); }
      #pragma omp for
      for (int i = 0; i < GW; i++) for (int k = 0; k < 3; k++) suaviza(GL + i, GH, GW, (int)(0.42f * PG + 0.5f), b);
      free(b); }
}
static const float RUTA[][2] = {{-16.33f, 33.05f}, {-19.0f, 28.5f}, {-22.5f, 22.0f}, {-24.6f, 16.6f}, {-24.2f, 12.0f}, {-25.0f, 5.0f}, {-28.5f, -1.0f}, {-33.0f, -9.5f}, {-37.2f, -17.0f}, {-38.6f, -21.6f}, {-43.5f, -25.2f}, {-48.0f, -28.6f}, {-52.4f, -34.6f}, {-55.6f, -36.6f}, {-57.45f, -38.0f}};   // aproximada: las escalas, las que él contó
#define NRUTA ((int)(sizeof RUTA / sizeof *RUTA))
static V enruta(float k) {   // un punto de la ruta, de 0 a 1 (Catmull-Rom entre sus sitios)
    float x = lim(k, 0, 1) * (NRUTA - 1); int i = (int)x; if (i > NRUTA - 2) i = NRUTA - 2; x -= i; const float *a = RUTA[i ? i - 1 : 0], *b = RUTA[i], *c = RUTA[i + 1], *d = RUTA[i + 2 < NRUTA ? i + 2 : NRUTA - 1]; float o[2];
    for (int j = 0; j < 2; j++) o[j] = 0.5f * (2 * b[j] + (c[j] - a[j]) * x + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * x * x + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * x * x * x);
    return mundo(o[0], o[1], RT + 14);
}
static void prepara(Cuadro *q) {
    float a = q->lon * 0.0174533f, b = q->lat * 0.0174533f; ESTE = v3(-sinf(a), cosf(a), 0); CARA = v3(cosf(b) * cosf(a), cosf(b) * sinf(a), sinf(b)); NORTE = v3(-sinf(b) * cosf(a), -sinf(b) * sinf(a), cosf(b));
    float sa = q->solaz * 0.0174533f, se = q->solel * 0.0174533f; SOL = v3(sinf(sa) * cosf(se), -cosf(sa) * cosf(se), sinf(se)); const float *r = &q->r1; R[0] = R[16] = 0; for (int i = 0; i < 15; i++) R[i + 1] = r[i];
    resplandor(q->rojo);
    for (unsigned i = 0; i < sizeof SITIO / sizeof *SITIO; i++) punto(SITIO[i].n, mundo(SITIO[i].lon, SITIO[i].lat, RT));
    if (q->ruta >= 0) {
        const int n = 280; V z = enruta(0);
        for (int i = 1; i <= n; i++) { float k = (float)i / n; V e = enruta(k); int va = k <= q->ruta; if (!tapado(e) && !tapado(z)) { if (va) { tramo(z, e, 0, 5.5f, v3(1.0f, 0.30f, 0.05f), 0, 0); } else if (q->falta > 0 && i % 4 < 2) tramo(z, e, 0, 3.0f, por(v3(0.95f, 0.92f, 0.86f), q->falta), 0, 0); } z = e; }
        V p = enruta(q->ruta); punto("barquito", p); if (!tapado(p)) { halo(p, por(v3(1.0f, 0.97f, 0.90f), 3.0f), 30, 9); halo(p, por(v3(1.0f, 0.42f, 0.12f), 0.7f), 130, 34); }
    }
    if (q->vuelta >= 0) {
        V p = estacion(q, q->vuelta), z = p; punto("mir", p); int n = 240;
        for (int i = 1; i <= n; i++) {   // la estela, a trozos: se afina y se apaga; lo que pasa por detrás de la Tierra no se ve
            float v = q->vuelta - q->estela * i / n; if (v < 0) break; V e = estacion(q, v); float k = 1 - (float)i / n; if (!tapado(e) && !tapado(z)) { tramo(z, e, 0, 1.2f + 4.2f * k, por(v3(1.0f, 0.93f, 0.80f), 0.25f + 1.5f * k), 0, 0); if (i % 3 == 0) halo(e, por(v3(0.55f, 0.75f, 1.0f), 0.16f * k * k * q->mir), 40, 9); } z = e;
        }
        if (!tapado(p)) { halo(p, por(v3(1.0f, 0.98f, 0.92f), 3.4f * q->mir), 34, 8); halo(p, por(v3(0.50f, 0.68f, 1.0f), 0.55f * q->mir), 150, 34); }
    }
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    float b = pe(o, d), h = b * b - pe(o, o) + RT * RT; V c = v3(0, 0, 0);
    if (h <= 0 || -b - sqrtf(h) < 0) {   // el cielo: estrellas y, junto al borde, el aire
        float m = b < 0 ? sqrtf(fmaxf(0, pe(o, o) - b * b)) - RT : 1e6f; V n = uni(mas(o, por(d, -b))); float s = paso(-0.45f, 0.7f, pe(n, SOL)), k = expf(-m / 95) * q->aire;
        if (q->estrellas > 0) { float x = atan2f(d.x, -d.y) * 230, y = asinf(lim(d.z, -1, 1)) * 230; int i = (int)floorf(x), j = (int)floorf(y); float e = azar(i, j, 5); if (e > 0.978f) { x -= i + 0.3f + 0.4f * azar(i, j, 6); y -= j + 0.3f + 0.4f * azar(i, j, 7); c = por(v3(0.85f, 0.9f, 1.0f), q->estrellas * 0.7f * powf((e - 0.978f) / 0.022f, 2) * expf(-(x * x + y * y) * 60)); } }
        return mas(c, por(v3(0.16f, 0.42f, 1.0f), k * (0.10f + 0.95f * s)));
    }
    float t = -b - sqrtf(h); *prof = t; V n = por(mas(o, por(d, t)), 1 / RT), e = mas(mas(por(ESTE, n.x), por(CARA, -n.y)), por(NORTE, n.z));
    float lon = atan2f(e.y, e.x) / 0.0174533f, lat = asinf(lim(e.z, -1, 1)) / 0.0174533f, u = lon / 360 + 0.5f, v = 0.5f - lat / 180, nl = pe(n, SOL), luz = paso(-0.12f, 0.55f, nl), co = fmaxf(0, -pe(d, n));
    float x = ((lon < L0 ? lon + 360 : lon) - L0) * KG, y = (B1 - lat) * KG; int fino = x > 1 && y > 1 && x < IW - 1 && y < IH - 1, k = fino ? cual(x, y) : 0;   // el mapa fino: qué país es y dónde acaba
    float g = fmaxf(pix * t / 111.2f / fmaxf(co, 0.30f), 0.004f), le = paso(0.7f, 2.4f, g * NR / 360);   // g: los grados que mide un píxel
    float som = mezcla(tex1(REL, NR, NR / 2, u * NR, v * NR / 2), tex1(REL2, NR / 4, NR / 8, u * NR / 4, v * NR / 8), le) / 128.0f; V z = tex3(!fino ? TODO : k ? DIA : MAR, 4096, 2048, u, v), w = tex3(NOC, 4096, 2048, u, v);
    float l = 0.3f * z.x + 0.5f * z.y + 0.2f * z.z; z = mix3(z, v3(l, l, l), 0.30f);
    c = por(z, q->dia * (0.035f + 0.85f * luz) * som); c = mas(c, por(v3(1.0f, 0.66f, 0.30f), q->luces * 1.5f * (1 - luz) * powf(fmaxf(0, 0.4f * w.x + 0.4f * w.y - 0.012f), 1.1f)));
    if (fino) {
        float bo = tex1(BOR, IW, IH, x, y) * 0.01f, r = k < 16 ? R[k] * q->rojo : 0;   // bo: grados hasta la frontera
        if (r < 1) c = mas(c, por(v3(1.0f, 0.10f, 0.04f), 0.62f * (1 - r) * q->filo * powf(tex1f(x * PG / KG, y * PG / KG), 1.25f)));   // el resplandor de lo que sigue encendido
        if (k && k < 16) {
            float f = 4 * R[k] * (1 - R[k]), v2 = R[VEC[(size_t)(int)y * IW + (int)x]] * q->rojo, d2 = fmaxf(0, r - v2);   // d2: al otro lado ya está apagado
            V ro = por(v3(0.80f, 0.030f, 0.018f), (0.34f + 0.42f * sqrtf(l)) * powf(som, 1.35f) * (0.72f + 0.38f * luz)); c = mix3(c, ro, r * 0.97f);
            c = mas(c, por(v3(1.0f, 0.12f, 0.045f), q->filo * (0.12f * r + 0.22f * d2) * expf(-bo / 0.50f))); c = mas(c, por(v3(1.0f, 0.42f, 0.16f), f * 0.20f));
            c = mas(c, por(v3(1.0f, 0.34f, 0.17f), d2 * q->filo * 1.25f * (1 - paso(0.8f * g, 2.2f * g, bo)))); c = mix3(c, v3(0.92f, 0.90f, 0.86f), 0.92f * q->front * (1 - paso(1.0f * g, 2.2f * g, bo)));
        }
    }
    float fr = powf(1 - co, 3.2f); return mix3(c, por(v3(0.20f, 0.50f, 1.0f), 0.08f + 0.80f * paso(-0.35f, 0.7f, nl)), lim(fr * 0.85f * q->aire, 0, 1));
}
