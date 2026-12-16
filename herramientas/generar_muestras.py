"""Genera las imágenes de prueba (estilo azul digital) que usa el README.

Uso:  python herramientas/generar_muestras.py
Requiere: Pillow  (pip install pillow)
Las imágenes se guardan en la carpeta  muestras/
"""
from pathlib import Path
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "muestras"
SALIDA.mkdir(exist_ok=True)

FUENTES = {
    "fiel": RAIZ / "DigimojiFiel.ttf",
    "anime": RAIZ / "DigimojiAnime.ttf",
}
NOMBRES = {"fiel": "Digimoji Fiel", "anime": "Digimoji Anime"}
DESCRIPCION = {
    "fiel": "Como las tablas: kana delgados y redondeados",
    "anime": "Un solo grosor, puntas cuadradas",
}

# Paleta (igual que Muestra_Digimoji.png)
FONDO = (13, 17, 26)
TARJETA = (21, 26, 40)
BORDE = (34, 42, 62)
AZUL = (64, 190, 245)
AZUL_GLOW = (40, 150, 255)
TEXTO = (232, 236, 245)
GRIS = (140, 148, 168)

# Fuentes del sistema para las etiquetas (Yu Gothic trae latín + japonés)
WINFONTS = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"


def etiqueta(tam, negrita=False):
    nombre = "YuGothB.ttc" if negrita else "YuGothM.ttc"
    for ruta in (WINFONTS / nombre, WINFONTS / "msgothic.ttc"):
        if ruta.exists():
            return ImageFont.truetype(str(ruta), tam)
    return ImageFont.load_default(tam)


def digi(clave, tam):
    return ImageFont.truetype(str(FUENTES[clave]), tam)


def lienzo(ancho, alto):
    return Image.new("RGB", (ancho, alto), FONDO)


def tarjeta(img, caja, radio=22):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(caja, radio, fill=TARJETA, outline=BORDE, width=2)


def brillo(img, xy, texto, fuente, color=AZUL, glow=True, anchor="la"):
    """Dibuja texto con un resplandor suave tipo pantalla del anime."""
    if glow:
        capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(capa).text(xy, texto, font=fuente, fill=AZUL_GLOW + (200,), anchor=anchor)
        for radio, veces in ((14, 1), (5, 1)):
            difusa = capa.filter(ImageFilter.GaussianBlur(radio))
            for _ in range(veces):
                img.paste(difusa, (0, 0), difusa)
    ImageDraw.Draw(img).text(xy, texto, font=fuente, fill=color, anchor=anchor)


# ---------------------------------------------------------------- banner
def banner():
    W, H = 1800, 560
    img = lienzo(W, H)
    d = ImageDraw.Draw(img)
    # cuadrícula digital de fondo
    for x in range(0, W, 40):
        d.line([(x, 0), (x, H)], fill=(18, 24, 38))
    for y in range(0, H, 40):
        d.line([(0, y), (W, y)], fill=(18, 24, 38))
    brillo(img, (W // 2, 150), "デジモジ", digi("anime", 150), anchor="mm")
    brillo(img, (W // 2, 300), "DIGIMOJI", digi("anime", 110), anchor="mm")
    d = ImageDraw.Draw(img)
    d.text((W // 2, 415), "Digimoji Fiel  ·  Digimoji Anime", font=etiqueta(48, True), fill=TEXTO, anchor="mm")
    d.text((W // 2, 478), "Tipografías del alfabeto digital デジ文字 del Digimundo", font=etiqueta(30), fill=GRIS, anchor="mm")
    img.save(SALIDA / "banner.png")


# ---------------------------------------------------------- comparativa
FILAS_COMPARATIVA = [
    ("パロットモン", 84),
    ("アグモン ガブモン", 64),
    ("DIGIMON HOLA", 64),
    ("0123456789 ¿?¡!", 76),
]


def comparativa():
    W, H = 1800, 900
    img = lienzo(W, H)
    for i, clave in enumerate(("fiel", "anime")):
        x0 = 44 + i * 874
        tarjeta(img, (x0, 44, x0 + 838, H - 44))
        d = ImageDraw.Draw(img)
        d.text((x0 + 36, 80), NOMBRES[clave], font=etiqueta(40, True), fill=TEXTO)
        d.text((x0 + 36, 134), DESCRIPCION[clave], font=etiqueta(22), fill=GRIS)
        y = 200
        for texto, tam in FILAS_COMPARATIVA:
            ImageDraw.Draw(img).text((x0 + 36, y), texto, font=etiqueta(20), fill=GRIS)
            brillo(img, (x0 + 36, y + 36), texto, digi(clave, tam))
            y += tam + 90
    img.save(SALIDA / "comparativa.png")


# ------------------------------------------------------- tabla de kana
IZQ = ["あいうえお", "かきくけこ", "さしすせそ", "たちつてと", "なにぬねの",
       "がぎぐげご", "ざじずぜぞ", "だぢづでど"]
DER = ["はひふへほ", "まみむめも", "や ゆ よ", "らりるれろ", "わ を ん",
       "ばびぶべぼ", "ぱぴぷぺぽ", "ー    "]


def tabla_kana(clave):
    celda, alto_fila = 92, 128
    W = 60 + 10 * celda + 80 + 60
    H = 150 + len(IZQ) * alto_fila + 30
    img = lienzo(W, H)
    tarjeta(img, (20, 20, W - 20, H - 20))
    d = ImageDraw.Draw(img)
    d.text((60, 52), f"{NOMBRES[clave]} — Kana (ひらがな / カタカナ)", font=etiqueta(32, True), fill=TEXTO)
    fe, fg = etiqueta(22), digi(clave, 62)
    for col, bloque in enumerate((IZQ, DER)):
        x_base = 60 + col * (5 * celda + 80)
        for fila, kana in enumerate(bloque):
            y = 140 + fila * alto_fila
            for j, ch in enumerate(kana):
                if ch == " ":
                    continue
                cx = x_base + j * celda + celda // 2
                ImageDraw.Draw(img).text((cx, y), ch, font=fe, fill=GRIS, anchor="mt")
                brillo(img, (cx, y + 72), ch, fg, anchor="mm")
    img.save(SALIDA / f"kana-{clave}.png")


# ------------------------------------------------- alfabeto y números
def tabla_alfabeto(clave):
    celda, alto_fila = 104, 150
    letras = [chr(c) for c in range(ord("A"), ord("Z") + 1)]
    filas = [letras[:13], letras[13:], list("0123456789"), list("¿?¡!.,-~「」")]
    W = 60 * 2 + 13 * celda
    H = 140 + len(filas) * alto_fila + 20
    img = lienzo(W, H)
    tarjeta(img, (20, 20, W - 20, H - 20))
    ImageDraw.Draw(img).text((60, 52), f"{NOMBRES[clave]} — Alfabeto, números y signos",
                             font=etiqueta(32, True), fill=TEXTO)
    fe, fg = etiqueta(22), digi(clave, 66)
    for f, fila in enumerate(filas):
        y = 130 + f * alto_fila
        for j, ch in enumerate(fila):
            cx = 60 + j * celda + celda // 2
            lab = f"{ch}.{ch.lower()}" if ch.isalpha() and ch.isascii() else ch
            ImageDraw.Draw(img).text((cx, y), lab, font=fe, fill=GRIS, anchor="mt")
            brillo(img, (cx, y + 78), ch, fg, anchor="mm")
    img.save(SALIDA / f"alfabeto-{clave}.png")


# --------------------------------------------- frases / ejemplos oficiales
FRASES = [
    ("デジモン", "“Digimon” — escrito en el muslo de Garudamon"),
    ("デジタルモンスター", "“Digital Monster” — en el escudo Aegis de Dukemon"),
    ("INITIALIZE", "“Inicializar” — en la Omega Blade de Imperialdramon PM"),
    ("FORCED TERMINATION", "“Terminación forzada” — en la cola de Jesmon"),
]


def frases(clave):
    ancho = max(digi(clave, 80).getlength(t) for t, _ in FRASES)
    W, H = int(ancho) + 140, 140 + len(FRASES) * 170
    img = lienzo(W, H)
    tarjeta(img, (20, 20, W - 20, H - 20))
    ImageDraw.Draw(img).text((60, 52), f"{NOMBRES[clave]} — Inscripciones de Digimon",
                             font=etiqueta(32, True), fill=TEXTO)
    y = 130
    for texto, nota in FRASES:
        ImageDraw.Draw(img).text((60, y), nota, font=etiqueta(22), fill=GRIS)
        brillo(img, (60, y + 40), texto, digi(clave, 80))
        y += 170
    img.save(SALIDA / f"frases-{clave}.png")


# -------------------------------------------------- reto para descifrar
RETOS = ["アグモンはかせ", "デジプロファイル", "カオスディグレイド"]


def retos():
    for i, texto in enumerate(RETOS, 1):
        W = int(digi("anime", 92).getlength(texto)) + 110
        img = lienzo(W, 220)
        tarjeta(img, (14, 14, W - 14, 206))
        ImageDraw.Draw(img).text((50, 40), f"Reto {i}", font=etiqueta(24, True), fill=GRIS)
        brillo(img, (50, 85), texto, digi("anime", 92))
        img.save(SALIDA / f"reto-{i}.png")


if __name__ == "__main__":
    banner()
    comparativa()
    for c in FUENTES:
        tabla_kana(c)
        tabla_alfabeto(c)
        frases(c)
    retos()
    print("Listo:", ", ".join(sorted(p.name for p in SALIDA.glob("*.png"))))
