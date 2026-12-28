from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

LADO_MAXIMO = 800


def reduzir(arquivo):
    with Image.open(arquivo) as original:
        imagem = ImageOps.exif_transpose(original).convert('RGBA')
        imagem.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
        conteudo = BytesIO()
        imagem.save(conteudo, 'WEBP', quality=85)
    return ContentFile(conteudo.getvalue(), name=f'{Path(arquivo.name).stem}.webp')
