from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from strongfit import servicos_usuarios
from strongfit.erros import RegraNegocioErro


class JanelaAlterarSenha(QDialog):
    senha_alterada = Signal()

    def __init__(
        self,
        conexao,
        usuario,
        parent=None,
    ):
        super().__init__(parent)

        self.conexao = conexao
        self.usuario = usuario

        self.setWindowTitle(
            "StrongFit | Alterar senha"
        )
        self.setModal(True)
        self.setFixedSize(
            500,
            430,
        )

        self.montar_interface()
        self.aplicar_estilo()

    def montar_interface(self):
        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(
            28,
            26,
            28,
            26,
        )
        layout_principal.setSpacing(14)

        titulo = QLabel(
            "Alterar minha senha"
        )
        titulo.setObjectName(
            "tituloDialogo"
        )

        descricao = QLabel(
            (
                f"Usuário: {self.usuario['nome']}\n"
                f"Login: {self.usuario['login']}"
            )
        )
        descricao.setObjectName(
            "descricaoDialogo"
        )
        descricao.setWordWrap(True)

        layout_principal.addWidget(titulo)
        layout_principal.addWidget(descricao)

        cartao = QFrame()
        cartao.setObjectName(
            "cartaoSenha"
        )

        layout_cartao = QVBoxLayout(cartao)
        layout_cartao.setContentsMargins(
            20,
            20,
            20,
            20,
        )
        layout_cartao.setSpacing(12)

        formulario = QFormLayout()
        formulario.setHorizontalSpacing(14)
        formulario.setVerticalSpacing(12)

        self.campo_senha_atual = QLineEdit()
        self.campo_senha_atual.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.campo_senha_atual.setPlaceholderText(
            "Digite a senha atual"
        )

        self.campo_nova_senha = QLineEdit()
        self.campo_nova_senha.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.campo_nova_senha.setPlaceholderText(
            "Mínimo de 8 caracteres"
        )

        self.campo_confirmacao = QLineEdit()
        self.campo_confirmacao.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.campo_confirmacao.setPlaceholderText(
            "Repita a nova senha"
        )

        formulario.addRow(
            "Senha atual *",
            self.campo_senha_atual,
        )
        formulario.addRow(
            "Nova senha *",
            self.campo_nova_senha,
        )
        formulario.addRow(
            "Confirmação *",
            self.campo_confirmacao,
        )

        layout_cartao.addLayout(formulario)

        self.check_mostrar = QCheckBox(
            "Mostrar senhas"
        )
        self.check_mostrar.toggled.connect(
            self.alternar_visualizacao
        )

        layout_cartao.addWidget(
            self.check_mostrar
        )

        aviso = QLabel(
            "Após alterar a senha, a sessão será "
            "encerrada e será necessário entrar novamente."
        )
        aviso.setObjectName(
            "avisoSenha"
        )
        aviso.setWordWrap(True)

        layout_cartao.addWidget(aviso)

        botoes = QHBoxLayout()
        botoes.addStretch()

        self.botao_cancelar = QPushButton(
            "Cancelar"
        )
        self.botao_cancelar.clicked.connect(
            self.reject
        )

        self.botao_alterar = QPushButton(
            "Alterar senha"
        )
        self.botao_alterar.setObjectName(
            "botaoPrimario"
        )
        self.botao_alterar.clicked.connect(
            self.alterar_senha
        )

        botoes.addWidget(
            self.botao_cancelar
        )
        botoes.addWidget(
            self.botao_alterar
        )

        layout_principal.addWidget(cartao)
        layout_principal.addLayout(botoes)

        self.campo_senha_atual.setFocus()

    def alterar_senha(self):
        self.botao_alterar.setEnabled(False)

        try:
            servicos_usuarios.alterar_propria_senha(
                self.conexao,
                self.usuario["id"],
                self.campo_senha_atual.text(),
                self.campo_nova_senha.text(),
                self.campo_confirmacao.text(),
            )

        except RegraNegocioErro as erro:
            QMessageBox.warning(
                self,
                "StrongFit Academia",
                str(erro),
            )

            self.botao_alterar.setEnabled(True)
            return

        QMessageBox.information(
            self,
            "Senha alterada",
            (
                "A senha foi alterada com sucesso.\n\n"
                "Entre novamente usando a nova senha."
            ),
        )

        self.senha_alterada.emit()
        self.accept()

    def alternar_visualizacao(
        self,
        mostrar,
    ):
        modo = (
            QLineEdit.EchoMode.Normal
            if mostrar
            else QLineEdit.EchoMode.Password
        )

        self.campo_senha_atual.setEchoMode(
            modo
        )
        self.campo_nova_senha.setEchoMode(
            modo
        )
        self.campo_confirmacao.setEchoMode(
            modo
        )

    def aplicar_estilo(self):
        self.setStyleSheet(
            """
            QDialog {
                background-color: #f4f6f8;
            }

            QWidget {
                color: #243128;
                font-family: "Segoe UI";
                font-size: 10pt;
            }

            QLabel#tituloDialogo {
                color: #1d3426;
                font-family: "Segoe UI Semibold";
                font-size: 19pt;
            }

            QLabel#descricaoDialogo {
                color: #647269;
            }

            QFrame#cartaoSenha {
                background-color: #ffffff;
                border: 1px solid #ccd6ce;
                border-radius: 10px;
            }

            QLineEdit {
                background-color: #ffffff;
                color: #243128;
                border: 1px solid #aebcb1;
                border-radius: 7px;
                padding: 8px 9px;
                min-height: 28px;
            }

            QLineEdit:focus {
                border: 2px solid #3b684a;
            }

            QLabel#avisoSenha {
                background-color: #fff3d6;
                color: #694c17;
                border: 1px solid #dcbf7b;
                border-radius: 7px;
                padding: 9px;
            }

            QPushButton {
                background-color: #e1e9e3;
                color: #294a35;
                border: 1px solid #aebcb1;
                border-radius: 7px;
                padding: 8px 15px;
                min-height: 28px;
            }

            QPushButton:hover {
                background-color: #cfddd2;
            }

            QPushButton:disabled {
                background-color: #e6ebe7;
                color: #879189;
                border-color: #ccd4ce;
            }

            QPushButton#botaoPrimario {
                background-color: #3b684a;
                color: #ffffff;
                border-color: #294a35;
                font-family: "Segoe UI Semibold";
            }

            QPushButton#botaoPrimario:hover {
                background-color: #467c58;
            }
            """
        )