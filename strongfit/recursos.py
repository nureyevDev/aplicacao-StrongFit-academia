from pathlib import Path


PASTA_PROJETO = Path(__file__).resolve().parent.parent
PASTA_ASSETS = PASTA_PROJETO / "assets"

CAMINHO_LOGO = PASTA_ASSETS / "logo_strongfit.png"


def caminho_logo():
    return str(CAMINHO_LOGO)