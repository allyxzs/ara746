"""Gera logo.svg, print.png e demo.gif (PIL): corrente de elos metálicos."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(__file__), "..")
ETAPAS = ["commit", "build", "teste", "artefato", "publicação"]


def fonte(tam):
    for caminho in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tam)
    return ImageFont.load_default()


def cena(destaque=-1, selo=False):
    img = Image.new("RGB", (1200, 750), (32, 36, 42))
    d = ImageDraw.Draw(img)
    d.text((48, 40), "ARA 746 · Proveniência de Build", font=fonte(40), fill=(232, 227, 213))
    d.text((48, 96), "cadeia de custódia: cada elo carrega o hash do anterior",
           font=fonte(22), fill=(154, 163, 173))
    for i, etapa in enumerate(ETAPAS):
        x = 70 + i * 218
        cor = (201, 57, 43) if i == destaque else ((200, 162, 74) if i % 2 else (143, 151, 163))
        caixa = [x, 210, x + 190, 330] if i % 2 == 0 else [x + 35, 175, x + 155, 365]
        d.rounded_rectangle(caixa, radius=58, outline=cor, width=22)
        d.rounded_rectangle([caixa[0] + 16, caixa[1] + 16, caixa[2] - 16, caixa[3] - 16],
                            radius=44, outline=(70, 76, 84), width=3)
        # etiqueta de evidência pendurada
        d.line([x + 95, 360, x + 95, 400], fill=(200, 162, 74), width=3)
        d.rounded_rectangle([x + 5, 400, x + 185, 540], radius=6, fill=(239, 230, 207))
        d.ellipse([x + 86, 408, x + 104, 426], outline=(150, 130, 90), width=3)
        d.text((x + 20, 438), etapa.upper(), font=fonte(20), fill=(51, 48, 42))
        d.text((x + 20, 472), f"hash {sum(etapa.encode())*7919 % 10**10:010d}…", font=fonte(16), fill=(122, 92, 20))
        d.text((x + 20, 500), "íntegro ✓" if i != destaque else "ADULTERADO ✗",
               font=fonte(18), fill=(46, 110, 60) if i != destaque else (201, 57, 43))
    if selo:
        d.rounded_rectangle([330, 600, 870, 668], radius=8, outline=(200, 162, 74), width=4)
        d.text((360, 618), "SELO FINAL · 5/5 ELOS ÍNTEGROS ✓", font=fonte(26), fill=(233, 201, 121))
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(selo=True).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(destaque=i) for i in range(5)] + [cena(selo=True)] * 3
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=650, loop=0)
    elos = "".join(
        f'<rect x="{18 + i * 30}" y="{34 if i % 2 else 22}" width="42" height="30" rx="15" '
        f'fill="none" stroke="{"#c8a24a" if i % 2 else "#8f97a3"}" stroke-width="8"/>'
        for i in range(4))
    logo = (f'<svg xmlns="http://www.w3.org/2000/svg" width="180" height="90" '
            f'viewBox="0 0 180 90"><rect width="180" height="90" rx="14" fill="#20242a"/>'
            f'{elos}<text x="90" y="82" font-family="monospace" font-size="13" '
            f'fill="#e8e3d5" text-anchor="middle">ARA 746</text></svg>\n')
    with open(os.path.join(RAIZ, "assets", "logo.svg"), "w", encoding="utf-8") as f:
        f.write(logo)
    print("assets gerados: logo.svg print.png demo.gif")


if __name__ == "__main__":
    main()
