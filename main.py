import sys
from pathlib import Path

from PySide6.QtGui import QFont, QFontDatabase, QIcon
from PySide6.QtWidgets import QApplication
from strongfit.tema import ESTILO_GLOBAL

from strongfit.backup import fazer_backup
from strongfit.db import (
    CAMINHO_BANCO,
    conectar,
    preparar_banco,
)
from strongfit.recursos import caminho_logo
from strongfit.servicos_inadimplencia import (
    atualizar_inadimplencia,
)
from strongfit.ui.janela_login import (
    JanelaLogin,
)
from strongfit.ui.janela_principal import (
    JanelaPrincipal,
)


_ARQUIVOS_FONTE = (
    "GoogleSans-Variable.ttf",
    "GoogleSans-Italic-Variable.ttf",
)


def _pasta_base():
    # No executável PyInstaller (one-dir), os arquivos ficam
    # ao lado do .exe; em desenvolvimento, ficam na pasta
    # do main.py.
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def carregar_fontes():
    """Registra a Google Sans se os arquivos existirem.

    Falha silenciosa: sem os arquivos em assets/fonts/, o
    app continua abrindo normalmente com a fonte de
    fallback do tema (Segoe UI). Não quebra sem a fonte.
    """
    pasta_fonts = _pasta_base() / "assets" / "fonts"
    for nome in _ARQUIVOS_FONTE:
        caminho = pasta_fonts / nome
        if caminho.is_file():
            QFontDatabase.addApplicationFont(str(caminho))


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # A fonte precisa ser registrada ANTES de aplicar o
    # tema, para o QSS já resolver "Google Sans".
    carregar_fontes()
    if "Google Sans" in QFontDatabase.families():
        app.setFont(QFont("Google Sans"))

    app.setStyleSheet(
        ESTILO_GLOBAL
    )

    app.setApplicationName(
        "StrongFit Academia"
    )
    app.setOrganizationName(
        "StrongFit"
    )
    app.setWindowIcon(
        QIcon(caminho_logo())
    )

    conexao = conectar()
    preparar_banco(conexao)
    atualizar_inadimplencia(conexao)

    try:
        _caminho_backup, mensagem_backup = fazer_backup(
            CAMINHO_BANCO,
            conexao=conexao,
        )
        print("Backup automático:", mensagem_backup)
    except Exception as erro:  # noqa: BLE001 - backup não pode travar o app
        print(
            "Backup automático falhou "
            "(o app continua normalmente):",
            erro,
        )

    estado = {
        "login": None,
        "principal": None,
    }

    def abrir_login():
        if estado["principal"] is not None:
            estado["principal"].deleteLater()
            estado["principal"] = None

        login = JanelaLogin(conexao)
        estado["login"] = login

        login.login_realizado.connect(
            abrir_sistema
        )

        login.show()
        login.raise_()
        login.activateWindow()

    def abrir_sistema(usuario):
        if estado["login"] is not None:
            estado["login"].close()
            estado["login"].deleteLater()
            estado["login"] = None

        principal = JanelaPrincipal(
            conexao,
            usuario,
        )
        estado["principal"] = principal

        principal.logout_solicitado.connect(
            abrir_login
        )

        principal.show()
        principal.raise_()
        principal.activateWindow()

    abrir_login()

    codigo = app.exec()

    conexao.close()

    return codigo


if __name__ == "__main__":
    sys.exit(main())
