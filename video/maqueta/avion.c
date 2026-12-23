// Un Boeing 737-200 a escala (30,5 m de largo y 28,4 de punta a punta de las alas) con su cabina, sus filas de asientos y su gente, entero o sin el
// trozo de techo que perdió el vuelo 243 de Aloha el 28 de abril de 1988 (corto 41): los 5,5 m que marca el informe de la NTSB, desde detrás de la
// puerta delantera hasta las alas; a la izquierda, hasta el suelo, y a la derecha, por encima de las ventanillas. En el aire, sobre un mar de nubes
// (cielo.h), o en una pista junto a una montaña. Vuela hacia +x; +y es su izquierda; z hacia arriba; metros. Dentro del avión, «s» es la distancia
// a la punta del morro (s = 13 − x). Los colores son los de una aerolínea sin nombre: ni letras ni logotipos.
#define CAMPOS(X) \
    X(ox, 20) X(oy, 30) X(oz, 10) X(cx, 0) X(cy, 0) X(cz, 0) X(fov, 35) X(giro, 0) X(expo, 1) \
    X(solaz, 35) X(solel, 40)    /* de dónde viene el sol: 0, de la izquierda del avión; 90, de frente */ \
    X(noche, 0) X(gris, 0) X(alto, 7300) X(dx, 0) X(dy, 0) X(nubes, 0.42) X(nubez, 700) X(nubeh, 900)   /* cielo.h */ \
    X(abierto, 1)   /* 0: entero; 1: sin el trozo de techo */ \
    X(vuela, 0)     /* segundos desde que se suelta el techo: los trozos, por el aire; 0: ya no se ven */ \
    X(dobla, 0)     /* cuántos grados cae el morro por donde falta el techo */ \
    X(cabeceo, 0) X(balanceo, 0)   /* el morro arriba; el ala izquierda arriba */ \
    X(tren, 0)      /* 1: con las ruedas fuera */ \
    X(pista, 0)     /* 1: sobre la pista, con la montaña detrás */ \
    X(alza, 0)      /* lo que les falta a las ruedas de atrás para tocar el suelo */ \
    X(avanza, 0)    /* lo que lleva recorrido de pista */ \
    X(humo, 0)      /* el humo de las ruedas al tocar: segundos desde que tocan */ \
    X(asusta, 0.6)  /* cuánto se agacha la gente */
#include "base.h"
#include "cielo.h"

enum { NADA, PINTURA, ROTO, FORRO, MOQUETA, ASIENTO, CARA, PELO, ROPA, MOTOR, OSCURO, GOMA, HIERRO, ALA };
static float PT[380], PB[380], PW[380]; static const float LS = 29.5f, PS = 0.08f, S1 = 5.95f, S2 = 10.95f, PISO = -0.55f; static float CC, SC, CR, SR, DB; static int TRZ;
static const V COL[9] = {{0.42f, 0.075f, 0.050f}, {0.52f, 0.48f, 0.40f}, {0.060f, 0.150f, 0.270f}, {0.50f, 0.30f, 0.080f}, {0.090f, 0.220f, 0.160f}, {0.56f, 0.56f, 0.55f}, {0.28f, 0.085f, 0.150f}, {0.085f, 0.095f, 0.125f}, {0.36f, 0.18f, 0.090f}};

// ---- El perfil del fuselaje: por arriba, por abajo y medio ancho, cada 8 cm. ----
static float tabla(const float (*t)[2], int n, float s) { for (int i = 1; i < n; i++) if (s < t[i][0]) { float k = (s - t[i - 1][0]) / (t[i][0] - t[i - 1][0]); return mezcla(t[i - 1][1], t[i][1], k); } return t[n - 1][1]; }
static void perfil(void) {
    static const float A[][2] = {{0, -0.45f}, {0.15f, -0.12f}, {0.6f, 0.22f}, {1.25f, 0.52f}, {1.9f, 1.06f}, {2.6f, 1.52f}, {3.4f, 1.82f}, {4.6f, 1.98f}, {6, 2.0f}, {24, 2.0f}, {27, 1.94f}, {29.5f, 1.62f}},
        B[][2] = {{0, -0.45f}, {0.12f, -0.78f}, {0.5f, -1.16f}, {1.2f, -1.52f}, {2.2f, -1.80f}, {3.6f, -1.97f}, {5, -2.0f}, {19.3f, -2.0f}, {21.5f, -1.66f}, {24.5f, -0.72f}, {27.5f, 0.36f}, {29.5f, 1.10f}},
        C[][2] = {{0, 0.02f}, {0.12f, 0.36f}, {0.5f, 0.78f}, {1.2f, 1.18f}, {2.2f, 1.53f}, {3.4f, 1.76f}, {4.8f, 1.87f}, {6, 1.88f}, {20, 1.88f}, {23, 1.62f}, {26, 1.06f}, {28.5f, 0.48f}, {29.5f, 0.26f}};
    float a[380], b[380], c[380]; for (int i = 0; i < 380; i++) { float s = i * PS; a[i] = tabla(A, 12, s); b[i] = tabla(B, 12, s); c[i] = tabla(C, 13, s); }
    for (int i = 0; i < 380; i++) { int r = i < 5 ? i : 5; float x = 0, y = 0, z = 0, w = 0; for (int k = -r; k <= r; k++) { int j = i + k > 379 ? 379 : i + k; float g = expf(-k * k / 9.0f); x += g * a[j]; y += g * b[j]; z += g * c[j]; w += g; } PT[i] = x / w; PB[i] = y / w; PW[i] = z / w; }
}
static inline float casco(float s, float y, float z) {
    float c = lim(s, 0.02f, LS), x = c / PS; int i = (int)x; x -= i; const float w = mezcla(PW[i], PW[i + 1], x) + 1e-3f, t = mezcla(PT[i], PT[i + 1], x), b = mezcla(PB[i], PB[i + 1], x), h = 0.5f * (t - b) + 1e-3f, Y = y / w, Z = (z - 0.5f * (t + b)) / h, k = sqrtf(Y * Y + Z * Z), g = sqrtf(Y * Y / (w * w) + Z * Z / (h * h));
    float d = k < 0.05f ? -fminf(w, h) : k * (k - 1) / g; if (s != c) d = sqrtf(fmaxf(d, 0) * fmaxf(d, 0) + (s - c) * (s - c)); return d * (s < 3.2f ? 0.72f : 0.92f);
}
// Lo que falta: negativo dentro del hueco, con el borde roto.
static inline float corte(float s, float y, float z) {
    float a = 0.60f * (ruido3(y * 1.4f + 9, z * 1.4f, 4) - 0.5f) + 0.20f * (ruido3(y * 5.5f, z * 5.5f, 2) - 0.5f), b = 0.26f * (ruido3(s * 1.7f, y > 0 ? 1 : 7, 3) - 0.5f) + 0.10f * (ruido3(s * 7.5f, y > 0 ? 3 : 5, 1) - 0.5f);
    return fmaxf(fmaxf(S1 + a - s, s - S2 - 1.2f * a), (y > 0 ? -0.46f : 0.80f) + b - z);
}
static inline float cajaR(float x, float y, float z, float a, float b, float c, float r) { x = fabsf(x) - a + r; y = fabsf(y) - b + r; z = fabsf(z) - c + r; return sqrtf(fmaxf(x, 0) * fmaxf(x, 0) + fmaxf(y, 0) * fmaxf(y, 0) + fmaxf(z, 0) * fmaxf(z, 0)) + fminf(fmaxf(x, fmaxf(y, z)), 0) - r; }
static inline float seg(float x, float y, float z, float ax, float ay, float az, float bx, float by, float bz, float ra, float rb) { return cap(v3(x, y, z), v3(ax, ay, az), v3(bx, by, bz), ra, rb); }
#define PON(e, i) do { float _e = (e); if (_e < d) { d = _e; *m = (i); } } while (0)

// ---- Los asientos (seis por fila, cada 81 cm) y la gente, con el cinturón puesto. ----
// Cada punto solo mira el asiento de su casilla: el rayo no puede dar un paso más largo que lo que le falta para salir de ella (TOPE), o se come media cabeza del de al lado.
static __thread float TOPE;
static float filas(const Cuadro *q, float s, float y, float z, int *m, int *quien) {
    int i = (int)floorf((s - 6.50f) / 0.81f + 0.5f); i = i < 0 ? 0 : i > 17 ? 17 : i; const float ay = fabsf(y); const int k = ay < 0.735f ? 0 : ay < 1.205f ? 1 : 2; const float x = 6.50f + i * 0.81f - s, v = ay - (0.50f + 0.47f * k), h = z - PISO; float d = 9;   // x: hacia delante, desde el respaldo
    PON(cajaR(x - 0.06f, v, h - 0.40f, 0.24f, 0.215f, 0.075f, 0.05f), ASIENTO); { float c = 0.974f, e = 0.226f, a = x + 0.22f, b = h - 0.44f, u = a * c + b * e, w = -a * e + b * c; PON(cajaR(u, v, w - 0.36f, 0.055f, 0.205f, 0.37f, 0.05f), ASIENTO); if (*m == ASIENTO && w > 0.56f && fabsf(v) < 0.15f) *m = FORRO;
      if (h > 0.70f && i > 0) { a -= 0.81f; u = a * c + b * e; w = -a * e + b * c; PON(cajaR(u, v, w - 0.36f, 0.055f, 0.205f, 0.37f, 0.05f), w > 0.56f && fabsf(v) < 0.15f ? FORRO : ASIENTO); } }   // el respaldo de delante, reclinado, se mete en esta fila
    PON(cajaR(x - 0.05f, fabsf(v) - 0.235f, h - 0.60f, 0.20f, 0.022f, 0.03f, 0.02f), ASIENTO); PON(cajaR(x - 0.02f, v, h - 0.18f, 0.16f, 0.16f, 0.16f, 0.02f), HIERRO);
    const int g = i * 7 + k + (y > 0 ? 3 : 0); const float u = azar(g, 3, 5); *quien = g;
    if (u > (i < 6 ? 0.05f : 0.16f)) {
        const float e = 0.92f + 0.14f * azar(g, 9, 1), l = q->asusta * (0.02f + 0.20f * azar(g, 6, 8)), t = 0.05f * (azar(g, 2, 2) - 0.5f), hx = 0.00f + l + 0.06f, hz = 1.215f * e - 0.9f * l * l - 0.25f * l;
        PON(smin(seg(x, v, h, -0.02f, 0, 0.56f, -0.03f + 0.8f * l, 0, 0.93f * e - 0.1f * l, 0.150f, 0.135f), seg(x, v, h, -0.03f + 0.85f * l, -0.135f, 0.965f * e - 0.12f * l, -0.03f + 0.85f * l, 0.135f, 0.965f * e - 0.12f * l, 0.070f, 0.070f), 0.06f), ROPA);
        { const float a = fabsf(v); PON(seg(x, a, h, -0.02f + 0.85f * l, 0.185f, 0.95f * e - 0.12f * l, 0.14f + 0.4f * l, 0.195f, 0.70f, 0.050f, 0.042f), ROPA); PON(seg(x, a, h, 0.14f + 0.4f * l, 0.195f, 0.70f, 0.33f, 0.13f, 0.64f + 0.3f * l, 0.038f, 0.034f), CARA); PON(seg(x, a, h, 0.02f, 0.09f, 0.53f, 0.33f, 0.10f, 0.52f, 0.085f, 0.070f), OSCURO); }
        PON(seg(x, v, h, 0.0f + 0.85f * l, 0, 1.0f * e - 0.12f * l, hx - 0.01f, t, hz - 0.05f, 0.052f, 0.052f), CARA);
        { V r = v3((x - hx) / 0.098f, (v - t) / 0.078f, (h - hz) / 0.118f); PON((lar(r) - 1) * 0.078f, CARA); r = v3((x - hx + 0.020f) / 0.104f, (v - t) / 0.090f, (h - hz - 0.026f) / (azar(g, 5, 5) > 0.5f ? 0.135f : 0.112f)); PON(fmaxf((lar(r) - 1) * 0.084f, (x - hx) * 0.8f + (hz + 0.035f - h) * 0.55f - 0.030f), PELO); }
    }
    const float lx = (i == 0 && x > 0) || (i == 17 && x < 0) ? 9 : 0.405f - fabsf(x), lv = k == 2 && v > 0 ? 9 : k == 0 && v < 0 ? ay + 0.25f : 0.235f - fabsf(v); TOPE = fmaxf(fminf(lx, lv), h - 1.45f) + 0.03f;
    return d;
}

// ---- El avión entero. ----
static float ala(float s, float t, float z) {
    float T = lim(t, 1.0f, 14.17f), le = T < 4.9f ? 10.0f + (T - 1.88f) * 0.63f : 11.90f + (T - 4.9f) * 0.51f, te = T < 4.9f ? 17.0f + (T - 1.88f) * 0.06f : 17.18f + (T - 4.9f) * 0.11f, c = te - le, u = lim((s - le) / c, 0, 1), h = c * (T < 4.9f ? 0.62f : 0.57f) * (0.2969f * sqrtf(u) - 0.126f * u - 0.3516f * u * u + 0.2843f * u * u * u - 0.1015f * u * u * u * u) + 0.012f;
    return fmaxf((fabsf(z + 1.28f - (T - 1.88f) * 0.105f - 0.05f * c * u * (1 - u)) - h) * 0.93f, fmaxf(fmaxf(le - s, s - te) * 0.86f, t - 14.17f));
}
static float avion(const Cuadro *q, V p, int *m, int *quien) {
    float s = 13 - p.x, y = p.y, z = p.z, d; *m = PINTURA; if (DB != 0) z += DB * fmaxf(0, 8.6f - s) * paso(8.6f, 7.4f, s);
    float c = casco(s, y, z); d = c; const float t = fabsf(y);
    if (q->abierto > 0.5f && c < 0.7f && s > 2.6f && s < 23) {
        float k = corte(s, y, z), i = fmaxf(fmaxf(c + 0.10f, PISO - z), fmaxf(3.3f - s, s - 22.0f)); d = fmaxf(c, -i);
        if (d > c + 1e-4f && c < -0.02f) *m = z < PISO + 0.05f && c < -0.12f ? MOQUETA : FORRO;
        if (-k > d) { d = -k * 0.75f; *m = ROTO; }
        if (c < 0.25f) {
            PON(fmaxf(cajaR(s - 5.66f, t - 1.05f, z - 0.70f, 0.035f, 0.75f, 1.24f, 0.02f), c + 0.05f), FORRO);                               // el mamparo de delante, con el hueco del pasillo
            if (s > 10.6f) { PON(fmaxf(cajaR(s - 16.6f, t - 1.42f, z - 1.16f, 5.5f, 0.42f, 0.24f, 0.09f), c + 0.05f), FORRO); }     // los maleteros que quedan
            if (z < 1.0f) { int b; float e = filas(q, s, y, z, &b, quien); if (s < 6.0f || s > 20.8f) e = fmaxf(e, fmaxf(6.0f - s, s - 20.8f)); if (t > 1.72f) e = fmaxf(e, t - 1.72f); PON(e, b); } else TOPE = z - 0.97f;   // por encima de las cabezas, tampoco se salta
            // Las costillas del fuselaje asoman por el borde roto, cada medio metro.
            { float u = fmodf(s, 0.508f) - 0.254f, w = fmaxf(fabsf(u) - 0.030f, fmaxf(c + 0.01f, -(c + 0.13f))); if (k > -0.30f && z > PISO) PON(fmaxf(w, -0.26f - k) * 0.8f, ROTO); }
        } else TOPE = c - 0.22f;
    }
    { const float k = fmaxf(fmaxf(9.6f - s, s - 18.6f), fmaxf(t - 14.4f, fabsf(z + 0.75f) - 1.05f)); if (k > 0.4f) d = fminf(d, k); else PON(ala(s, t, z), ALA); }
    const float km = fmaxf(fmaxf(9.6f - s, s - 16.1f), fmaxf(fabsf(t - 4.83f) - 0.7f, fabsf(z + 1.95f) - 0.75f)); if (km > 0.4f) d = fminf(d, km);
    else {   // los dos motores, pegados debajo del ala
        float r = hypotf(t - 4.83f, z + 1.96f), R = 0.60f + 0.05f * paso(9.7f, 10.7f, s) - 0.17f * paso(13.4f, 15.9f, s), e = fmaxf(r - R, fmaxf(9.72f - s, s - 15.95f)) * 0.9f, h = fmaxf(r - (s < 12 ? 0.50f : 0.37f), s < 12 ? s - 10.55f : 15.1f - s); if (-h > e) PON(-h, OSCURO); else PON(e, MOTOR);
        PON(cajaR(s - 13.6f, t - 4.83f, z + 1.35f, 2.2f, 0.14f, 0.16f, 0.06f), MOTOR);
    }
    const float kc = fmaxf(fmaxf(19.6f - s, s - 30.6f), fmaxf(0.5f - z, fmaxf(z - 8.2f, t - 6.1f))); if (kc > 0.5f) d = fminf(d, kc);
    else {   // la cola
        float h = lim(z - 1.8f, 0, 6.25f), le = fmaxf(22.5f + h * 0.79f - 0.0f, h < 1.0f ? 0 : 0) - 2.2f * fmaxf(0, 1 - h / 0.95f), te = 28.75f + h * 0.25f, k = te - le, u = lim((s - le) / k, 0, 1), w = k * 0.5f * (0.2969f * sqrtf(u) - 0.126f * u - 0.3516f * u * u + 0.2843f * u * u * u - 0.1015f * u * u * u * u) + 0.012f;
        PON(fmaxf((t - w) * 0.95f, fmaxf(fmaxf(le - s, s - te) * 0.78f, fmaxf(1.5f - z, z - 8.05f))), PINTURA);
        float T = lim(t, 0.3f, 5.9f); le = 25.3f + (T - 0.5f) * 0.62f; te = 28.9f + (T - 0.5f) * 0.24f; k = te - le; u = lim((s - le) / k, 0, 1); w = k * 0.45f * (0.2969f * sqrtf(u) - 0.126f * u - 0.3516f * u * u + 0.2843f * u * u * u - 0.1015f * u * u * u * u) + 0.012f;
        PON(fmaxf((fabsf(z - 1.02f - (T - 0.5f) * 0.12f) - w) * 0.95f, fmaxf(fmaxf(le - s, s - te) * 0.84f, t - 5.9f)), ALA);
    }
    if (q->tren > 0 && z > 0) d = fminf(d, z + 1.0f); else if (q->tren > 0) {
        PON(seg(s, y, z, 4.1f, 0, -1.7f, 4.1f, 0, -2.86f, 0.08f, 0.07f), HIERRO); PON(fmaxf(hypotf(s - 4.1f, z + 2.86f) - 0.30f, fabsf(t - 0.19f) - 0.085f), GOMA); PON(fmaxf(hypotf(s - 4.1f, z + 2.86f) - 0.14f, fabsf(t - 0.19f) - 0.10f), HIERRO);
        PON(seg(s, t, z, 15.6f, 2.45f, -1.2f, 15.9f, 2.62f, -2.66f, 0.12f, 0.09f), HIERRO); PON(fmaxf(hypotf(s - 15.9f, z + 2.66f) - 0.50f, fabsf(fabsf(t - 2.62f) - 0.23f) - 0.15f), GOMA); PON(fmaxf(hypotf(s - 15.9f, z + 2.66f) - 0.24f, fabsf(fabsf(t - 2.62f) - 0.23f) - 0.17f), HIERRO);
        float a = s - 17.2f, b = z + 1.28f - (t - 1.88f) * 0.105f, u = a * 0.90f - b * 0.43f, v = a * 0.43f + b * 0.90f; PON(fmaxf(cajaR(u - 0.45f, 0, v + 0.05f, 0.85f, 1, 0.05f, 0.04f), fmaxf(2.1f - t, t - 9.0f)), ALA);   // los flaps
    }
    return d;
}

// ---- Los trozos del techo, por el aire: el mismo casco, girando sobre el borde derecho y arrastrado hacia atrás. ----
static float trozos(const Cuadro *q, V p, int *m) {
    float d = 1e9f; const float T = q->vuela; *m = PINTURA;
    for (int j = 0; j < 3; j++) {
        static const float A[3] = {46, 30, 38}, B[3] = {5.5f, 3.6f, 7.5f}, C[3] = {-3.5f, -6.0f, -1.0f}, G[3] = {5.2f, 6.6f, 4.2f}, W[3] = {2.6f, -2.0f, 3.4f}; const float r = fmaxf(0, T - 0.05f * j), sc = 7.0f + 1.7f * j;
        float a = 0.18f * G[j] * fminf(r, 0.1f) * 10 + G[j] * r * 0.8f, b = W[j] * r * r * 2, px = 13 - p.x - sc - 0.5f * A[j] * r * r * 2, py = p.y + 1.72f - C[j] * r, pz = p.z - 0.80f - B[j] * r - 5 * r * r;
        if (px * px + (py - 1.7f) * (py - 1.7f) + pz * pz > 60) { d = fminf(d, sqrtf(px * px + py * py + pz * pz) - 4.4f); continue; }
        float cb = cosf(b), sb = sinf(b), x1 = px * cb + pz * sb, z1 = -px * sb + pz * cb, ca = cosf(a), sa = sinf(a), y1 = py * ca + z1 * sa, z2 = -py * sa + z1 * ca, s = x1 + sc, y = y1 - 1.72f, z = z2 + 0.80f, c = casco(s, y, z);
        float e = fmaxf(fmaxf(c, -(c + 0.07f)), fmaxf(corte(s, y, z), fabsf(s - sc + 0.25f * (ruido3(y * 2, z * 2, j) - 0.5f)) - 0.86f)) * 0.7f; if (e < d) { d = e; *m = c < -0.035f ? FORRO : PINTURA; }
    }
    for (int i = 0; i < 26; i++) {   // y los pedazos pequeños
        float a = azar(i, 1, 1), b = azar(i, 2, 1), c = azar(i, 3, 1), e = azar(i, 4, 1), r = 0.03f + 0.11f * a * a; V o = v3(13 - (6.2f + 4.4f * b) - (9 + 30 * c) * T * T - (6 + 10 * a) * T, 2.0f * (e - 0.4f) + (c - 0.45f) * 9 * T, 0.9f + (2.0f + 9 * b) * T - 4 * T * T), v = men(p, o); float l = lar(v) - 0.3f;
        if (l < 0.2f) { float g = 9 * T * (1 + a) + 6 * b, k = cosf(g), n = sinf(g); l = cajaR(v.x * k + v.z * n, v.y * k - v.x * n * 0.5f, v.z * k - v.x * n, r, r * (0.4f + e), 0.008f, 0.005f) * 0.6f; if (l < d) { d = l; *m = i % 3 ? PINTURA : FORRO; } } else d = fminf(d, l);
    }
    return d;
}
static inline V al_avion(V p) { p.x -= -2.9f; p.z += 3.16f; V a = v3(p.x * CC + p.z * SC, p.y, -p.x * SC + p.z * CC); a.x += -2.9f; a.z -= 3.16f; return v3(a.x, a.y * CR + a.z * SR, -a.y * SR + a.z * CR); }   // cabecea sobre las ruedas de atrás
static inline V de_avion(V n) { V a = v3(n.x, n.y * CR - n.z * SR, n.y * SR + n.z * CR); return v3(a.x * CC - a.z * SC, a.y, a.x * SC + a.z * CC); }
static float todo(const Cuadro *q, V p, int *m, int *quien) {   // p, ya en los ejes del avión
    TOPE = 1e9f; float d = avion(q, p, m, quien); if (TRZ) { int k; float e = trozos(q, p, &k); if (e < d) { d = e; *m = k; *quien = -1; } } return d;
}
static int dentro(V o, V d, float *a, float *b) {   // la caja que lo contiene todo
    const float L[3] = {TRZ ? -34 : -17.7f, -14.6f, -3.4f}, H[3] = {13.3f, 14.6f, TRZ ? 13 : 8.3f}, O[3] = {o.x, o.y, o.z}, D[3] = {d.x, d.y, d.z}; *a = 0; *b = 1e9f;
    for (int i = 0; i < 3; i++) { float v = 1 / (fabsf(D[i]) > 1e-8f ? D[i] : 1e-8f), t0 = (L[i] - O[i]) * v, t1 = (H[i] - O[i]) * v; if (t0 > t1) { float z = t0; t0 = t1; t1 = z; } *a = fmaxf(*a, t0); *b = fminf(*b, t1); } return *a < *b;
}
static float sombra(const Cuadro *q, V p, V d) { float a, b, r = 1, t = 0.03f; int m, w; if (!dentro(p, d, &a, &b)) return 1; t = fmaxf(t, a); for (int i = 0; i < 90 && t < b && t < 34; i++) { float h = todo(q, mas(p, por(d, t)), &m, &w); if (h < 0.0015f) return 0; r = fminf(r, 22 * h / t); t += fminf(lim(h, 0.025f, 1.6f), fmaxf(TOPE, 0.03f)); } return lim(r, 0, 1); }

// ---- La pintura: blanco, una franja naranja y otra roja, las ventanillas, las puertas y las juntas de la chapa. ----
static V pintura(float s, float y, float z, float pie, float *bri) {
    const float t = fabsf(y), su = 2.3f * paso(19.5f, 27, s); V c = v3(0.68f, 0.68f, 0.665f); *bri = 0.05f; float a = fmaxf(0.012f, pie);
    if (z > 2.15f && s > 19) { float u = (s - 22.5f - (z - 1.8f) * 0.79f) / 5; c = mix3(c, v3(0.80f, 0.215f, 0.018f), paso(-a, a, u - 0.34f) * (1 - paso(-a, a, u - 0.62f))); c = mix3(c, v3(0.42f, 0.022f, 0.030f), paso(-a, a, u - 0.70f)); return c; }
    float w = z - su + 0.10f * paso(3.4f, 0.8f, s); c = mix3(c, v3(0.80f, 0.215f, 0.018f), paso(-a, a, w + 0.44f) * (1 - paso(-a, a, w + 0.14f))); c = mix3(c, v3(0.42f, 0.022f, 0.030f), paso(-a, a, w + 0.72f) * (1 - paso(-a, a, w + 0.52f)));
    c = mix3(c, v3(0.36f, 0.37f, 0.39f), 1 - paso(-1.42f - a, -1.42f + a, z - 0.8f * su));
    float su_ = 0.80f + 0.20f * paso(0.25f, 0.6f, fbm(s * 0.5f, y * 1.2f, z * 2.2f, 4)); c = por(c, su_);
    if (pie < 0.05f) { float l = fminf(fabsf(fmodf(s + 50, 1.27f) - 0.635f), fminf(fabsf(z - 0.82f), fabsf(z + 1.0f))); c = por(c, 1 - 0.22f * (1 - paso(0.004f, 0.012f + pie, l))); }
    if (s > 6.1f && s < 22.6f) { float u = (fmodf(s - 6.1f, 0.508f) - 0.254f), k = cajaR(u, z - 0.40f, 0, 0.115f, 0.165f, 1, 0.07f), f = 1 - paso(-a, a, k); if (t > 1) { c = mix3(c, v3(0.50f, 0.50f, 0.50f), 1 - paso(0.02f, 0.02f + 2 * a, k)); c = mix3(c, v3(0.012f, 0.016f, 0.024f), f); *bri = mezcla(*bri, 0.10f, f); } }
    for (int i = 0; i < 2; i++) { float k = cajaR(s - (i ? 23.7f : 4.98f), z - 0.42f - (i ? 0.1f : 0), 0, i ? 0.38f : 0.43f, 0.93f, 1, 0.12f), f = 1 - paso(0.010f, 0.016f + a, fabsf(k)); if (t > 0.6f) c = por(c, 1 - 0.75f * f * lim(0.03f / a, 0.15f, 1)); }
    if (s > 0.9f && s < 2.95f && z > 0) { float b = 0.40f + 0.20f * (s - 1.2f), k = fmaxf(fmaxf(b - z, z - b - 0.50f + 0.10f * (s - 1.2f)), fmaxf(1.02f - s, s - 2.80f)); k = fmaxf(k, 0.035f - fminf(t, fminf(fabsf(s - 1.86f), fabsf(s - 2.36f)))); float f = 1 - paso(-a, a, k); c = mix3(c, v3(0.010f, 0.013f, 0.018f), f); *bri = mezcla(*bri, 0.12f, f); }
    return c;
}

// ---- La pista: asfalto con sus rayas, hierba seca, el mar a lo lejos y la montaña. ----
static float SUEZ;
// El horizonte del aterrizaje, el Haleakalā: una plancha (horizonte.ppm en la carpeta de datos, con el horizonte al 72 % de su alto) puesta a lo lejos.
static uint8_t *HO; static int HW, HH;
#define H_AZ 2.52f   /* hacia dónde está el centro de la plancha */
#define H_ANCHO 1.45f   /* cuánto abarca, en radianes; a lo alto va menos estirada, que el volcán de verdad es muy tendido */
#define H_ALTO 2050.0f   /* px de la plancha por radián */
#define H_LINEA 0.72f
static V horizonte(V d) {
    const float e = asinf(lim(d.z, -1, 1)); V c = cielo(d, 1); if (!HO) return c;
    const float a = atan2f(-d.y, -d.x); float x = (0.5f - (a - H_AZ) / H_ANCHO) * HW, y = H_LINEA * HH - e * H_ALTO; x = fabsf(fmodf(fabsf(x), 2.0f * HW)); if (x > HW - 1.001f) x = fmaxf(0, 2 * HW - 2.002f - x);
    const float arriba = paso(0.02f, 0.34f, y / HH); y = lim(y, 0, HH - 1.001f); const int i = (int)x, j = (int)y; x -= i; y -= j; const uint8_t *p = HO + 3 * ((long)j * HW + i); float s[3];
    for (int q = 0; q < 3; q++) { float v = ((p[q] * (1 - x) + p[q + 3] * x) * (1 - y) + (p[q + 3 * HW] * (1 - x) + p[q + 3 + 3 * HW] * x) * y) / 255; s[q] = v < 0.04045f ? v / 12.92f : powf((v + 0.055f) / 1.055f, 2.4f); }
    return mix3(c, por(v3(s[0], s[1], s[2]), 1.10f), arriba);
}
static V terreno(const Cuadro *q, V p, float t, float pix) {
    float X = p.x + q->avanza, Y = p.y, a = fmaxf(0.03f, t * pix * 0.8f), y = fabsf(Y), n = fbm(X * 0.6f, Y * 0.6f, 1, 4), g = fbm(X * 0.03f, Y * 0.03f, 2, 4), lej = lim(1.2f * a, 0, 1); V c = mix3(v3(0.120f, 0.135f, 0.045f), v3(0.255f, 0.205f, 0.095f), paso(0.3f, 0.7f, 0.5f * g + 0.5f * mezcla(n, 0.5f, lej)));
    if (y < 34) { float r = expf(-powf((y - 2.9f) / 1.5f, 2)); float fi = a < 0.25f ? ruido3(X * 11, Y * 11, 5) : 0.5f, pl = fabsf(fmodf(X + 6000, 7.6f) - 3.8f), jy = fabsf(fmodf(y, 7.6f) - 3.8f); V as = por(v3(0.120f, 0.114f, 0.104f), (0.70f + 0.30f * mezcla(n, 0.5f, lej) + 0.30f * fi) * (1 - 0.50f * r) * (1 - 0.35f * (1 - paso(0.02f, 0.05f + a, fminf(pl, jy))))); float u = fmodf(X + 6100, 61), b = 0;
        b = (1 - paso(0.45f - a, 0.45f + a, y)) * paso(-a, a, u) * (1 - paso(36.6f - a, 36.6f + a, u)); b = fmaxf(b, 1 - paso(0.45f - a, 0.45f + a, fabsf(y - 21.8f))); as = mix3(as, v3(0.62f, 0.62f, 0.58f), b * 0.88f * (0.75f + 0.25f * n)); c = mix3(as, c, paso(29, 33, y + 2 * (n - 0.5f))); if (y > 23) c = mix3(c, v3(0.17f, 0.15f, 0.12f), 0.5f * (1 - paso(29, 33, y))); }
    return c;
}
static V color(const Cuadro *q, V o, V d, float pix, float *prof) {
    V O = o; O.z -= q->alza; O = al_avion(O); V D = al_avion(mas(v3(o.x, o.y, o.z - q->alza), d)); D = men(D, O); float a, b, t = 1e9f; int m = NADA, w = 0; *prof = 1e9f;
    if (dentro(O, D, &a, &b)) { t = a; int k = 0; for (; k < 190 && t < b; k++) { float h = todo(q, mas(O, por(D, t)), &m, &w); if (h < 0.0010f + 0.35f * pix * t) break; t += fminf(h * 0.88f, fmaxf(TOPE, 0.02f)); } if (t >= b || k >= 190) { m = NADA; t = 1e9f; } }
    V L = SOL, c; float ts = 1e9f; if (q->pista > 0.5f && d.z < -1e-4f) ts = (SUEZ - o.z) / d.z;
    if (m == NADA || ts < t) {
        if (q->pista > 0.5f) {
            if (ts < 9e8f) { V p = mas(o, por(d, ts)), P = p; P.z -= q->alza; P = al_avion(P); V S = al_avion(mas(v3(p.x, p.y, p.z - q->alza), L)); S = men(S, P); float so = ts < 260 ? sombra(q, P, S) : 1, ao = 1; if (ts < 120) { int x, y; float e = todo(q, mas(P, v3(0, 0, 0.35f)), &x, &y); ao = lim(0.35f + e / 1.6f, 0.35f, 1); }
                c = mul(terreno(q, p, ts, pix), mas(por(C_SOL, 0.40f * fmaxf(L.z, 0) * so), por(mas(C_CIE, por(C_HOR, 0.35f)), 0.75f * ao))); V R = v3(d.x, d.y, 0.03f); c = mix3(c, horizonte(uni(R)), lim(1 - expf(-ts / 5200), 0, 0.92f)); *prof = ts; }
            else c = horizonte(d);
        } else { c = fondo(q, o, d, pix); *prof = 1e8f; }
    } else {
        *prof = t; V p = mas(O, por(D, t)); const float e = fmaxf(0.0025f, 0.5f * pix * t); int x, y; V n; { const float g = todo(q, p, &x, &y); n = v3(todo(q, v3(p.x + e, p.y, p.z), &x, &y) - g, todo(q, v3(p.x, p.y + e, p.z), &x, &y) - g, todo(q, v3(p.x, p.y, p.z + e), &x, &y) - g); n = uni(n); } if (pe(n, D) > 0) n = men(n, por(D, 1.02f * pe(n, D))), n = uni(n);
        V S = de_avion(v3(0, 0, 0)); (void)S; V l = v3(pe(L, de_avion(v3(1, 0, 0))), pe(L, de_avion(v3(0, 1, 0))), pe(L, de_avion(v3(0, 0, 1)))), P = mas(p, por(n, 2.5f * e + 0.004f)); float nl = pe(n, l), so = nl > 0 ? sombra(q, P, l) : 0, ao = 0, bri = 0.04f, met = 0, s = 13 - p.x, z = p.z; V k = v3(0.5f, 0.5f, 0.5f);
        for (int i = 1; i <= 4; i++) { float h = 0.07f * i * i; ao += lim(todo(q, mas(p, por(n, h)), &x, &y) / h, 0, 1) * (5 - i); } ao = 0.18f + 0.82f * ao / 10;
        switch (m) {
            case PINTURA: k = pintura(s, p.y, z + (DB != 0 ? DB * fmaxf(0, 8.6f - s) * paso(8.6f, 7.4f, s) : 0), pix * t, &bri); break;
            case ROTO: { float r = ruido3(s * 7, p.y * 7, z * 7); k = mix3(v3(0.50f, 0.50f, 0.48f), v3(0.36f, 0.37f, 0.14f), paso(0.45f, 0.6f, r)); k = por(k, 0.55f + 0.6f * ruido3(s * 19, p.y * 19, z * 19)); met = 0.2f; break; }
            case FORRO: k = v3(0.62f, 0.585f, 0.51f); if (fabsf(p.y) > 1.5f && s > 6.1f) { float u = cajaR(fmodf(s - 6.1f, 0.508f) - 0.254f, z - 0.40f, 0, 0.12f, 0.17f, 1, 0.07f); k = mix3(v3(0.85f, 0.95f, 1.0f), k, paso(-0.01f, 0.015f, u)); } break;
            case MOQUETA: k = por(v3(0.075f, 0.090f, 0.135f), 0.8f + 0.4f * ruido3(s * 12, p.y * 12, 1)); break;
            case ASIENTO: k = por(v3(0.040f, 0.090f, 0.215f), 0.8f + 0.4f * ruido3(s * 15, p.y * 15, z * 15)); break;
            case CARA: k = mix3(v3(0.62f, 0.36f, 0.24f), v3(0.30f, 0.15f, 0.085f), azar(w, 12, 4)); break;
            case PELO: { float h = azar(w, 8, 4); k = h < 0.5f ? v3(0.020f, 0.014f, 0.011f) : h < 0.72f ? v3(0.085f, 0.045f, 0.020f) : h < 0.88f ? v3(0.34f, 0.32f, 0.29f) : v3(0.36f, 0.22f, 0.085f); break; }
            case ROPA: { V u = COL[(int)(azar(w, 21, 7) * 8.99f)], r = COL[(int)(azar(w, 22, 7) * 8.99f)]; float f = azar(w, 23, 7) > 0.55f ? paso(0.55f, 0.62f, ruido3(s * 11 + w, p.y * 11, z * 11)) : 0; k = mix3(u, r, f * 0.8f); break; }
            case MOTOR: k = v3(0.55f, 0.56f, 0.58f); met = 0.55f; if (s < 9.95f) k = v3(0.75f, 0.76f, 0.78f), met = 0.8f; if (s > 14.6f) k = v3(0.30f, 0.28f, 0.27f); break;
            case OSCURO: k = v3(0.020f, 0.022f, 0.030f); break;
            case GOMA: k = v3(0.020f, 0.020f, 0.021f); break;
            case HIERRO: k = v3(0.45f, 0.46f, 0.47f); met = 0.3f; break;
            case ALA: { float T = fabsf(p.y), le = T < 4.9f ? 10.0f + (T - 1.88f) * 0.63f : 11.90f + (T - 4.9f) * 0.51f; k = v3(0.43f, 0.44f, 0.46f); if (s < 20 && s - le < 0.35f) k = v3(0.68f, 0.69f, 0.71f), met = 0.6f; k = por(k, 0.86f + 0.28f * fbm(s * 0.9f, p.y * 0.5f, 3, 3)); if (pix * t < 0.05f && s < 20) { float u = fabsf(fmodf(T, 1.9f) - 0.95f); k = por(k, 1 - 0.25f * (1 - paso(0.006f, 0.014f + pix * t, u))); } bri = 0.06f; break; }
        }
        V N = de_avion(n), R = men(d, por(N, 2 * pe(d, N))), ci = mix3(mix3(por(C_HOR, 0.55f), q->pista > 0.5f ? por(v3(0.20f, 0.18f, 0.12f), 1.2f) : por(C_HOR, 0.75f), paso(0.1f, -0.6f, N.z)), mas(C_CIE, por(C_HOR, 0.35f)), paso(-0.2f, 0.9f, N.z)), rf = R.z > 0 ? cielo(R, 0) : q->pista > 0.5f ? v3(0.16f, 0.14f, 0.10f) : mix3(por(C_CIE, 0.8f), C_HOR, 0.35f); const float fr = powf(1 - fmaxf(0, -pe(D, n)), 5), F = lim(bri + 0.6f * fr * (m == PINTURA || m == MOTOR || m == ALA ? 1 : 0.15f), 0, 1), h = powf(fmaxf(0, pe(N, uni(men(L, d)))), met > 0.4f ? 60 : 180);
        c = mul(k, mas(por(C_SOL, 0.335f * fmaxf(nl, 0) * so), por(ci, 0.82f * ao))); c = mix3(c, mul(rf, mix3(v3(1, 1, 1), k, met)), F + met * 0.55f * ao); if (m == PINTURA || m == MOTOR || m == ALA || m == HIERRO) c = mas(c, por(C_SOL, so * h * (met > 0.4f ? 0.6f : 0.35f)));
    }
    if (q->humo > 0) {   // el humo de los neumáticos: bolas de humo blando que se quedan atrás y se abren
        for (int g = 0; g < 26; g++) { float na = g * 0.022f, ed = q->humo - na; if (ed <= 0) continue; float lado = g & 1 ? 1 : -1, r = 0.35f + 2.6f * powf(ed, 0.7f) * (0.7f + 0.6f * azar(g, 4, 4)); V p = v3(-2.9f - 62 * ed * (0.80f + 0.2f * azar(g, 1, 3)), lado * 2.62f + (azar(g, 2, 3) - 0.5f) * 2.0f * ed, SUEZ + 0.3f + r * 0.55f), e = men(p, o); float x = pe(e, d), k = pe(e, e) - x * x; if (x < 0 || x > *prof + r) continue; float A = 0.62f * expf(-1.6f * ed) * expf(-2.2f * k / (r * r)) * (0.55f + 0.9f * fbm(p.x * 0.2f + 3 * d.x * x * 0.3f, 3 * d.z * x * 0.3f, g, 3)); c = mix3(c, mas(por(C_SOL, 0.22f), por(C_HOR, 0.45f)), lim(A, 0, 0.9f)); }
    }
    return c;
}
static void prepara(Cuadro *q) {
    luz_del_dia(q); float a = q->cabeceo * 0.0174533f, b = -q->balanceo * 0.0174533f; CC = cosf(a); SC = sinf(a); CR = cosf(b); SR = sinf(b); DB = tanf(q->dobla * 0.0174533f); TRZ = q->vuela > 0 && q->vuela < 1.4f; SUEZ = -3.16f;
    #define EN(s, y, z) mas(mas(de_avion(v3(13 - (s) + 2.9f, y, (z) + 3.16f)), v3(-2.9f, 0, -3.16f)), v3(0, 0, q->alza))
    punto("hueco", EN(8.4f, 0.6f, 0.6f)); punto("techo", EN(8.4f, 0, 2.0f)); punto("puerta", EN(4.98f, 1.86f, 0.4f)); punto("morro", EN(0, 0, -0.4f)); punto("motor", EN(12, 4.83f, -1.9f)); punto("rueda", EN(4.1f, 0, -2.8f)); punto("cola", EN(28, 0, 6)); punto("desde", EN(S1, 1.9f, 0)); punto("hasta", EN(S2, 1.9f, 0));
}
static void inicia(void) {
    perfil(); const char *c = getenv("MAQUETA_DATOS"); if (!c) return; char r[600]; snprintf(r, sizeof r, "%s/horizonte.ppm", c); FILE *f = fopen(r, "rb"); if (!f) return; int m;
    if (fscanf(f, "P6 %d %d %d", &HW, &HH, &m) == 3 && HW > 1 && HH > 1 && HW < 9000 && HH < 9000 && m == 255) { fgetc(f); HO = malloc((long)HW * HH * 3); if (fread(HO, 3, (long)HW * HH, f) != (size_t)HW * HH) { free(HO); HO = NULL; } } fclose(f);
}
