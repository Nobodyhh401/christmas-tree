#!/usr/bin/env python3
"""Build site/index.html: the tree with your photos built in, ready to upload anywhere.
Usage: python3 build-site.py /path/to/photos-folder [/path/to/song.mp3]"""
import base64, pathlib, struct, subprocess, sys, tempfile

def exif_orientation(b):
    """Read the EXIF orientation tag (1 = upright) from JPEG bytes."""
    i = 2
    while i + 4 < len(b) and b[i] == 0xFF:
        marker, size = b[i + 1], struct.unpack('>H', b[i + 2:i + 4])[0]
        if marker == 0xE1 and b[i + 4:i + 10] == b'Exif\0\0':
            t = b[i + 10:i + 2 + size]
            end = '<' if t[:2] == b'II' else '>'
            ifd = struct.unpack(end + 'I', t[4:8])[0]
            for k in range(struct.unpack(end + 'H', t[ifd:ifd + 2])[0]):
                e = t[ifd + 2 + 12 * k: ifd + 14 + 12 * k]
                if struct.unpack(end + 'H', e[:2])[0] == 0x0112:
                    return struct.unpack(end + 'H', e[8:10])[0]
        if marker == 0xDA: break
        i += 2 + size
    return 1

def strip_metadata(b):
    """Drop every APPn (EXIF/GPS/XMP/ICC…) and comment segment except the basic JFIF header."""
    out, i = bytearray(b[:2]), 2
    while i + 4 <= len(b) and b[i] == 0xFF:
        marker, size = b[i + 1], struct.unpack('>H', b[i + 2:i + 4])[0]
        if marker == 0xDA:                      # start of image data: keep the rest as is
            out += b[i:]; return bytes(out)
        if not (0xE1 <= marker <= 0xEF or marker == 0xFE):
            out += b[i:i + 2 + size]
        i += 2 + size
    return bytes(out)

here = pathlib.Path(__file__).resolve().parent
src_dir = pathlib.Path(sys.argv[1]).expanduser()
exts = {'.jpg', '.jpeg', '.png', '.heic', '.heif', '.webp', '.gif', '.tif', '.tiff'}
files = sorted(p for p in src_dir.iterdir() if p.suffix.lower() in exts)[:30]
if not files:
    sys.exit(f'No photos found in {src_dir}')
urls = []
with tempfile.TemporaryDirectory() as tmp:
    for i, f in enumerate(files):
        out = pathlib.Path(tmp) / f'p{i}.jpg'
        # shrink to 900px and re-encode as JPEG (also converts HEIC from iPhone)
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '78', '-Z', '900', str(f), '--out', str(out)],
                       check=True, capture_output=True)
        # bake the camera's rotation into the pixels, then remove all metadata (incl. GPS location)
        o = exif_orientation(out.read_bytes())
        turn = {3: ['-r', '180'], 6: ['-r', '90'], 8: ['-r', '270'], 2: ['-f', 'horizontal'], 4: ['-f', 'vertical'],
                5: ['-r', '90', '-f', 'horizontal'], 7: ['-r', '270', '-f', 'horizontal']}.get(o)
        if turn:
            subprocess.run(['sips', *turn, str(out)], check=True, capture_output=True)
        data = strip_metadata(out.read_bytes())
        assert b'Exif' not in data[:4096] and b'GPS' not in data[:65536]
        urls.append('"data:image/jpeg;base64,' + base64.b64encode(data).decode() + '"')
        print(f'  added {f.name}')
html = (here / 'index.html').read_text()
assert '/*__PHOTOS__*/' in html
html = html.replace('/*__PHOTOS__*/', ',\n'.join(urls), 1)
site = here / 'site'; site.mkdir(exist_ok=True)
for f in site.glob('song.*'): f.unlink()
import json, re, shutil
song = pathlib.Path(sys.argv[2]).expanduser() if len(sys.argv) > 2 else here / 'song.mp3'   # the song that plays by default
if song.exists():
    # re-encode to 128 kbps AAC so it loads faster on a phone
    subprocess.run(['afconvert', '-f', 'm4af', '-d', 'aac', '-b', '128000', str(song), str(site / 'song.m4a')], check=True)
    name = song.stem[:40] if len(sys.argv) > 2 else re.search(r"BUILTIN_SONG = \{.*?name: '([^']*)'", html).group(1)
    html = re.sub(r"const BUILTIN_SONG = .*?/\*__SONG__\*/;", 'const BUILTIN_SONG = ' + json.dumps({'url': 'song.m4a', 'name': name}) + ';', html, count=1)
    print(f'  added song {song.name}')
(site / 'index.html').write_text(html)
print(f'Built {site / "index.html"} with {len(urls)} photos ({len(html) // 1024} KB)')
