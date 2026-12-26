/* noyau.c — calculs image du moteur « film » (documentaire animé) : pose de calques, maillages 3D, particules, bruit,
   eau, rayons de lumière, finition. Compilé à la première utilisation par noyau.py.
   Image : float32 RGB entrelacé, H x W x 3, valeurs 0..1 (les lumières peuvent dépasser 1, comprimées à la fin).
   Textures : uint8 RGBA prémultiplié, bord transparent d'au moins 1 px. */
#include <stdint.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <immintrin.h>

static inline float minf(float a, float b) { return a < b ? a : b; }
static inline float maxf(float a, float b) { return a > b ? a : b; }
static inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }

/* borne [xa, xb[ pour que lo <= a*x + b <= hi */
static inline void borner(float a, float b, float lo, float hi, float *xa, float *xb) {
    if (fabsf(a) < 1e-9f) { if (b < lo || b > hi) { *xa = 1; *xb = 0; } return; }
    float x0 = (lo - b) / a, x1 = (hi - b) / a;
    if (x0 > x1) { float t = x0; x0 = x1; x1 = t; }
    if (x0 > *xa) *xa = x0;
    if (x1 < *xb) *xb = x1;
}

static inline __m128 lire4(const uint8_t *p) {
    int v; memcpy(&v, p, 4);
    return _mm_cvtepi32_ps(_mm_cvtepu8_epi32(_mm_cvtsi32_si128(v)));
}

static inline __m128 bilin(const uint8_t *tex, int tw, int iu, int iv, int iu1, float fu, float fv) {
    const uint8_t *a = tex + 4 * ((size_t)iv * tw + iu), *b = tex + 4 * ((size_t)iv * tw + iu1);
    const uint8_t *c = a + 4 * (size_t)tw, *d = b + 4 * (size_t)tw;
    __m128 FU = _mm_set1_ps(fu), FV = _mm_set1_ps(fv);
    __m128 A = lire4(a), B = lire4(b), C = lire4(c), D = lire4(d);
    __m128 h = _mm_add_ps(A, _mm_mul_ps(_mm_sub_ps(B, A), FU));
    __m128 k = _mm_add_ps(C, _mm_mul_ps(_mm_sub_ps(D, C), FU));
    return _mm_add_ps(h, _mm_mul_ps(_mm_sub_ps(k, h), FV));
}

/* Pose affine. m : transformation inverse (pixel image -> texel). mode 0 normal, 1 additif, 2 écran. */
void poser(float *dst, int W, int H, const uint8_t *tex, int tw, int th, const float *m, float op, const float *mul,
           int mode, int boucle, int y0, int y1) {
    const float k = 1.0f / 255.0f;
    __m128 MUL = _mm_set_ps(k * op, mul[2] * k * op, mul[1] * k * op, mul[0] * k * op);
    if (y0 < 0) y0 = 0;
    if (y1 > H) y1 = H;
    for (int y = y0; y < y1; y++) {
        float u0 = m[0] * .5f + m[1] * (y + .5f) + m[2] - .5f, v0 = m[3] * .5f + m[4] * (y + .5f) + m[5] - .5f;
        float xa = 0, xb = W - 1;
        if (!boucle) borner(m[0], u0, 0.0f, tw - 1.001f, &xa, &xb);
        borner(m[3], v0, 0.0f, th - 1.001f, &xa, &xb);
        int ia = (int)ceilf(xa), ib = (int)floorf(xb);
        float *d = dst + 3 * ((size_t)y * W + ia);
        for (int x = ia; x <= ib; x++, d += 3) {
            float u = u0 + m[0] * x, v = v0 + m[3] * x;
            if (boucle) u -= floorf(u / tw) * tw;
            int iu = (int)u, iv = (int)v;
            int iu1 = iu + 1;
            if (boucle) { if (iu >= tw) iu = tw - 1; if (iu1 >= tw) iu1 = 0; }
            float px[4] __attribute__((aligned(16)));
            _mm_store_ps(px, _mm_mul_ps(bilin(tex, tw, iu, iv, iu1, u - iu, v - iv), MUL));
            float a = px[3];
            if (mode == 0) {
                if (a < 0.0015f) continue;
                float q = 1 - a;
                d[0] = d[0] * q + px[0]; d[1] = d[1] * q + px[1]; d[2] = d[2] * q + px[2];
            } else if (mode == 1) {
                d[0] += px[0]; d[1] += px[1]; d[2] += px[2];
            } else {
                d[0] += px[0] * maxf(0, 1 - d[0]); d[1] += px[1] * maxf(0, 1 - d[1]); d[2] += px[2] * maxf(0, 1 - d[2]);
            }
        }
    }
}

/* Maillage texturé en perspective. s : n x 8 (x, y, profondeur > 0, u, v en texels, lumière r g b). */
void maillage(float *dst, float *zb, int W, int H, const uint8_t *tex, int tw, int th, const float *s, const int32_t *tri,
              int nt, float op, int mode) {
    const float k = 1.0f / 255.0f;
    for (int i = 0; i < nt; i++) {
        const float *A = s + 8 * tri[3 * i], *B = s + 8 * tri[3 * i + 1], *C = s + 8 * tri[3 * i + 2];
        if (A[2] <= 0.01f || B[2] <= 0.01f || C[2] <= 0.01f) continue;
        float area = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]);
        if (fabsf(area) < 1e-4f) continue;
        if (area < 0) { const float *t = B; B = C; C = t; area = -area; }
        int x0 = (int)floorf(maxf(0, minf(A[0], minf(B[0], C[0])))), x1 = (int)ceilf(minf(W - 1, maxf(A[0], maxf(B[0], C[0]))));
        int y0 = (int)floorf(maxf(0, minf(A[1], minf(B[1], C[1])))), y1 = (int)ceilf(minf(H - 1, maxf(A[1], maxf(B[1], C[1]))));
        float ia = 1 / A[2], ib = 1 / B[2], ic = 1 / C[2], inv = 1 / area;
        for (int y = y0; y <= y1; y++) {
            float py = y + .5f;
            for (int x = x0; x <= x1; x++) {
                float pxx = x + .5f;
                float w0 = (C[0] - B[0]) * (py - B[1]) - (C[1] - B[1]) * (pxx - B[0]);
                float w1 = (A[0] - C[0]) * (py - C[1]) - (A[1] - C[1]) * (pxx - C[0]);
                float w2 = (B[0] - A[0]) * (py - A[1]) - (B[1] - A[1]) * (pxx - A[0]);
                if (w0 < 0 || w1 < 0 || w2 < 0) continue;
                w0 *= inv * ia; w1 *= inv * ib; w2 *= inv * ic;
                float z = 1 / (w0 + w1 + w2);
                size_t p = (size_t)y * W + x;
                if (zb && z >= zb[p]) continue;
                float u = (A[3] * w0 + B[3] * w1 + C[3] * w2) * z - .5f, v = (A[4] * w0 + B[4] * w1 + C[4] * w2) * z - .5f;
                u = clampf(u, 0, tw - 1.001f); v = clampf(v, 0, th - 1.001f);
                int iu = (int)u, iv = (int)v;
                float q[4] __attribute__((aligned(16)));
                _mm_store_ps(q, _mm_mul_ps(bilin(tex, tw, iu, iv, iu + 1, u - iu, v - iv), _mm_set1_ps(k * op)));
                float a = q[3];
                if (a < 0.004f) continue;
                float lr = (A[5] * w0 + B[5] * w1 + C[5] * w2) * z, lg = (A[6] * w0 + B[6] * w1 + C[6] * w2) * z,
                      lb = (A[7] * w0 + B[7] * w1 + C[7] * w2) * z;
                float *d = dst + 3 * p;
                if (mode == 1) { d[0] += q[0] * lr; d[1] += q[1] * lg; d[2] += q[2] * lb; continue; }
                d[0] = d[0] * (1 - a) + q[0] * lr; d[1] = d[1] * (1 - a) + q[1] * lg; d[2] = d[2] * (1 - a) + q[2] * lb;
                if (zb && a > .5f * op) zb[p] = z;
            }
        }
    }
}

/* Particules. p : n x 7 (x, y, rayon, r, g, b, a). forme 0 : halo gaussien additif ; 1 : disque doux additif (bokeh) ;
   2 : disque plein posé (over). */
void semer(float *dst, int W, int H, const float *p, int n, int forme) {
    for (int i = 0; i < n; i++, p += 7) {
        float x = p[0], y = p[1], r = p[2], a = p[6];
        if (a <= 0.002f || r <= 0.05f) continue;
        float R = forme == 0 ? r * 2.6f : r + 1.2f;
        int x0 = (int)floorf(x - R), x1 = (int)ceilf(x + R), y0 = (int)floorf(y - R), y1 = (int)ceilf(y + R);
        if (x1 < 0 || y1 < 0 || x0 >= W || y0 >= H) continue;
        if (x0 < 0) x0 = 0;
        if (y0 < 0) y0 = 0;
        if (x1 >= W) x1 = W - 1;
        if (y1 >= H) y1 = H - 1;
        float g = 1.0f / (2 * r * r * 0.42f), norm = 1.0f;
        if (forme == 0 && r < 0.9f) norm = r * r / 0.81f, g = 1.0f / (2 * .81f * 0.42f);
        for (int yy = y0; yy <= y1; yy++) {
            float dy = yy + .5f - y;
            float *d = dst + 3 * ((size_t)yy * W + x0);
            for (int xx = x0; xx <= x1; xx++, d += 3) {
                float dx = xx + .5f - x, d2 = dx * dx + dy * dy, v;
                if (forme == 0) v = expf(-d2 * g) * norm;
                else { v = clampf(r + .5f - sqrtf(d2), 0, 1); if (forme == 1) v *= 0.72f + 0.28f * d2 / (r * r + 1e-6f); }
                v *= a;
                if (v < 0.0008f) continue;
                if (forme == 2) { d[0] += (p[3] - d[0]) * v; d[1] += (p[4] - d[1]) * v; d[2] += (p[5] - d[2]) * v; }
                else { d[0] += p[3] * v; d[1] += p[4] * v; d[2] += p[5] * v; }
            }
        }
    }
}

/* ---- bruit de Perlin 3D ---- */
static uint8_t P[512];
static int pret = 0;
void graine(unsigned s) {
    uint8_t q[256];
    for (int i = 0; i < 256; i++) q[i] = i;
    for (int i = 255; i > 0; i--) { s = s * 1664525u + 1013904223u; int j = (s >> 16) % (i + 1); uint8_t t = q[i]; q[i] = q[j]; q[j] = t; }
    for (int i = 0; i < 512; i++) P[i] = q[i & 255];
    pret = 1;
}
static inline float fade(float t) { return t * t * t * (t * (t * 6 - 15) + 10); }
static inline float grad3(int h, float x, float y, float z) {
    h &= 15; float u = h < 8 ? x : y, v = h < 4 ? y : (h == 12 || h == 14 ? x : z);
    return ((h & 1) ? -u : u) + ((h & 2) ? -v : v);
}
static inline float perlin(float x, float y, float z) {
    int X = (int)floorf(x), Y = (int)floorf(y), Z = (int)floorf(z);
    x -= X; y -= Y; z -= Z; X &= 255; Y &= 255; Z &= 255;
    float u = fade(x), v = fade(y), w = fade(z);
    int A = P[X] + Y, AA = P[A & 511] + Z, AB = P[(A + 1) & 511] + Z, B = P[(X + 1) & 255] + Y, BA = P[B & 511] + Z, BB = P[(B + 1) & 511] + Z;
#define L(a, b, t) ((a) + ((b) - (a)) * (t))
    return L(L(L(grad3(P[AA & 511], x, y, z), grad3(P[BA & 511], x - 1, y, z), u),
               L(grad3(P[AB & 511], x, y - 1, z), grad3(P[BB & 511], x - 1, y - 1, z), u), v),
             L(L(grad3(P[(AA + 1) & 511], x, y, z - 1), grad3(P[(BA + 1) & 511], x - 1, y, z - 1), u),
               L(grad3(P[(AB + 1) & 511], x, y - 1, z - 1), grad3(P[(BB + 1) & 511], x - 1, y - 1, z - 1), u), v), w);
}
/* mode 0 : fbm (-1..1 env.) ; 1 : crêtes (0..1) ; 2 : billes (0..1). warp : déformation du domaine */
void bruit(float *out, int w, int h, float ox, float oy, float ex, float ey, float z, int oct, float gain, int mode, float warp) {
    if (!pret) graine(7);
    for (int j = 0; j < h; j++)
        for (int i = 0; i < w; i++) {
            float x = ox + i * ex, y = oy + j * ey;
            if (warp > 0) {
                float a = perlin(x * .8f + 3.1f, y * .8f + 7.7f, z * .7f), b = perlin(x * .8f - 5.3f, y * .8f + 1.9f, z * .7f + 4.f);
                x += warp * a; y += warp * b;
            }
            float s = 0, amp = 1, tot = 0, f = 1;
            for (int o = 0; o < oct; o++) {
                float n = perlin(x * f, y * f, z * (1 + .35f * o) + o * 17.3f);
                if (mode == 1) { n = 1 - fabsf(n) * 1.6f; n = n * n; }
                else if (mode == 2) n = fabsf(n) * 1.5f;
                s += amp * n; tot += amp; amp *= gain; f *= 2.03f;
            }
            out[(size_t)j * w + i] = s / tot;
        }
}

/* Rayons de lumière : flou radial depuis (lx, ly). src, out : h x w (un canal). */
void rayons(const float *src, float *out, int w, int h, float lx, float ly, int n, float portee, float decr) {
    for (int j = 0; j < h; j++)
        for (int i = 0; i < w; i++) {
            float dx = (lx - i) * portee / n, dy = (ly - j) * portee / n, x = i, y = j, s = 0, a = 1, tot = 0;
            for (int k = 0; k < n; k++) {
                int xi = (int)x, yi = (int)y;
                if (xi >= 0 && yi >= 0 && xi < w && yi < h) s += src[(size_t)yi * w + xi] * a;
                tot += a; a *= decr; x += dx; y += dy;
            }
            out[(size_t)j * w + i] = s / tot;
        }
}

/* Eau en perspective sous l'horizon yh. ciel : nc x 3, dégradé du ciel de l'horizon (0) au zénith (nc-1).
   par : [t, lx, force_reflet, agitation, r_lum, g_lum, b_lum, r_fond, g_fond, b_fond, echelle, derive_x, largeur_chemin, opacite] */
void eau(float *dst, int W, int H, float yh, const float *ciel, int nc, const float *par, int y1) {
    float t = par[0], lx = par[1], fr = par[2], ag = par[3], ech = par[10], dvx = par[11], larg = par[12], op = par[13];
    int y0 = (int)ceilf(yh); if (y0 < 0) y0 = 0; if (y1 > H) y1 = H;
    #define NV 7
    static const float dirx[NV] = {.95f, .55f, -.40f, .15f, -.85f, .72f, -.20f}, dirz[NV] = {.31f, .83f, .92f, -.99f, .53f, -.69f, .98f};
    static const float fq[NV] = {1.f, 1.7f, 2.9f, 4.7f, 7.6f, 12.3f, 19.7f}, am[NV] = {1.f, .62f, .40f, .26f, .17f, .115f, .08f},
                       vs[NV] = {.9f, 1.25f, 1.6f, 2.1f, 2.7f, 3.4f, 4.3f};
    for (int y = y0; y < y1; y++) {
        float dy = y + .5f - yh, z = 900.0f / (dy + 6.0f), att = 1.0f / (1 + z * .055f), prox = clampf(dy / (H - yh), 0, 1);
        float *d = dst + 3 * ((size_t)y * W);
        float fres = clampf(1.0f - prox * .82f, 0.12f, 1.0f);
        for (int x = 0; x < W; x++, d += 3) {
            float wx = ((x - W * .5f) * z / 900.0f + dvx) * ech, wz = z * ech, nx = 0, nz = 0;
            for (int k = 0; k < NV; k++) {
                float ph = (dirx[k] * wx + dirz[k] * wz) * fq[k] + t * vs[k] + k * 1.7f;
                float c = cosf(ph) * am[k] * (k < 3 ? 1.0f : att * 1.25f);
                nx += c * dirx[k]; nz += c * dirz[k];
            }
            if (prox > .06f) {                                   /* rides fines au premier plan */
                float q = prox * .55f, w1 = 2.6f * sinf(wx * 7.3f + wz * 3.1f + t * .9f), w2 = 2.9f * sinf(wx * -4.7f + wz * 8.9f - t * .7f),
                      a1 = wx * 34.f + wz * 21.f + t * 4.9f + w1 + w2, a2 = wx * -27.f + wz * 52.f + t * 5.7f + w2 * 1.3f - w1, a3 = wx * 61.f + wz * 73.f - t * 6.3f + 2.f * w1;
                float c1 = cosf(a1) * q * .34f, c2 = cosf(a2) * q * .42f, c3 = cosf(a3) * q * .30f;
                nx += c1 * .8f - c2 * .4f + c3 * .5f; nz += c1 * .5f + c2 * .9f + c3 * .8f;
            }
            nx *= ag; nz *= ag;
            float ref = clampf(.10f + .55f * prox * .35f + nz * .22f + fabsf(nx) * .05f, 0, 1) * (nc - 1);
            int ic = (int)ref; if (ic > nc - 2) ic = nc - 2; float fc = ref - ic;
            const float *ca = ciel + 3 * ic;
            float r = ca[0] + (ca[3] - ca[0]) * fc, g = ca[1] + (ca[4] - ca[1]) * fc, b = ca[2] + (ca[5] - ca[2]) * fc;
            float f2 = clampf(fres + nz * .30f, 0.04f, 1);
            r = par[7] * (1 - f2) + r * f2; g = par[8] * (1 - f2) + g * f2; b = par[9] * (1 - f2) + b * f2;
            float ex = (x + .5f - lx) / (larg * (.35f + 1.35f * prox)) + nx * (1.15f - .45f * prox);
            float sp = expf(-ex * ex * 1.6f), et = clampf((nz + .15f) * 1.5f, 0, 1);
            float s = fr * sp * (.16f + 1.35f * et * et * et) * (.55f + .45f * fres) * (1.f - .42f * prox);
            r += par[4] * s; g += par[5] * s; b += par[6] * s;
            d[0] += (r - d[0]) * op; d[1] += (g - d[1]) * op; d[2] += (b - d[2]) * op;
        }
    }
}

/* Ajoute une image réduite (h x w x 3, float) agrandie en bilinéaire à la taille W x H, avec un gain. mode 1 : écran */
void ajouter(float *dst, int W, int H, const float *src, int w, int h, const float *g, int mode) {
    float sx = (float)w / W, sy = (float)h / H;
    for (int y = 0; y < H; y++) {
        float v = (y + .5f) * sy - .5f; int iv = (int)floorf(v); float fv = v - iv;
        int v0 = iv < 0 ? 0 : iv, v1 = iv + 1 >= h ? h - 1 : iv + 1;
        const float *A = src + 3 * (size_t)v0 * w, *B = src + 3 * (size_t)v1 * w;
        float *d = dst + 3 * (size_t)y * W;
        for (int x = 0; x < W; x++, d += 3) {
            float u = (x + .5f) * sx - .5f; int iu = (int)floorf(u); float fu = u - iu;
            int u0 = iu < 0 ? 0 : iu, u1 = iu + 1 >= w ? w - 1 : iu + 1;
            for (int c = 0; c < 3; c++) {
                float a = A[3 * u0 + c] * (1 - fu) + A[3 * u1 + c] * fu, b = B[3 * u0 + c] * (1 - fu) + B[3 * u1 + c] * fu;
                float q = (a * (1 - fv) + b * fv) * g[c];
                d[c] += mode ? q * maxf(0, 1 - d[c] * .85f) : q;
            }
        }
    }
}

/* Teinte uniforme à travers un masque réduit (voile de brume, assombrissement) */
void voile(float *dst, int W, int H, const float *m, int w, int h, const float *c, float op) {
    float sx = (float)w / W, sy = (float)h / H;
    for (int y = 0; y < H; y++) {
        float v = (y + .5f) * sy - .5f; int iv = (int)floorf(v); float fv = v - iv;
        int v0 = iv < 0 ? 0 : iv, v1 = iv + 1 >= h ? h - 1 : iv + 1;
        const float *A = m + (size_t)v0 * w, *B = m + (size_t)v1 * w;
        float *d = dst + 3 * (size_t)y * W;
        for (int x = 0; x < W; x++, d += 3) {
            float u = (x + .5f) * sx - .5f; int iu = (int)floorf(u); float fu = u - iu;
            int u0 = iu < 0 ? 0 : iu, u1 = iu + 1 >= w ? w - 1 : iu + 1;
            float a = ((A[u0] * (1 - fu) + A[u1] * fu) * (1 - fv) + (B[u0] * (1 - fu) + B[u1] * fu) * fv) * op;
            a = clampf(a, 0, 1);
            d[0] += (c[0] - d[0]) * a; d[1] += (c[1] - d[1]) * a; d[2] += (c[2] - d[2]) * a;
        }
    }
}

/* Fondu de deux images à travers un masque pleine résolution (0 -> a, 1 -> b) */
void fondre(float *a, const float *b, const float *m, int n) {
    for (int i = 0; i < n; i++) { float q = m[i]; a[3*i] += (b[3*i] - a[3*i]) * q; a[3*i+1] += (b[3*i+1] - a[3*i+1]) * q; a[3*i+2] += (b[3*i+2] - a[3*i+2]) * q; }
}

/* Finition : exposition, courbe douce des hautes lumières, teinte ombres/lumières, vignette, grain, 8 bits.
   par : [expo, contraste, saturation, vignette, grain, ombre r g b, lumiere r g b, noir] */
void finir(const float *src, uint8_t *out, int W, int H, const float *par, const float *gr, int gw, int gh, int gx, int gy) {
    float ex = par[0], co = par[1], sa = par[2], vi = par[3], gn = par[4], noir = par[11];
    const float *om = par + 5, *lu = par + 8;
    for (int y = 0; y < H; y++) {
        float vy = (y - H * .5f) / (H * .62f);
        const float *s = src + 3 * (size_t)y * W; uint8_t *o = out + 3 * (size_t)y * W;
        const float *G = gr + (size_t)((y + gy) % gh) * gw;
        for (int x = 0; x < W; x++, s += 3, o += 3) {
            float vx = (x - W * .5f) / (W * .78f), v = 1 - vi * (vx * vx + vy * vy);
            v = clampf(v, .15f, 1);
            float r = maxf(s[0], 0) * ex * v, g = maxf(s[1], 0) * ex * v, b = maxf(s[2], 0) * ex * v;
            float l = .2126f * r + .7152f * g + .0722f * b;
            r = l + (r - l) * sa; g = l + (g - l) * sa; b = l + (b - l) * sa;
            float lc = clampf(l, 0, 1), wl = lc * lc, wo = (1 - lc) * (1 - lc);
            r += om[0] * wo + lu[0] * wl; g += om[1] * wo + lu[1] * wl; b += om[2] * wo + lu[2] * wl;
            float c[3] = {r, g, b};
            float n = G[(x + gx) % gw] * gn * (.55f + .9f * (1 - fabsf(2 * lc - 1)));
            for (int k = 0; k < 3; k++) {
                float q = maxf(c[k] - noir, 0);
                q = q + co * q * (1 - minf(q, 1)) * (q - .42f) * 1.6f;
                if (q > .78f) q = .78f + .22f * (1 - expf(-(q - .78f) / .22f));
                q = (q + n) * 255.0f + .5f;
                o[k] = (uint8_t)clampf(q, 0, 255);
            }
        }
    }
}
