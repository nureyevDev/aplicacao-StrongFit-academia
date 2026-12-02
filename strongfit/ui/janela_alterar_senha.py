from PySide6.QtCore import Signal
from PySide6.QtGui import QIcon, QPixmap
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

from strongfit.recursos import caminho_logo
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
        
        self.setWindowIcon(
            QIcon(caminho_logo())
        )
        self.setModal(True)
        self.setFixedSize(
            500,
            600,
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
        
        logo = QLabel()
        logo.setObjectName("logoDialogo")
        logo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        pixmap_logo = QPixmap(
            caminho_logo()
        )

        if not pixmap_logo.isNull():
            logo.setPixmap(
                pixmap_logo.scaled(
                    210,
                    75,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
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

        layout_principal.addWidget(logo)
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
        self.botao_cancelar.setObjectName(
            "botaoCancelar"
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
                background-color: #f5f6f8;
            }

            QWidget {
                color: #18181b;
                font-family: "Segoe UI";
                font-size: 10pt;
            }

            QLabel {
                background-color: transparent;
                color: #18181b;
            }

            QLabel#tituloDialogo {
                color: #111111;
                font-family: "Segoe UI Semibold";
                font-size: 20pt;
            }

            QLabel#descricaoDialogo {
                color: #52525b;
                font-size: 10pt;
            }

            QFrame#cartaoSenha {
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

            QLabel#avisoSenha {
                background-color: #fffbeb;
                color: #713f12;
                border: 1px solid #f3d049;
                border-radius: 8px;
                padding: 10px;
            }

            QPushButton {
                background-color: #f4f4f5;
                color: #18181b;
                border: 1px solid #d4d4d8;
                border-radius: 8px;
                padding: 8px 15px;
                min-height: 30px;
                font-family: "Segoe UI Medium";
            }

            QPushButton:hover {
                background-color: #e4e4e7;
                border-color: #a1a1aa;
            }

            QPushButton:pressed {
                background-color: #d4d4d8;
            }

            QPushButton:disabled {
                background-color: #e4e4e7;
                color: #a1a1aa;
                border-color: #d4d4d8;
            }

            QPushButton#botaoPrimario {
                background-color: #18181b;
                color: #f5c418;
                border: 1px solid #18181b;
                font-family: "Segoe UI Semibold";
            }

            QPushButton#botaoPrimario:hover {
                background-color: #27272a;
                border-color: #27272a;
            }

            QPushButton#botaoPrimario:pressed {
                background-color: #09090b;
            }
            
            QPushButton#botaoCancelar {
                background-color: #ffffff;
                color: #c62828;
                border: 1px solid #c62828;
            }

            QPushButton#botaoCancelar:hover {
                background-color: #fff1f1;
                color: #a31d1d;
                border-color: #a31d1d;
            }

            QPushButton#botaoCancelar:pressed {
                background-color: #fee2e2;
            }

            QToolTip {
                background-color: #18181b;
                color: #ffffff;
                border: 1px solid #f5c418;
                padding: 6px;
            }
            """
        )