// El cielo de las maquetas que vuelan (globos.c, avion.c): el sol o la luna, un mar de nubes con volumen y, debajo, el mar o la tierra vista desde un
// satélite. El motor que lo incluye (después de base.h) tiene en CAMPOS: solaz, solel, noche, gris, alto (la altura del origen sobre el mar), dx, dy
// (lo que lleva recorrido), nubes, nubez y nubeh; llama a luz_del_dia() en prepara() y pide el color de lo que hay detrás con fondo().
static V SOL, C_SOL, C_CIE, C_HOR, C_REB; static float NO, TT, ALBA, GR, NIE;   // NIE: la niebla de dentro de la nube, por metro
static float LIN8[256]; static uint8_t *SUE; static int SW, SH; static float SX, SY, SP;

// ---- El cielo ----
static V cielo(V d, int astro) {
    float z = fmaxf(d.z, 0), s = fmaxf(0, pe(d, SOL)); V h = mix3(C_HOR, por(v3(1.0f, 0.46f, 0.17f), 0.85f), (1 - NO) * ALBA * (0.25f + 0.75f * powf(s, 2)) * 0.8f), c = mix3(h, C_CIE, 1 - powf(1 - z, 4));
    if (astro) {
        c = mas(c, por(C_SOL, (1 - NO) * (0.030f * powf(s, 14) + 0.10f * powf(s, 260) + 3.0f * paso(0.99985f, 0.99995f, s))));
        if (NO > 0.02f) { c = mas(c, por(v3(0.80f, 0.86f, 1.0f), NO * (0.012f * powf(s, 40) + 0.05f * powf(s, 900) + 1.6f * paso(0.99984f, 0.99991f, s))));
            float a = atan2f(d.x, d.y) * 190, b = asinf(lim(d.z, -1, 1)) * 190; int i = (int)floorf(a), j = (int)floorf(b); float e = azar(i, j, 9); if (e > 0.972f && d.z > 0.01f) { float x = a - i - 0.5f, y = b - j - 0.5f; c = mas(c, por(v3(0.8f, 0.88f, 1.0f), NO * 0.45f * (e - 0.972f) / 0.028f * paso(0.01f, 0.15f, d.z) * expf(-(x * x + y * y) * 26))); } }
    }
    if (GR > 0) { float f = fbm(d.x / (z + 0.22f) * 1.3f + 0.01f * TT, d.y / (z + 0.22f) * 1.3f, 2.0f, 5); V g = por(v3(0.300f, 0.318f, 0.335f), (0.62f + 0.62f * f) * (0.72f + 0.28f * z)); c = mix3(c, g, GR); }
    return c;
}
#define NN 2048
static float *NUB;   // la altura de las nubes (0 a 1), en una rejilla de 20 m que se repite en espejo
static void siembra(void) {
    NUB = malloc(sizeof(float) * NN * NN);
    #pragma omp parallel for schedule(dynamic, 16)
    for (int j = 0; j < NN; j++) for (int i = 0; i < NN; i++) { float x = i * 20.0f, y = j * 20.0f, a = fbm(x / 4200, y / 4200, 1.5f, 3), b = 0, k = 0.5f, q = 0, u = x / 1100 + 1.4f * a, v = y / 1100 + 1.1f * a;
        for (int n = 0; n < 5; n++) { b += k * fabsf(2 * ruido3(u, v, 5.5f + n) - 1); q += k; u = u * 2.09f + 3.1f; v = v * 2.09f + 7.7f; k *= 0.5f; } NUB[(size_t)j * NN + i] = 0.58f * a + 0.42f * b / q; }
}
static inline float nub(float x, float y) {
    x = fabsf(x / 20); y = fabsf(y / 20); x = fmodf(x, 2 * NN - 2); y = fmodf(y, 2 * NN - 2); if (x > NN - 1) x = 2 * NN - 2 - x; if (y > NN - 1) y = 2 * NN - 2 - y; int i = (int)x, j = (int)y; if (i > NN - 2) i = NN - 2; if (j > NN - 2) j = NN - 2; x -= i; y -= j;
    const float *z = NUB + (size_t)j * NN + i; return (z[0] * (1 - x) + z[1] * x) * (1 - y) + (z[NN] * (1 - x) + z[NN + 1] * x) * y;
}
static inline float techo_nube(const Cuadro *q, float x, float y) { return q->nubez + q->nubeh * lim((nub(x + 9000, y + 7000) - (0.62f - 0.42f * q->nubes)) / 0.36f, -0.2f, 1); }   // altura sobre el mar
static V bruma(const Cuadro *q, V c, V d, float t, float za, float zb) {   // el aire: más espeso abajo
    float m = 0.000040f * t * expf(-0.5f * (fmaxf(za, 0) + fmaxf(zb, 0)) / 2600); V h = mix3(cielo(v3(d.x, d.y, 0.02f), 0), C_CIE, 0.15f); return v3(mezcla(h.x, c.x, expf(-m * 0.75f)), mezcla(h.y, c.y, expf(-m)), mezcla(h.z, c.z, expf(-m * 1.35f)));
}
static V agua(V p, V d, float t, float pix) {   // el mar visto desde lo alto: las olas se funden en un brillo ancho
    float pie = t * pix, r = 0.17f; V n = v3(0, 0, 1);
    for (int i = 0; i < 4; i++) { static const float LAM[4] = {900, 260, 70, 18}, AM[4] = {0.010f, 0.016f, 0.028f, 0.05f}; float l = LAM[i], k = 1 - paso(0.15f, 0.6f, pie / l); if (k > 0) { float x = p.x / l + 0.3f * i, y = p.y / l, w = TT * 1.2f / sqrtf(l), a = ruido3(x + w, y, 3.7f * i), bx = ruido3(x + w + 0.25f, y, 3.7f * i), by = ruido3(x + w, y + 0.25f, 3.7f * i); n.x -= 9 * AM[i] * k * (bx - a); n.y -= 9 * AM[i] * k * (by - a); } }
    n = uni(n); float co = fmaxf(0.03f, -pe(d, n)), F = 0.02f + 0.75f * powf(1 - co, 5); V R = men(d, por(n, 2 * pe(d, n))); R.z = fmaxf(R.z, 0.03f); R = uni(R);
    V H = uni(men(SOL, d)); float hh = fmaxf(0, pe(H, n)), e2 = r * r, k = e2 / (3.14159f * powf(hh * hh * (e2 - 1) + 1, 2)); V c = mul(v3(0.010f, 0.030f, 0.046f), mas(por(C_SOL, 0.25f * fmaxf(SOL.z, 0)), por(C_CIE, 1.1f)));
    return mas(mas(por(c, 1 - F), por(cielo(R, 0), F)), por(C_SOL, fminf(k, 30) * (0.0050f + 0.030f * NO) * (1 - GR)));
}
static V suelo(const Cuadro *q, V o, V d, float t, float pix) {
    V p = mas(o, por(d, t)); float x = p.x + q->dx, y = p.y + q->dy; V a = agua(v3(x, y, 0), d, t, pix); if (!SUE) return a;
    float u = (x - SX) / SP, v = (SY - y) / SP; if (u < 1 || v < 1 || u > SW - 2 || v > SH - 2) return a; int i = (int)u, j = (int)v; u -= i; v -= j; float r[4]; const uint8_t *s = SUE + ((size_t)j * SW + i) * 4;
    for (int k = 0; k < 4; k++) { const float A = k < 3 ? LIN8[s[k]] : s[k] / 255.0f, B = k < 3 ? LIN8[s[4 + k]] : s[4 + k] / 255.0f, C = k < 3 ? LIN8[s[SW * 4 + k]] : s[SW * 4 + k] / 255.0f, D = k < 3 ? LIN8[s[SW * 4 + 4 + k]] : s[SW * 4 + 4 + k] / 255.0f; r[k] = (A * (1 - u) + B * u) * (1 - v) + (C * (1 - u) + D * u) * v; }
    V tie = mul(v3(r[0], r[1], r[2]), mas(por(C_SOL, 0.30f * fmaxf(SOL.z, 0.05f) * (1 - 0.8f * GR)), por(C_CIE, 1.0f + 0.9f * GR))); return mix3(tie, mas(por(a, 0.55f), por(tie, 0.6f)), r[3]);
}
// El fondo: del rayo que no da en los globos. Las nubes son una superficie con relieve, blanda en los bordes.
static V fondo(const Cuadro *q, V o, V d, float pix) {
    const float Z = q->alto + o.z, B = q->nubez, A = B + q->nubeh; V c; float t = 1e9f;
    if (d.z < -1e-4f) { t = Z / -d.z; c = bruma(q, suelo(q, o, d, t, pix), d, t, Z, 0); } else c = cielo(d, 1);
    if (q->nubes <= 0) return c;
    if (Z > B && d.z < -1e-4f) {   // desde arriba (o dentro): se baja por la capa hasta tocar el relieve; a lo lejos, la capa se funde con el horizonte
        float a = Z > A ? (A - Z) / d.z : 0, b = (B - Z) / d.z, llena = paso(0.6f, 0.9f, q->nubes); const V ho = cielo(v3(d.x, d.y, 0), 0); if (a > 140000) return mix3(c, ho, llena); const int N = 46; float h0 = 0, t0 = a, tn = -1, j = azar((int)(d.x * 9e4f), (int)(d.y * 9e4f), (int)(d.z * 9e4f)) * 0.6f;
        for (int i = 0; i <= N; i++) {
            float s = a + (b - a) * fminf((i + j) / N, 1); V p = mas(o, por(d, s)); float h = q->alto + p.z - techo_nube(q, p.x + q->dx, p.y + q->dy);
            if (h < 0) { tn = i ? t0 + (s - t0) * h0 / (h0 - h) : s; break; } h0 = h; t0 = s;
        }
        if (tn >= 0) {
            V p = mas(o, por(d, tn)); float x = p.x + q->dx, y = p.y + q->dy, e = fmaxf(75, tn * pix * 2.0f), h = techo_nube(q, x, y), gx = (techo_nube(q, x + e, y) - techo_nube(q, x - e, y)) / (2 * e), gy = (techo_nube(q, x, y + e) - techo_nube(q, x, y - e)) / (2 * e);
            V n = uni(v3(-gx, -gy, 1)); float k = lim((h - B) / q->nubeh, 0, 1), so = 0; for (int i = 1; i <= 4; i++) { float s = 110.0f * i * i; so = fmaxf(so, techo_nube(q, x + SOL.x * s, y + SOL.y * s) - (h + SOL.z * s)); }
            float l = lim(0.42f + 0.66f * pe(n, SOL), 0, 1) * (1 - 0.62f * paso(0, 320, so)), fw = powf(fmaxf(0, pe(d, SOL)), 6), fl = 0.80f + 0.28f * fbm(x / 260, y / 260, 0.5f + TT * 0.02f, 4);
            V w = mas(por(C_SOL, (0.21f * l * (1 + 0.8f * fw) + 0.030f) * (0.45f + 0.55f * k)), por(mix3(C_CIE, C_HOR, 0.35f), (0.50f + 0.62f * k))); w = por(w, fl);
            float al = paso(0.0f, 0.24f, k); float lejos = paso(30000, 135000, tn); w = mix3(bruma(q, w, d, tn, Z, B), ho, lejos); c = mix3(mix3(c, ho, lejos * llena), w, al);
        }
    }
    return c;
}
// La luz de la hora que sea: hay que llamarla en cada cuadro, antes de dibujar.
static void luz_del_dia(const Cuadro *q) {
    if (!NUB) siembra(); TT = q->t; NO = q->noche; float a = q->solaz * 0.0174533f, e = q->solel * 0.0174533f; SOL = v3(sinf(a) * cosf(e), cosf(a) * cosf(e), sinf(e)); ALBA = 1 - paso(3, 24, q->solel); GR = q->gris;
    V dia = mix3(v3(3.05f, 2.90f, 2.62f), v3(3.1f, 1.45f, 0.52f), ALBA), cie = mix3(v3(0.075f, 0.165f, 0.390f), v3(0.070f, 0.110f, 0.240f), ALBA), hor = mix3(v3(0.42f, 0.55f, 0.70f), v3(0.42f, 0.33f, 0.33f), ALBA);
    C_SOL = mix3(por(dia, 1 - 0.93f * GR), v3(0.120f, 0.145f, 0.205f), NO); C_CIE = mix3(mix3(cie, v3(0.30f, 0.32f, 0.34f), GR), v3(0.0060f, 0.0100f, 0.0230f), NO); C_HOR = mix3(mix3(hor, v3(0.30f, 0.32f, 0.34f), GR), v3(0.0160f, 0.0230f, 0.0420f), NO);
    float so = paso(q->nubez + 0.35f * q->nubeh, q->nubez + 1.1f * q->nubeh, q->alto); C_REB = mix3(por(C_HOR, 0.35f), mas(por(C_SOL, 0.14f), por(C_HOR, 0.4f)), so);   // la nube de abajo devuelve la luz
    NIE = q->nubes > 0 ? 0.075f * paso(q->nubez - 140, q->nubez + 120, q->alto) * (1 - paso(q->nubez + 0.45f * q->nubeh, q->nubez + 0.80f * q->nubeh, q->alto)) : 0;
}
