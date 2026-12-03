"""Generate the PWA icons (PNG) without external libraries.
Design: dark background with two HP-style bars (blue = me, red = opponent).
Run: python tools/make_icons.py  -> writes src/pwa/icon-*.png"""
import os, struct, zlib

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(H, 'src', 'pwa')

BG = (21, 32, 43)
TRACK = (36, 50, 65)
ME = (61, 125, 235)
OP = (226, 76, 64)
SS = 4  # supersampling for anti-aliasing


def rrect(x, y, x0, y0, x1, y1, r):
    """True if (x, y) is inside the rounded rectangle."""
    if x < x0 or x > x1 or y < y0 or y > y1:
        return False
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def shapes(u):
    """Shapes in unit coordinates (0..1), drawn in order. Kept inside the maskable safe zone (center 80%)."""
    bh, r = 0.13, 0.065
    return [
        (TRACK, (0.20, 0.30, 0.80, 0.30 + bh)),
        (ME, (0.20, 0.30, 0.68, 0.30 + bh)),
        (TRACK, (0.20, 0.57, 0.80, 0.57 + bh)),
        (OP, (0.20, 0.57, 0.46, 0.57 + bh)),
    ], r


def render(size):
    rows = []
    shp, r = shapes(size)
    for py in range(size):
        row = bytearray([0])
        for px in range(size):
            acc = [0, 0, 0]
            for sy in range(SS):
                for sx in range(SS):
                    x = (px + (sx + 0.5) / SS) / size
                    y = (py + (sy + 0.5) / SS) / size
                    c = BG
                    for col, (x0, y0, x1, y1) in shp:
                        if rrect(x, y, x0, y0, x1, y1, r):
                            c = col
                    acc[0] += c[0]; acc[1] += c[1]; acc[2] += c[2]
            n = SS * SS
            row += bytes((acc[0] // n, acc[1] // n, acc[2] // n))
        rows.append(bytes(row))
    raw = b''.join(rows)

    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for s in (180, 192, 512):
        with open(os.path.join(OUT, f'icon-{s}.png'), 'wb') as f:
            f.write(render(s))
        print('wrote', f'icon-{s}.png')
