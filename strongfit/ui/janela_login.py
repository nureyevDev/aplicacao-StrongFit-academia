from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon, QPixmap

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

from strongfit.recursos import caminho_logo
from strongfit import servicos_usuarios
from strongfit.erros import RegraNegocioErro


class JanelaLogin(QWidget):
    login_realizado = Signal(dict)

    def __init__(self, conexao):
        super().__init__()
        
        self.setObjectName("janelaLogin")

        self.conexao = conexao

        self.setWindowTitle(
            "StrongFit | Acesso"
        )
        
        self.setWindowIcon(
            QIcon(caminho_logo())
        )
        
        self.setFixedSize(
            560,
            670,
        )

        self.montar_interface()

    def montar_interface(self):
        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(
            55,
            42,
            55,
            42,
        )
        layout_principal.setSpacing(14)

        titulo = QLabel()
        titulo.setObjectName("logoLogin")
        titulo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        pixmap_logo = QPixmap(
            caminho_logo()
        )

        if not pixmap_logo.isNull():
            titulo.setPixmap(
                pixmap_logo.scaled(
                    300,
                    100,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        else:
            titulo.setText("StrongFit")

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
            "cartao"
        )

        layout_formulario = QVBoxLayout(
            formulario
        )
        layout_formulario.setContentsMargins(
            30,
            26,
            30,
            26,
        )
        layout_formulario.setSpacing(8)

        rotulo_login = QLabel("Login")
        rotulo_login.setObjectName(
            "rotuloCampo"
        )

        self.campo_login = QLineEdit()
        self.campo_login.setPlaceholderText(
            "Digite seu login"
        )
        self.campo_login.setMinimumHeight(48)

        rotulo_senha = QLabel("Senha")
        rotulo_senha.setObjectName(
            "rotuloCampo"
        )

        self.campo_senha = QLineEdit()
        self.campo_senha.setPlaceholderText(
            "Digite sua senha"
        )
        self.campo_senha.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.campo_senha.setMinimumHeight(48)

        self.check_mostrar_senha = QCheckBox(
            "Mostrar senha"
        )

        self.check_mostrar_senha.toggled.connect(
            self.alternar_senha
        )

        self.botao_entrar = QPushButton(
            "Entrar"
        )
        self.botao_entrar.setObjectName(
            "botaoEntrar"
        )
        self.botao_entrar.setMinimumHeight(
            50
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
            rotulo_login
        )
        layout_formulario.addWidget(
            self.campo_login
        )

        layout_formulario.addSpacing(8)

        layout_formulario.addWidget(
            rotulo_senha
        )
        layout_formulario.addWidget(
            self.campo_senha
        )

        layout_formulario.addSpacing(6)

        layout_formulario.addWidget(
            self.check_mostrar_senha
        )

        layout_formulario.addSpacing(8)

        layout_formulario.addWidget(
            self.botao_entrar
        )

        self.mensagem = QLabel(
            "Informe seu login e senha."
        )
        self.mensagem.setObjectName(
            "mensagem"
        )
        self.mensagem.setWordWrap(True)
        self.mensagem.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.mensagem.setMinimumHeight(46)

        layout_principal.addWidget(titulo)
        layout_principal.addWidget(subtitulo)
        layout_principal.addSpacing(20)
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
                background-color: #f5f6f8;
                color: #18181b;
                font-family: "Google Sans", "Segoe UI", sans-serif;
                font-size: 10pt;
            }

            QLabel {
                background-color: transparent;
                color: #18181b;
            }

            QLabel#logoLogin {
                background-color: transparent;
                border: none;
                padding: 4px;
            }

            QLabel#subtituloLogin {
                color: #52525b;
                font-size: 10pt;
            }
            
            QLabel#rotuloCampo {
                background-color: transparent;
                color: #18181b;
                border: none;
                padding: 0 0 3px 0;
                font-family: "Google Sans", "Segoe UI", sans-serif;
                font-weight: 700;
                font-size: 10pt;
            }

            QFrame#cartaoLogin {
                background-color: #ffffff;
                border: 1px solid #e4e4e7;
                border-radius: 12px;
            }

            QLineEdit {
                background-color: #ffffff;
                color: #18181b;
                border: 1px solid #d4d4d8;
                border-radius: 8px;
                padding: 9px 11px;
                min-height: 34px;
                selection-background-color: #f5c418;
                selection-color: #111111;
            }

            QLineEdit:hover {
                border-color: #a1a1aa;
            }

            QLineEdit:focus {
                border: 2px solid #18181b;
            }

            QLineEdit::placeholder {
                color: #a1a1aa;
            }

            QCheckBox {
                background-color: transparent;
                color: #18181b;
                spacing: 8px;
            }

            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                background-color: #ffffff;
                border: 1px solid #a1a1aa;
                border-radius: 4px;
            }

            QCheckBox::indicator:hover {
                border-color: #18181b;
            }

            QCheckBox::indicator:checked {
                background-color: #18181b;
                border-color: #18181b;
            }

            QPushButton#botaoEntrar {
                background-color: #c62828;
                color: #ffffff;
                border: 1px solid #a31d1d;
                border-radius: 8px;
                padding: 9px 16px;
                min-height: 34px;
                font-family: "Google Sans", "Segoe UI", sans-serif;
                font-weight: 700;
                font-size: 10pt;
            }

            QPushButton#botaoEntrar:hover {
                background-color: #d32f2f;
                border-color: #b71c1c;
                color: #ffffff;
            }

            QPushButton#botaoEntrar:pressed {
                background-color: #8e1818;
                border-color: #7f1515;
                color: #ffffff;
}

            QPushButton#botaoEntrar:disabled {
                background-color: #e4e4e7;
                color: #a1a1aa;
                border-color: #d4d4d8;
            }

            QLabel#mensagemLogin {
                background-color: #fffbeb;
                color: #18181b;
                border: 1px solid #f3d049;
                border-radius: 8px;
                padding: 10px;
                font-family: "Google Sans", "Segoe UI", sans-serif;
                font-weight: 500;
            }

            QToolTip {
                background-color: #18181b;
                color: #ffffff;
                border: 1px solid #f5c418;
                padding: 6px;
            }
            """
        )