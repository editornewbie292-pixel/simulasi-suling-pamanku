#!/usr/bin/env python3
"""Hapus watermark/logo/teks di area tetap dengan inpainting OpenCV.

Gambar:
  python3 inpaint.py in.png out.png --box x,y,w,h [--box ...]
Video (audio asli disalin):
  python3 inpaint.py in.mp4 out.mp4 --box x,y,w,h [--start 0 --end 12.5]
Masker sendiri (putih = area yang dihapus):
  python3 inpaint.py in.png out.png --mask mask.png

Opsi:
  --radius N     radius inpainting (default 5)
  --pad N        perlebar setiap kotak N piksel (default 4)
  --method ns    pakai Navier-Stokes, default telea
  --crf N        kualitas video (default 18)
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

import cv2
import numpy as np

VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}


def build_mask(shape, boxes, mask_path, pad):
    h, w = shape[:2]
    if mask_path:
        m = cv2.imread(mask_path, cv2.IMREAD_GRAYSCALE)
        if m is None:
            sys.exit(f"Masker tidak terbaca: {mask_path}")
        m = cv2.resize(m, (w, h), interpolation=cv2.INTER_NEAREST)
        _, m = cv2.threshold(m, 127, 255, cv2.THRESH_BINARY)
        return m
    m = np.zeros((h, w), np.uint8)
    for b in boxes:
        x, y, bw, bh = (int(v) for v in b.split(","))
        x0, y0 = max(0, x - pad), max(0, y - pad)
        x1, y1 = min(w, x + bw + pad), min(h, y + bh + pad)
        m[y0:y1, x0:x1] = 255
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--box", action="append", default=[])
    ap.add_argument("--mask")
    ap.add_argument("--radius", type=int, default=5)
    ap.add_argument("--pad", type=int, default=4)
    ap.add_argument("--method", choices=["telea", "ns"], default="telea")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--crf", type=int, default=18)
    a = ap.parse_args()
    if not a.box and not a.mask:
        sys.exit("Beri minimal satu --box x,y,w,h atau --mask")
    flag = cv2.INPAINT_TELEA if a.method == "telea" else cv2.INPAINT_NS

    if os.path.splitext(a.input)[1].lower() not in VIDEO_EXT:
        img = cv2.imread(a.input, cv2.IMREAD_UNCHANGED)
        if img is None:
            sys.exit(f"Gambar tidak terbaca: {a.input}")
        alpha = None
        if img.ndim == 3 and img.shape[2] == 4:
            alpha, img = img[:, :, 3], img[:, :, :3]
        m = build_mask(img.shape, a.box, a.mask, a.pad)
        out = cv2.inpaint(img, m, a.radius, flag)
        if alpha is not None:
            out = np.dstack([out, alpha])
        cv2.imwrite(a.output, out)
        print(f"Selesai: {a.output}")
        return

    cap = cv2.VideoCapture(a.input)
    if not cap.isOpened():
        sys.exit(f"Video tidak terbaca: {a.input}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    m = build_mask((h, w), a.box, a.mask, a.pad)

    tmpdir = tempfile.mkdtemp()
    silent = os.path.join(tmpdir, "video.mp4")
    enc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
         "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264",
         "-crf", str(a.crf), "-preset", "medium", "-pix_fmt", "yuv420p", silent],
        stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        t = i / fps
        if t >= a.start and (a.end is None or t <= a.end):
            frame = cv2.inpaint(frame, m, a.radius, flag)
        enc.stdin.write(frame.tobytes())
        i += 1
        if i % 100 == 0:
            print(f"  {i}/{total} frame", file=sys.stderr)
    cap.release()
    enc.stdin.close()
    enc.wait()
    # Gabungkan dengan audio asli (kalau ada)
    r = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", a.input,
         "-map", "0:v", "-map", "1:a?", "-c:v", "copy", "-c:a", "copy", "-shortest", a.output])
    if r.returncode != 0:
        shutil.copy(silent, a.output)
    shutil.rmtree(tmpdir, ignore_errors=True)
    print(f"Selesai: {a.output} ({i} frame)")


if __name__ == "__main__":
    main()
