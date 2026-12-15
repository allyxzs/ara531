#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) com PIL:
a carteirinha de vacinação do Bento, carimbo animado no GIF."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
F = "/usr/share/fonts/truetype/dejavu/"
def fonte(nome, tam):
    return ImageFont.truetype(F + nome, tam)

SERIF = lambda t: fonte("DejaVuSerif.ttf", t)
SERIF_B = lambda t: fonte("DejaVuSerif-Bold.ttf", t)
SANS = lambda t: fonte("DejaVuSans.ttf", t)

PAPEL, MARROM, VERDE, VERM, AMBAR = "#fdf6e3", "#5b3a1e", "#2e6f5e", "#b3402e", "#b97a1c"


def patinha(d, cx, cy, r, cor):
    d.ellipse([cx - r, cy - r * 0.75, cx + r, cy + r * 0.85], fill=cor)
    for dx, dy, rr in [(-1.15, -0.95, 0.42), (-0.4, -1.25, 0.46), (0.4, -1.25, 0.46), (1.15, -0.95, 0.42)]:
        d.ellipse([cx + dx * r - rr * r, cy + dy * r - rr * r,
                   cx + dx * r + rr * r, cy + dy * r + rr * r], fill=cor)


def cena(quadro=0, total=12):
    img = Image.new("RGB", (820, 460), "#7a5c3e")
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, 820, 22):
        for y in range(0, 460, 22):
            d.ellipse([x, y, x + 3, y + 3], fill="#8a6a49")
    d.rounded_rectangle([60, 35, 760, 425], 16, fill=PAPEL, outline=MARROM, width=4)
    d.rounded_rectangle([60, 35, 760, 118], 16, fill=VERDE)
    d.rectangle([60, 95, 760, 118], fill=VERDE)
    d.ellipse([88, 52, 140, 104], fill=PAPEL)
    d.rectangle([108, 62, 120, 94], fill=VERM)
    d.rectangle([98, 72, 130, 84], fill=VERM)
    d.text((158, 56), "Carteirinha de Vacinação", font=SERIF_B(27), fill=PAPEL)
    d.text((158, 90), "ARA 531 · Pets — Bento, vira-lata caramelo", font=SERIF(16), fill="#d9ead9")
    # foto 3x4
    d.rectangle([92, 142, 222, 292], fill="#ffffff", outline=MARROM, width=3)
    patinha(d, 157, 228 + round(4 * math.sin(quadro * math.pi / 3)), 34, "#c98a4b")
    d.text((157, 304), "Bento", font=SERIF_B(24), fill=MARROM, anchor="ma")
    d.text((157, 334), "2 anos e 9 meses", font=SANS(14), fill="#8a6d4b", anchor="ma")
    d.text((157, 356), "12,4 kg · carteira 75%", font=SANS(14), fill="#8a6d4b", anchor="ma")
    d.text((157, 378), "ração 246 g/dia", font=SANS(14), fill="#8a6d4b", anchor="ma")
    for x in range(248, 248 + 1):
        for y in range(135, 410, 10):
            d.line([x, y, x, y + 5], fill="#c9a86a", width=2)
    linhas = [("Giárdia", "2025-11-02", "VENCIDA -43d", VERM),
              ("Gripe canina", "2025-12-28", "REFORÇO +13d", AMBAR),
              ("V10", "2026-01-20", "EM DIA +36d", "#4d7c4d"),
              ("Antirrábica", "2026-01-20", "EM DIA +36d", "#4d7c4d"),
              ("Antipulgas", "2026-11-18", "REFORÇO +3d", AMBAR)]
    y = 150
    d.text((272, y - 24), "Vacina", font=SERIF_B(15), fill=VERDE)
    d.text((440, y - 24), "Aplicada", font=SERIF_B(15), fill=VERDE)
    d.text((545, y - 24), "Carimbo", font=SERIF_B(15), fill=VERDE)
    for i, (nome, data, carimbo, cor) in enumerate(linhas):
        d.text((272, y), nome, font=SERIF(18), fill="#3c2a18")
        d.text((440, y), data, font=SANS(16), fill="#3c2a18")
        # carimbo da 1ª linha "bate" no GIF: escala/opacidade animadas
        if i == 0:
            t = min(1.0, quadro / 5) if total > 1 else 1.0
            escala = 1.6 - 0.6 * t
            alfa = int(90 + 165 * t)
        else:
            escala, alfa = 1.0, 255
        f = SERIF_B(int(14 * escala))
        larg = d.textlength(carimbo, font=f) + 18
        cx, cy = 640, y + 11
        selo = Image.new("RGBA", (int(larg) + 8, int(30 * escala) + 8), (0, 0, 0, 0))
        sd = ImageDraw.Draw(selo)
        rgb = tuple(int(cor[j:j + 2], 16) for j in (1, 3, 5)) + (alfa,)
        sd.rounded_rectangle([2, 2, selo.width - 3, selo.height - 3], 6, outline=rgb, width=3)
        sd.text((selo.width / 2, selo.height / 2), carimbo, font=f, fill=rgb, anchor="mm")
        selo = selo.rotate(4, expand=True, resample=Image.BICUBIC)
        img.paste(selo, (int(cx - selo.width / 2), int(cy - selo.height / 2)), selo)
        y += 48
        for x in range(272, 735, 8):
            d.point((x, y - 14), fill="#c9a86a")
    d.text((272, 392), "Não substitui o veterinário · 127.0.0.1:5310",
           font=SERIF(14), fill="#8a6d4b")
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(11).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(i) for i in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=140, loop=0)
    print("assets gerados: print.png, demo.gif (12 quadros)")


if __name__ == "__main__":
    main()
