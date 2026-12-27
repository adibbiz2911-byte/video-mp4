# Iklan B2B: upgrade website (9:16, 22s)

Projek berasingan daripada video kanak-kanak; peraturan visual/audio dalam `CLAUDE.md` tidak terpakai di sini.

    python3 prep.py                 # potong produk, bersihkan plate, betulkan teks UI
    python3 audio.py                # sintesis muzik + SFX
    TMPDIR=/tmp node render.js 15 720 ../../preview/iklan-website-01.mp4
    TMPDIR=/tmp node render.js 30 1080 ../../output/<nama>.mp4

Kapsyen, harga, CTA dan logo ada dalam `scene.html`. Perlu: Python (Pillow, numpy), Playwright, FFmpeg, font Inter.
