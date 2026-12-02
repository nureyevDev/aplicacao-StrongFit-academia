import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from strongfit.tema import ESTILO_GLOBAL

from strongfit.db import (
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


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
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