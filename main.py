import sys

from PySide6.QtWidgets import QApplication

from strongfit.db import (
    conectar,
    preparar_banco,
)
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

    conexao = conectar()
    preparar_banco(conexao)
    atualizar_inadimplencia(conexao)

    login = JanelaLogin(conexao)
    janela_principal = None

    def abrir_sistema(usuario):
        nonlocal janela_principal

        janela_principal = JanelaPrincipal(
            conexao,
            usuario,
        )

        janela_principal.show()
        login.close()

    login.login_realizado.connect(
        abrir_sistema
    )

    login.show()

    codigo = app.exec()

    conexao.close()

    return codigo


if __name__ == "__main__":
    sys.exit(main())