#!/usr/bin/env python3
"""Modifiye güncellemesi (2026-12) görselleri: kahraman zemini, önce/sonra Şahin, oyuncu garajları, paylaşım (OG) görselleri.

Kaynaklar oyunun Play mağaza v2 hattından (yazısız ham kareler) ve modifiye tanıtım sahnesinden gelir:
  ~/Projects/social_media/play_tanitim_modifiye/ana_gorsel_1920x1080.png   (Blender: neon önünde 5 modifiyeli araç)
  ~/Projects/social_media/play_store_v2/work/prova/*.png                  (3840x2160 oyun kareleri, oyuncu adları silinmiş)
Video: ~/Projects/social_media/play_store_v2/teslim/video/AutoYard_fragman_1920x1080.mp4 → --video ile 720p + 480p sessiz.

Kullanım: python3 tools/make_mod_images.py [--video]
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HOME = os.path.expanduser("~")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "src", "assets")
PROVA = os.path.join(HOME, "Projects/social_media/play_store_v2/work/prova")
NEON = os.path.join(HOME, "Projects/social_media/play_tanitim_modifiye/ana_gorsel_1920x1080.png")
TRAILER = os.path.join(HOME, "Projects/social_media/play_store_v2/teslim/video/AutoYard_fragman_1920x1080.mp4")
BRAND = os.path.join(HOME, "Projects/car-town-remake/assets/branding")
ALFA = os.path.join(HOME, "Projects/car-town-remake/ui/theme/fonts/AlfaSlabOne-Regular.ttf")
LANGS = ["tr", "en", "es", "de", "fr"]

OG_TITLE = {
    "tr": "MODİFİYE DÜKKÂNI AÇILDI!",
    "en": "THE TUNING SHOP IS OPEN!",
    "es": "¡ABRIÓ EL TALLER DE TUNING!",
    "de": "DIE TUNING-WERKSTATT IST OFFEN!",
    "fr": "L'ATELIER DE TUNING EST OUVERT !",
}
OG_PILL = {
    "tr": "ÜCRETSİZ · GOOGLE PLAY & APP STORE",
    "en": "FREE ON GOOGLE PLAY & THE APP STORE",
    "es": "GRATIS EN GOOGLE PLAY Y APP STORE",
    "de": "GRATIS BEI GOOGLE PLAY & IM APP STORE",
    "fr": "GRATUIT SUR GOOGLE PLAY ET L'APP STORE",
}


def webp(im, path, width, quality=72):
    h = round(im.height * width / im.width)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.resize((width, h), Image.LANCZOS).save(path, "WEBP", quality=quality, method=6)
    print(f"{os.path.relpath(path, ROOT)}  {width}x{h}  {os.path.getsize(path) // 1024} KB")


def prova(name, box=None):
    im = Image.open(os.path.join(PROVA, name + ".png")).convert("RGB")
    return im.crop(box) if box else im


def main_images():
    out = os.path.join(ASSETS, "img")
    # Kahraman zemini: neon sahnesi (yazısız)
    neon = Image.open(NEON).convert("RGB")
    for w in (768, 1280, 1920):
        webp(neon, f"{out}/mod/neon-{w}.webp", w, 70)
    # Önce / sonra: aynı kadrajda tozlu Şahin ve modifiyeli Şahin (Play görseli 5'in kaynağı)
    box = (680, 255, 3080, 1605)
    for name, src in (("sahin-once", "S_worn_0"), ("sahin-sonra", "S_mod_0")):
        im = prova(src, box)
        for w in (640, 1280):
            webp(im, f"{out}/mod/{name}-{w}.webp", w, 74)
    # Oyuncu garajları (adlar ham karede temizlendi)
    for name, src in (("garaj-neon", "F_eTm_0"), ("garaj-sergi", "F_aYZ_0"), ("garaj-tugla", "F_GL_0")):
        im = prova(src)
        for w in (640, 960):
            webp(im, f"{out}/garages/{name}-{w}.webp", w, 70)
    # Panorama: dev koleksiyonlu garaj, geniş şerit (21:9'dan da geniş: 32:9)
    pano = prova("pano_son_0")
    x0 = 300
    strip = pano.crop((x0, 0, x0 + 7680, 2160))
    for w in (960, 1920):
        webp(strip, f"{out}/garages/panorama-{w}.webp", w, 70)


def og():
    logo = Image.open(os.path.join(BRAND, "autoyard_logo.png")).convert("RGBA")
    logo = logo.crop(logo.getbbox())
    base = Image.open(NEON).convert("RGB")
    base = base.resize((1200, round(base.height * 1200 / base.width)), Image.LANCZOS)
    top = (base.height - 630) // 2 + 20
    base = base.crop((0, top, 1200, top + 630)).convert("RGBA")
    shade = Image.new("RGBA", (1200, 630))
    d = ImageDraw.Draw(shade)
    for y in range(630):
        a = int(40 + 200 * max(0.0, (y - 250) / 380) ** 1.3)
        d.line([(0, y), (1200, y)], fill=(8, 12, 36, a))
    for y in range(160):
        d.line([(0, y), (1200, y)], fill=(8, 12, 36, int(120 * (1 - y / 160))))
    for lang in LANGS:
        im = Image.alpha_composite(base, shade)
        lw = 560
        lg = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
        sh = Image.new("RGBA", im.size)
        sh.paste((0, 0, 0, 150), ((1200 - lw) // 2 + 5, 34 + 9), lg)
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(9)))
        im.alpha_composite(lg, ((1200 - lw) // 2, 34))
        d = ImageDraw.Draw(im)
        size = 64
        font = ImageFont.truetype(ALFA, size)
        while d.textlength(OG_TITLE[lang], font=font) > 1100:
            size -= 2
            font = ImageFont.truetype(ALFA, size)
        glow = Image.new("RGBA", im.size)
        ImageDraw.Draw(glow).text((600, 468), OG_TITLE[lang], font=font, fill=(0, 0, 0, 190), anchor="mm")
        im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(8)))
        d = ImageDraw.Draw(im)
        d.text((600, 462), OG_TITLE[lang], font=font, fill=(255, 214, 74), anchor="mm", stroke_width=7, stroke_fill=(30, 18, 8))
        pill = ImageFont.truetype(ALFA, 26)
        label = OG_PILL[lang]
        tw = d.textlength(label, font=pill)
        x0, y0 = 600 - tw / 2 - 26, 526
        d.rounded_rectangle((x0, y0, x0 + tw + 52, y0 + 54), radius=27, fill=(255, 255, 255), outline=(255, 196, 58), width=4)
        d.text((600, y0 + 28), label, font=pill, fill=(14, 33, 94), anchor="mm")
        path = os.path.join(ASSETS, f"img/og-{lang}.jpg")
        im.convert("RGB").save(path, "JPEG", quality=84, optimize=True, progressive=True)
        print("og", lang, os.path.getsize(path) // 1024, "KB")


def video():
    out = os.path.join(ASSETS, "video")
    for h, crf, name in ((720, 34, "fragman-720.mp4"), (480, 35, "fragman-480.mp4")):
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", TRAILER, "-an", "-vf", f"scale=-2:{h}:flags=lanczos,fps=30",
             "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p", "-profile:v", "high",
             "-movflags", "+faststart", os.path.join(out, name)],
            check=True,
        )
        print(name, os.path.getsize(os.path.join(out, name)) // 1024, "KB")
    poster = subprocess.run(["ffmpeg", "-v", "error", "-ss", "1", "-i", TRAILER, "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
                            check=True, capture_output=True).stdout
    import io
    im = Image.open(io.BytesIO(poster)).convert("RGB")
    for w in (640, 960, 1280):
        webp(im, os.path.join(ASSETS, f"img/poster/fragman-{w}.webp"), w, 72)


if __name__ == "__main__":
    main_images()
    og()
    if "--video" in sys.argv:
        video()
