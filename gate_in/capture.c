/*
 * capture.c  —  URU4500 via libfprint-2
 *
 * Output: PNG base64 500×550px (resize dari 384×290)
 *         Match dengan format HID DigitalPersona yang tersimpan di server.
 *
 * Compile:
 *   gcc capture.c -o capture \
 *       $(pkg-config --cflags --libs libfprint-2 glib-2.0) \
 *       -lpng -lm -Wall -O2
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <glib.h>
#include <libfprint-2/fprint.h>
#include <png.h>

/* ── Target resolusi (HID DigitalPersona web enrollment) ─── */
#define TARGET_W  500
#define TARGET_H  550

/* ── Bilinear resize grayscale ──────────────────────────────
 * src     : pixel buffer [src_h][src_w]
 * dst     : output buffer [dst_h][dst_w]  (caller allocate)
 */
static void resize_bilinear(const guchar *src, int src_w, int src_h,
                              guchar       *dst, int dst_w, int dst_h)
{
    double sx = (double)(src_w - 1) / (dst_w - 1);
    double sy = (double)(src_h - 1) / (dst_h - 1);

    for (int dy = 0; dy < dst_h; dy++) {
        double fy = dy * sy;
        int    y0 = (int)fy;
        int    y1 = y0 + 1 < src_h ? y0 + 1 : y0;
        double ty = fy - y0;

        for (int dx = 0; dx < dst_w; dx++) {
            double fx = dx * sx;
            int    x0 = (int)fx;
            int    x1 = x0 + 1 < src_w ? x0 + 1 : x0;
            double tx = fx - x0;

            double p00 = src[y0 * src_w + x0];
            double p10 = src[y0 * src_w + x1];
            double p01 = src[y1 * src_w + x0];
            double p11 = src[y1 * src_w + x1];

            double val = p00 * (1-tx) * (1-ty)
                       + p10 *    tx  * (1-ty)
                       + p01 * (1-tx) *    ty
                       + p11 *    tx  *    ty;

            dst[dy * dst_w + dx] = (guchar)(val + 0.5);
        }
    }
}

/* ── Encode grayscale buffer → PNG bytes di-memory ──────── */
typedef struct { guchar *data; gsize size; gsize cap; } MemBuf;

static void mem_write(png_structp p, png_bytep src, png_size_t len) {
    MemBuf *b = png_get_io_ptr(p);
    if (b->size + len > b->cap) {
        b->cap  = (b->size + len) * 2 + 4096;
        b->data = g_realloc(b->data, b->cap);
    }
    memcpy(b->data + b->size, src, len);
    b->size += len;
}
static void mem_flush(png_structp p) { (void)p; }

static guchar *encode_png(const guchar *pixels, int w, int h, gsize *out_len)
{
    png_structp png  = png_create_write_struct(PNG_LIBPNG_VER_STRING,
                                               NULL, NULL, NULL);
    if (!png) return NULL;
    png_infop info = png_create_info_struct(png);
    if (!info) { png_destroy_write_struct(&png, NULL); return NULL; }

    MemBuf buf = {NULL, 0, 0};
    if (setjmp(png_jmpbuf(png))) {
        png_destroy_write_struct(&png, &info);
        g_free(buf.data);
        return NULL;
    }

    png_set_write_fn(png, &buf, mem_write, mem_flush);
    png_set_IHDR(png, info, (png_uint_32)w, (png_uint_32)h,
                 8, PNG_COLOR_TYPE_GRAY,
                 PNG_INTERLACE_NONE,
                 PNG_COMPRESSION_TYPE_DEFAULT,
                 PNG_FILTER_TYPE_DEFAULT);
    png_set_compression_level(png, 6);
    png_write_info(png, info);

    for (int y = 0; y < h; y++)
        png_write_row(png, (png_bytep)(pixels + y * w));

    png_write_end(png, NULL);
    png_destroy_write_struct(&png, &info);

    *out_len = buf.size;
    return buf.data;
}

/* ── main ─────────────────────────────────────────────────── */
int main(void)
{
    GError    *error   = NULL;
    FpContext *ctx     = NULL;
    FpDevice  *dev     = NULL;
    FpImage   *image   = NULL;
    GPtrArray *devices = NULL;
    int        ret     = 0;

    ctx = fp_context_new();
    if (!ctx) {
        fprintf(stderr, "ERROR: Gagal membuat libfprint context\n");
        return 1;
    }

    devices = fp_context_get_devices(ctx);
    if (!devices || devices->len == 0) {
        fprintf(stderr, "ERROR: Fingerprint device tidak ditemukan!\n"
                        "Pastikan URU4500 sudah terhubung ke USB.\n");
        ret = 1; goto cleanup_ctx;
    }

    dev = FP_DEVICE(g_ptr_array_index(devices, 0));
    fprintf(stderr, "INFO: Device: %s\n", fp_device_get_name(dev));

    if (!fp_device_open_sync(dev, NULL, &error)) {
        fprintf(stderr, "ERROR: Gagal buka device: %s\n",
                error ? error->message : "unknown");
        g_clear_error(&error);
        ret = 1; goto cleanup_ctx;
    }

    fprintf(stderr, "WAITING: Tempelkan jari ke sensor...\n");
    fflush(stderr);

    image = fp_device_capture_sync(dev, TRUE, NULL, &error);
    if (!image) {
        fprintf(stderr, "ERROR: Capture gagal: %s\n",
                error ? error->message : "unknown");
        g_clear_error(&error);
        ret = 1; goto cleanup_dev;
    }

    {
        gsize         raw_len = 0;
        const guchar *raw     = fp_image_get_data(image, &raw_len);
        int           src_w   = fp_image_get_width(image);
        int           src_h   = fp_image_get_height(image);

        if (!raw || raw_len == 0) {
            fprintf(stderr, "ERROR: Data gambar kosong\n");
            ret = 1; goto cleanup_image;
        }

        fprintf(stderr, "INFO: Capture OK — %d×%d px (%zu bytes raw)\n",
                src_w, src_h, raw_len);

        /* ── Resize ke 500×550 ─────────────────────────── */
        guchar *resized = g_malloc(TARGET_W * TARGET_H);
        if (!resized) {
            fprintf(stderr, "ERROR: Out of memory\n");
            ret = 1; goto cleanup_image;
        }

        resize_bilinear(raw, src_w, src_h, resized, TARGET_W, TARGET_H);
        fprintf(stderr, "INFO: Resized %d×%d → %d×%d\n",
                src_w, src_h, TARGET_W, TARGET_H);

        /* ── Encode PNG ────────────────────────────────── */
        gsize   png_len = 0;
        guchar *png_buf = encode_png(resized, TARGET_W, TARGET_H, &png_len);
        g_free(resized);

        if (!png_buf || png_len == 0) {
            fprintf(stderr, "ERROR: Gagal encode PNG\n");
            g_free(png_buf);
            ret = 1; goto cleanup_image;
        }

        fprintf(stderr, "INFO: PNG %d×%d — %zu bytes\n",
                TARGET_W, TARGET_H, png_len);

        /* ── Base64 → stdout ───────────────────────────── */
        gchar *b64 = g_base64_encode(png_buf, png_len);
        g_free(png_buf);

        printf("%s\n", b64);
        fflush(stdout);

        fprintf(stderr, "INFO: Base64 — %zu chars (%.8s...)\n",
                strlen(b64), b64);
        g_free(b64);
    }

cleanup_image:
    g_object_unref(image);
cleanup_dev:
    fp_device_close_sync(dev, NULL, NULL);
cleanup_ctx:
    g_object_unref(ctx);
    return ret;
}
