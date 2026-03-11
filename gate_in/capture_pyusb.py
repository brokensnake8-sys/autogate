"""
capture_pyusb.py — URU4500 capture via pyusb (tanpa libfprint)
Protocol: Digital Persona URU4500 (05ba:000a)
Output: Base64 PNG 500x550px ke stdout
"""

import usb.core
import usb.util
import struct
import time
import sys
import io
import base64

VENDOR_ID   = 0x05ba
PRODUCT_ID  = 0x000a
IMG_WIDTH   = 500
IMG_HEIGHT  = 550
IMG_SIZE    = IMG_WIDTH * IMG_HEIGHT

EP_INTR     = 0x81
EP_BULK_IN  = 0x82

CTRL_IN  = usb.util.CTRL_IN  | usb.util.CTRL_TYPE_VENDOR | usb.util.CTRL_RECIPIENT_DEVICE
CTRL_OUT = usb.util.CTRL_OUT | usb.util.CTRL_TYPE_VENDOR | usb.util.CTRL_RECIPIENT_DEVICE

REQ_GET_HWSTAT  = 0x01
REQ_SET_HWSTAT  = 0x03
REQ_FINGER_DET  = 0x04
REQ_READ_IMAGE  = 0x06
REQ_ABORT       = 0x07

def log(msg):
    print(msg, file=sys.stderr)

def ctrl_read(dev, req, value=0, length=8):
    return bytes(dev.ctrl_transfer(CTRL_IN, req, value, 0, length, timeout=2000))

def ctrl_write(dev, req, value=0, data=b''):
    dev.ctrl_transfer(CTRL_OUT, req, value, 0, data, timeout=2000)

def open_device():
    dev = usb.core.find(idVendor=VENDOR_ID, idProduct=PRODUCT_ID)
    if dev is None:
        log("ERROR: URU4500 tidak ditemukan!")
        sys.exit(1)
    try:
        if dev.is_kernel_driver_active(0):
            dev.detach_kernel_driver(0)
            log("Kernel driver dilepas")
    except Exception as e:
        log(f"Warning detach: {e}")
    try:
        dev.set_configuration()
        usb.util.claim_interface(dev, 0)
    except Exception as e:
        log(f"Warning init: {e}")
    return dev

def close_device(dev):
    try:
        ctrl_write(dev, REQ_ABORT)
    except:
        pass
    try:
        usb.util.release_interface(dev, 0)
        dev.attach_kernel_driver(0)
    except:
        pass

def init_sensor(dev):
    try:
        stat = ctrl_read(dev, REQ_GET_HWSTAT, length=1)[0]
        log(f"HW Status: {hex(stat)}")
        if stat & 0x80:
            ctrl_write(dev, REQ_SET_HWSTAT, data=bytes([stat & ~0x80]))
            time.sleep(0.3)
            stat = ctrl_read(dev, REQ_GET_HWSTAT, length=1)[0]
            log(f"HW Status setelah wakeup: {hex(stat)}")
    except Exception as e:
        log(f"Warning init sensor: {e}")

def wait_for_finger(dev, timeout=15):
    log("Menunggu jari ditempelkan...")
    start = time.time()
    while time.time() - start < timeout:
        try:
            # Cek finger status via control read
            data = ctrl_read(dev, REQ_GET_HWSTAT, length=1)
            stat = data[0]
            log(f"  HWSTAT: {hex(stat)}")
            # Bit 0x01 = finger present (URU4500)
            if stat & 0x01:
                log("Jari terdeteksi!")
                return True
        except Exception as e:
            log(f"Poll error: {e}")
        time.sleep(0.3)
    return False

def capture_image(dev):
    try:
        ctrl_write(dev, REQ_READ_IMAGE)
    except Exception as e:
        log(f"Warning trigger: {e}")
    time.sleep(0.2)

    raw_data = bytearray()
    log("Membaca image data...")
    for i in range(50):
        try:
            chunk = bytes(dev.read(EP_BULK_IN, 8192, timeout=3000))
            if chunk:
                raw_data.extend(chunk)
                log(f"  Chunk {i+1}: {len(chunk)} bytes (total: {len(raw_data)})")
        except usb.core.USBTimeoutError:
            if len(raw_data) > 0:
                break
        except Exception as e:
            log(f"Bulk read error: {e}")
            break
        if len(raw_data) >= IMG_SIZE:
            break

    log(f"Total: {len(raw_data)} bytes (expected: {IMG_SIZE})")
    return bytes(raw_data)

def raw_to_png_b64(raw_bytes):
    if len(raw_bytes) >= IMG_SIZE:
        img_data = raw_bytes[:IMG_SIZE]
    else:
        img_data = raw_bytes + b'\x00' * (IMG_SIZE - len(raw_bytes))

    try:
        from PIL import Image, ImageOps
        img = Image.frombytes('L', (IMG_WIDTH, IMG_HEIGHT), img_data)
        img = ImageOps.autocontrast(img)
        img_p = img.convert('P')
        buf = io.BytesIO()
        img_p.save(buf, format='PNG')
        return base64.b64encode(buf.getvalue()).decode('utf-8')
    except ImportError:
        import zlib
        def chunk(t, d):
            c = t + d
            return struct.pack('>I', len(d)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
        filtered = b''.join(b'\x00' + img_data[y*IMG_WIDTH:(y+1)*IMG_WIDTH] for y in range(IMG_HEIGHT))
        png  = b'\x89PNG\r\n\x1a\n'
        png += chunk(b'IHDR', struct.pack('>IIBBBBB', IMG_WIDTH, IMG_HEIGHT, 8, 0, 0, 0, 0))
        png += chunk(b'IDAT', zlib.compress(filtered, 6))
        png += chunk(b'IEND', b'')
        return base64.b64encode(png).decode('utf-8')

def main():
    dev = open_device()
    try:
        init_sensor(dev)
        if not wait_for_finger(dev, timeout=15):
            log("ERROR: Timeout - tidak ada jari dalam 15 detik")
            sys.exit(1)
        time.sleep(0.05)
        raw = capture_image(dev)
        if len(raw) < 10000:
            log(f"ERROR: Data terlalu kecil ({len(raw)} bytes)")
            sys.exit(1)
        print(raw_to_png_b64(raw))
    finally:
        close_device(dev)

if __name__ == '__main__':
    main()
