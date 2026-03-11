/*
 * capture.c  —  URU4500 capture via libfprint-2 (v1.94.x)
 *
 * Compile:
 *   gcc capture.c -o capture $(pkg-config --cflags --libs libfprint-2 glib-2.0)
 *
 * Output:
 *   stdout  = base64 raw image  (exit 0 jika sukses)
 *   stderr  = status / error    (exit 1 jika gagal)
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <glib.h>
#include <libfprint-2/fprint.h>

int main(void)
{
    GError    *error   = NULL;
    FpContext *ctx     = NULL;
    FpDevice  *dev     = NULL;
    FpImage   *image   = NULL;
    GPtrArray *devices = NULL;
    int        ret     = 0;

    /* ── 1. Context ────────────────────────────────────── */
    ctx = fp_context_new();
    if (!ctx) {
        fprintf(stderr, "ERROR: Gagal membuat libfprint context\n");
        return 1;
    }

    /* ── 2. Cari device ─────────────────────────────────── */
    devices = fp_context_get_devices(ctx);

    if (!devices || devices->len == 0) {
        fprintf(stderr,
            "ERROR: Fingerprint device tidak ditemukan!\n"
            "Pastikan URU4500 sudah terhubung ke USB.\n");
        ret = 1;
        goto cleanup_ctx;
    }

    dev = FP_DEVICE(g_ptr_array_index(devices, 0));
    fprintf(stderr, "INFO: Device: %s\n", fp_device_get_name(dev));

    /* ── 3. Buka device ─────────────────────────────────── */
    if (!fp_device_open_sync(dev, NULL, &error)) {
        fprintf(stderr, "ERROR: Gagal buka device: %s\n",
                error ? error->message : "unknown");
        g_clear_error(&error);
        ret = 1;
        goto cleanup_ctx;
    }

    /* ── 4. Capture gambar ──────────────────────────────── */
    fprintf(stderr, "WAITING: Tempelkan jari ke sensor...\n");
    fflush(stderr);

    image = fp_device_capture_sync(dev, TRUE, NULL, &error);

    if (!image) {
        fprintf(stderr, "ERROR: Capture gagal: %s\n",
                error ? error->message : "unknown");
        g_clear_error(&error);
        ret = 1;
        goto cleanup_dev;
    }

    /* ── 5. Ambil raw data → Base64 ─────────────────────── */
    {
        /*
         * libfprint-2 v1.94.x:
         *   fp_image_get_data(FpImage *image, gsize *length)
         * Parameter kedua wajib diisi!
         */
        gsize         length = 0;
        const guchar *data   = fp_image_get_data(image, &length);

        if (!data || length == 0) {
            fprintf(stderr, "ERROR: Data gambar kosong\n");
            ret = 1;
            goto cleanup_image;
        }

        fprintf(stderr, "INFO: Capture OK (%zu bytes, %dx%d px)\n",
                length,
                fp_image_get_width(image),
                fp_image_get_height(image));

        gchar *b64 = g_base64_encode(data, length);
        printf("%s\n", b64);
        fflush(stdout);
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
