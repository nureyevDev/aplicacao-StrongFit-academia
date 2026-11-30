from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from strongfit import servicos_usuarios
from strongfit.erros import RegraNegocioErro


class JanelaLogin(QWidget):
    login_realizado = Signal(dict)

    def __init__(self, conexao):
        super().__init__()

        self.conexao = conexao

        self.setWindowTitle(
            "StrongFit | Acesso"
        )
        self.setFixedSize(
            440,
            500,
        )

        self.montar_interface()
        self.aplicar_estilo()

    def montar_interface(self):
        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(
            44,
            38,
            44,
            38,
        )
        layout_principal.setSpacing(12)

        titulo = QLabel("StrongFit")
        titulo.setObjectName(
            "tituloLogin"
        )
        titulo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        subtitulo = QLabel(
            "Sistema de gestão da academia"
        )
        subtitulo.setObjectName(
            "subtituloLogin"
        )
        subtitulo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        formulario = QFrame()
        formulario.setObjectName(
            "cartaoLogin"
        )

        layout_formulario = QVBoxLayout(
            formulario
        )
        layout_formulario.setContentsMargins(
            24,
            24,
            24,
            24,
        )
        layout_formulario.setSpacing(10)

        layout_formulario.addWidget(
            QLabel("Login")
        )

        self.campo_login = QLineEdit()
        self.campo_login.setPlaceholderText(
            "Digite seu login"
        )

        layout_formulario.addWidget(
            self.campo_login
        )

        layout_formulario.addWidget(
            QLabel("Senha")
        )

        self.campo_senha = QLineEdit()
        self.campo_senha.setPlaceholderText(
            "Digite sua senha"
        )
        self.campo_senha.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        layout_formulario.addWidget(
            self.campo_senha
        )

        self.check_mostrar_senha = QCheckBox(
            "Mostrar senha"
        )

        self.check_mostrar_senha.toggled.connect(
            self.alternar_senha
        )

        layout_formulario.addWidget(
            self.check_mostrar_senha
        )

        self.botao_entrar = QPushButton(
            "Entrar"
        )
        self.botao_entrar.setObjectName(
            "botaoEntrar"
        )
        self.botao_entrar.setMinimumHeight(
            42
        )

        self.botao_entrar.clicked.connect(
            self.entrar
        )

        self.campo_senha.returnPressed.connect(
            self.entrar
        )
        self.campo_login.returnPressed.connect(
            self.campo_senha.setFocus
        )

        layout_formulario.addWidget(
            self.botao_entrar
        )

        self.mensagem = QLabel(
            "Informe seu login e senha."
        )
        self.mensagem.setObjectName(
            "mensagemLogin"
        )
        self.mensagem.setWordWrap(True)
        self.mensagem.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout_principal.addWidget(titulo)
        layout_principal.addWidget(subtitulo)
        layout_principal.addSpacing(15)
        layout_principal.addWidget(formulario)
        layout_principal.addWidget(
            self.mensagem
        )
        layout_principal.addStretch()

        self.campo_login.setFocus()

    def entrar(self):
        self.botao_entrar.setEnabled(False)

        try:
            usuario = servicos_usuarios.autenticar(
                self.conexao,
                self.campo_login.text(),
                self.campo_senha.text(),
            )

        except RegraNegocioErro as erro:
            self.mensagem.setText(
                str(erro)
            )

            QMessageBox.warning(
                self,
                "StrongFit Academia",
                str(erro),
            )

            self.campo_senha.clear()
            self.campo_senha.setFocus()
            self.botao_entrar.setEnabled(
                True
            )
            return

        self.login_realizado.emit(
            usuario
        )

    def alternar_senha(self, mostrar):
        self.campo_senha.setEchoMode(
            QLineEdit.EchoMode.Normal
            if mostrar
            else QLineEdit.EchoMode.Password
        )

    def aplicar_estilo(self):
        self.setStyleSheet(
            """
            QWidget {
                background-color: #f4f6f8;
                color: #243128;
                font-family: "Segoe UI";
                font-size: 10pt;
            }

            QLabel#tituloLogin {
                color: #1d3426;
                font-family: "Segoe UI Semibold";
                font-size: 28pt;
            }

            QLabel#subtituloLogin {
                color: #647269;
            }

            QFrame#cartaoLogin {
                background-color: #ffffff;
                border: 1px solid #ccd6ce;
                border-radius: 12px;
            }

            QLineEdit {
                background-color: #ffffff;
                color: #243128;
                border: 1px solid #aebcb1;
                border-radius: 7px;
                padding: 9px;
                min-height: 28px;
            }

            QLineEdit:focus {
                border: 2px solid #3b684a;
            }

            QPushButton#botaoEntrar {
                background-color: #3b684a;
                color: #ffffff;
                border: 1px solid #294a35;
                border-radius: 7px;
                font-family: "Segoe UI Semibold";
            }

            QPushButton#botaoEntrar:hover {
                background-color: #467c58;
            }

            QLabel#mensagemLogin {
                background-color: #e4eee6;
                color: #294a35;
                border: 1px solid #b7cbbb;
                border-radius: 7px;
                padding: 9px;
            }
            """
        )