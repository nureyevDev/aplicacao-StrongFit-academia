from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from strongfit import (
    repositorio_usuarios as repo,
)
from strongfit import servicos_usuarios
from strongfit.erros import RegraNegocioErro


class PaginaUsuarios(QWidget):
    def __init__(
        self,
        conexao,
        usuario_logado,
    ):
        super().__init__()

        self.conexao = conexao
        self.usuario_logado = usuario_logado
        self.usuario_selecionado_id = None

        self.montar_interface()
        self.atualizar_tabela()

    def montar_interface(self):
        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(
            22,
            22,
            22,
            22,
        )
        layout_principal.setSpacing(14)

        titulo = QLabel(
            "Administração de usuários"
        )
        titulo.setObjectName(
            "tituloPagina"
        )

        subtitulo = QLabel(
            "Cadastre contas, altere permissões "
            "e redefina senhas de acesso."
        )
        subtitulo.setObjectName(
            "subtituloPagina"
        )

        layout_principal.addWidget(titulo)
        layout_principal.addWidget(subtitulo)

        self.abas = QTabWidget()
        self.abas.setDocumentMode(True)

        self.abas.addTab(
            self.criar_aba_usuarios(),
            "Usuários",
        )

        self.abas.addTab(
            self.criar_aba_redefinir_senha(),
            "Redefinir senha",
        )

        layout_principal.addWidget(
            self.abas,
            1,
        )

        self.mensagem = QLabel(
            "Cadastre ou selecione um usuário."
        )
        self.mensagem.setObjectName(
            "mensagem"
        )
        self.mensagem.setWordWrap(True)

        layout_principal.addWidget(
            self.mensagem
        )

    def criar_aba_usuarios(self):
        aba = QWidget()

        layout = QHBoxLayout(aba)
        layout.setContentsMargins(
            10,
            10,
            10,
            10,
        )
        layout.setSpacing(16)

        layout.addWidget(
            self.criar_formulario_usuario(),
            2,
        )

        layout.addWidget(
            self.criar_lista_usuarios(),
            4,
        )

        return aba

    def criar_formulario_usuario(self):
        frame = QFrame()
        frame.setObjectName("cartao")
        frame.setMinimumWidth(330)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(
            18,
            18,
            18,
            18,
        )
        layout.setSpacing(12)

        titulo = QLabel(
            "Dados do usuário"
        )
        titulo.setObjectName(
            "tituloSecao"
        )

        layout.addWidget(titulo)

        formulario = QFormLayout()
        formulario.setSpacing(11)

        self.campo_nome = QLineEdit()
        self.campo_nome.setPlaceholderText(
            "Nome completo"
        )

        self.campo_login = QLineEdit()
        self.campo_login.setPlaceholderText(
            "Login de acesso"
        )

        self.campo_senha = QLineEdit()
        self.campo_senha.setPlaceholderText(
            "Mínimo de 8 caracteres"
        )
        self.campo_senha.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.campo_confirmacao = QLineEdit()
        self.campo_confirmacao.setPlaceholderText(
            "Repita a senha"
        )
        self.campo_confirmacao.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.combo_perfil = QComboBox()
        self.combo_perfil.addItem(
            "Recepção",
            "recepcao",
        )
        self.combo_perfil.addItem(
            "Gerente",
            "gerente",
        )
        self.combo_perfil.addItem(
            "Proprietário",
            "proprietario",
        )

        self.check_ativo = QCheckBox(
            "Usuário ativo"
        )
        self.check_ativo.setChecked(True)

        self.check_mostrar_senha = QCheckBox(
            "Mostrar senha"
        )
        self.check_mostrar_senha.toggled.connect(
            self.alternar_visualizacao_senha
        )

        formulario.addRow(
            "Nome *",
            self.campo_nome,
        )
        formulario.addRow(
            "Login *",
            self.campo_login,
        )
        formulario.addRow(
            "Senha *",
            self.campo_senha,
        )
        formulario.addRow(
            "Confirmação *",
            self.campo_confirmacao,
        )
        formulario.addRow(
            "Perfil *",
            self.combo_perfil,
        )

        layout.addLayout(formulario)
        layout.addWidget(self.check_ativo)
        layout.addWidget(
            self.check_mostrar_senha
        )

        botoes = QHBoxLayout()

        self.botao_salvar = QPushButton(
            "Cadastrar"
        )
        self.botao_salvar.setObjectName(
            "botaoPrimario"
        )
        self.botao_salvar.clicked.connect(
            self.salvar_usuario
        )

        self.botao_limpar = QPushButton(
            "Limpar"
        )
        self.botao_limpar.clicked.connect(
            self.limpar_formulario
        )

        botoes.addWidget(
            self.botao_salvar
        )
        botoes.addWidget(
            self.botao_limpar
        )

        layout.addLayout(botoes)

        aviso = QLabel(
            "Ao editar um usuário, o login e a "
            "senha são alterados separadamente."
        )
        aviso.setObjectName(
            "textoAuxiliar"
        )
        aviso.setWordWrap(True)

        layout.addWidget(aviso)
        layout.addStretch()

        return frame

    def criar_lista_usuarios(self):
        frame = QFrame()
        frame.setObjectName("cartao")

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(
            18,
            18,
            18,
            18,
        )
        layout.setSpacing(12)

        topo = QHBoxLayout()

        titulo = QLabel(
            "Usuários cadastrados"
        )
        titulo.setObjectName(
            "tituloSecao"
        )

        self.campo_pesquisa = QLineEdit()
        self.campo_pesquisa.setPlaceholderText(
            "Pesquisar nome ou login"
        )
        self.campo_pesquisa.textChanged.connect(
            self.atualizar_tabela
        )

        topo.addWidget(titulo)
        topo.addStretch()
        topo.addWidget(
            self.campo_pesquisa
        )

        self.tabela = QTableWidget(
            0,
            6,
        )

        self.tabela.setHorizontalHeaderLabels(
            [
                "ID",
                "Nome",
                "Login",
                "Perfil",
                "Situação",
                "Criado em",
            ]
        )

        self.tabela.setSelectionBehavior(
            QAbstractItemView
            .SelectionBehavior
            .SelectRows
        )
        self.tabela.setSelectionMode(
            QAbstractItemView
            .SelectionMode
            .SingleSelection
        )
        self.tabela.setEditTriggers(
            QAbstractItemView
            .EditTrigger
            .NoEditTriggers
        )
        self.tabela.setAlternatingRowColors(
            True
        )
        self.tabela.verticalHeader().setVisible(
            False
        )

        cabecalho = (
            self.tabela.horizontalHeader()
        )

        cabecalho.setSectionResizeMode(
            0,
            QHeaderView
            .ResizeMode
            .ResizeToContents,
        )
        cabecalho.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch,
        )

        for coluna in range(2, 6):
            cabecalho.setSectionResizeMode(
                coluna,
                QHeaderView
                .ResizeMode
                .ResizeToContents,
            )

        self.tabela.itemSelectionChanged.connect(
            self.carregar_usuario_selecionado
        )

        layout.addLayout(topo)
        layout.addWidget(self.tabela)

        return frame

    def criar_aba_redefinir_senha(self):
        aba = QWidget()

        layout_principal = QVBoxLayout(aba)
        layout_principal.setContentsMargins(
            10,
            10,
            10,
            10,
        )
        layout_principal.setSpacing(12)

        frame = QFrame()
        frame.setObjectName("cartao")
        frame.setMaximumWidth(620)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(
            22,
            22,
            22,
            22,
        )
        layout.setSpacing(12)

        titulo = QLabel(
            "Redefinir senha de usuário"
        )
        titulo.setObjectName(
            "tituloSecao"
        )

        self.rotulo_usuario_senha = QLabel(
            "Selecione um usuário na aba Usuários."
        )
        self.rotulo_usuario_senha.setObjectName(
            "destaque"
        )
        self.rotulo_usuario_senha.setWordWrap(True)

        formulario = QFormLayout()

        self.campo_nova_senha = QLineEdit()
        self.campo_nova_senha.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.campo_nova_senha.setPlaceholderText(
            "Nova senha"
        )

        self.campo_confirmar_nova_senha = (
            QLineEdit()
        )
        self.campo_confirmar_nova_senha.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.campo_confirmar_nova_senha.setPlaceholderText(
            "Repita a nova senha"
        )

        self.check_mostrar_nova_senha = (
            QCheckBox(
                "Mostrar nova senha"
            )
        )
        self.check_mostrar_nova_senha.toggled.connect(
            self.alternar_nova_senha
        )

        formulario.addRow(
            "Nova senha *",
            self.campo_nova_senha,
        )
        formulario.addRow(
            "Confirmação *",
            self.campo_confirmar_nova_senha,
        )

        self.botao_redefinir = QPushButton(
            "Redefinir senha"
        )
        self.botao_redefinir.setObjectName(
            "botaoPrimario"
        )
        self.botao_redefinir.setEnabled(False)
        self.botao_redefinir.clicked.connect(
            self.redefinir_senha
        )

        layout.addWidget(titulo)
        layout.addWidget(
            self.rotulo_usuario_senha
        )
        layout.addLayout(formulario)
        layout.addWidget(
            self.check_mostrar_nova_senha
        )
        layout.addWidget(
            self.botao_redefinir
        )

        layout_principal.addWidget(
            frame,
            0,
            Qt.AlignmentFlag.AlignHCenter,
        )
        layout_principal.addStretch()

        return aba

    def salvar_usuario(self):
        try:
            if self.usuario_selecionado_id is None:
                if (
                    self.campo_senha.text()
                    != self.campo_confirmacao.text()
                ):
                    raise RegraNegocioErro(
                        "A confirmação da senha não confere."
                    )

                servicos_usuarios.cadastrar_usuario(
                    self.conexao,
                    self.campo_nome.text(),
                    self.campo_login.text(),
                    self.campo_senha.text(),
                    self.combo_perfil.currentData(),
                    self.check_ativo.isChecked(),
                )

                mensagem = (
                    "Usuário cadastrado com sucesso."
                )

            else:
                servicos_usuarios.editar_usuario(
                    self.conexao,
                    self.usuario_selecionado_id,
                    self.campo_nome.text(),
                    self.combo_perfil.currentData(),
                    self.check_ativo.isChecked(),
                    self.usuario_logado,
                )

                mensagem = (
                    "Usuário atualizado com sucesso."
                )

        except RegraNegocioErro as erro:
            QMessageBox.warning(
                self,
                "StrongFit Academia",
                str(erro),
            )
            return

        self.limpar_formulario()
        self.atualizar_tabela()
        self.mensagem.setText(mensagem)

    def atualizar_tabela(self):
        usuarios = repo.listar_usuarios(
            self.conexao,
            self.campo_pesquisa.text(),
        )

        self.tabela.setRowCount(
            len(usuarios)
        )

        nomes_perfis = {
            "recepcao": "Recepção",
            "gerente": "Gerente",
            "proprietario": "Proprietário",
        }

        for linha, usuario in enumerate(
            usuarios
        ):
            valores = [
                usuario["id"],
                usuario["nome"],
                usuario["login"],
                nomes_perfis.get(
                    usuario["perfil"],
                    usuario["perfil"],
                ),
                (
                    "Ativo"
                    if usuario["ativo"]
                    else "Inativo"
                ),
                self.formatar_data_hora(
                    usuario["criado_em"]
                ),
            ]

            for coluna, valor in enumerate(
                valores
            ):
                item = QTableWidgetItem(
                    str(valor)
                )

                if coluna in (
                    0,
                    3,
                    4,
                    5,
                ):
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self.tabela.setItem(
                    linha,
                    coluna,
                    item,
                )

        self.tabela.clearSelection()

    def carregar_usuario_selecionado(self):
        linha = self.tabela.currentRow()

        if linha < 0:
            return

        usuario_id = int(
            self.tabela.item(
                linha,
                0,
            ).text()
        )

        usuario = repo.obter_usuario(
            self.conexao,
            usuario_id,
        )

        if usuario is None:
            return

        self.usuario_selecionado_id = (
            usuario_id
        )

        self.campo_nome.setText(
            usuario["nome"]
        )
        self.campo_login.setText(
            usuario["login"]
        )
        self.campo_login.setEnabled(False)

        self.campo_senha.clear()
        self.campo_senha.setEnabled(False)

        self.campo_confirmacao.clear()
        self.campo_confirmacao.setEnabled(False)

        indice_perfil = (
            self.combo_perfil.findData(
                usuario["perfil"]
            )
        )
        self.combo_perfil.setCurrentIndex(
            max(indice_perfil, 0)
        )

        self.check_ativo.setChecked(
            bool(usuario["ativo"])
        )

        self.botao_salvar.setText(
            "Atualizar"
        )

        self.rotulo_usuario_senha.setText(
            (
                f"Usuário: {usuario['nome']}\n"
                f"Login: {usuario['login']}"
            )
        )

        self.botao_redefinir.setEnabled(
            True
        )

        self.mensagem.setText(
            "Usuário selecionado para edição."
        )

    def redefinir_senha(self):
        if self.usuario_selecionado_id is None:
            QMessageBox.warning(
                self,
                "StrongFit Academia",
                "Selecione um usuário.",
            )
            return

        resposta = QMessageBox.question(
            self,
            "Confirmar redefinição",
            (
                "Deseja redefinir a senha do "
                "usuário selecionado?"
            ),
            (
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
            ),
            QMessageBox.StandardButton.No,
        )

        if (
            resposta
            != QMessageBox.StandardButton.Yes
        ):
            return

        try:
            servicos_usuarios.redefinir_senha(
                self.conexao,
                self.usuario_selecionado_id,
                self.campo_nova_senha.text(),
                self.campo_confirmar_nova_senha
                .text(),
            )

        except RegraNegocioErro as erro:
            QMessageBox.warning(
                self,
                "StrongFit Academia",
                str(erro),
            )
            return

        self.campo_nova_senha.clear()
        self.campo_confirmar_nova_senha.clear()

        self.mensagem.setText(
            "Senha redefinida com sucesso."
        )

        QMessageBox.information(
            self,
            "StrongFit Academia",
            "A senha foi redefinida.",
        )

    def limpar_formulario(self):
        self.usuario_selecionado_id = None

        self.campo_nome.clear()

        self.campo_login.clear()
        self.campo_login.setEnabled(True)

        self.campo_senha.clear()
        self.campo_senha.setEnabled(True)

        self.campo_confirmacao.clear()
        self.campo_confirmacao.setEnabled(
            True
        )

        self.combo_perfil.setCurrentIndex(0)
        self.check_ativo.setChecked(True)
        self.check_mostrar_senha.setChecked(
            False
        )

        self.tabela.clearSelection()
        self.botao_salvar.setText(
            "Cadastrar"
        )

        self.rotulo_usuario_senha.setText(
            "Selecione um usuário na aba Usuários."
        )

        self.campo_nova_senha.clear()
        self.campo_confirmar_nova_senha.clear()
        self.botao_redefinir.setEnabled(False)

        self.campo_nome.setFocus()

    def alternar_visualizacao_senha(
        self,
        mostrar,
    ):
        modo = (
            QLineEdit.EchoMode.Normal
            if mostrar
            else QLineEdit.EchoMode.Password
        )

        self.campo_senha.setEchoMode(modo)
        self.campo_confirmacao.setEchoMode(
            modo
        )

    def alternar_nova_senha(
        self,
        mostrar,
    ):
        modo = (
            QLineEdit.EchoMode.Normal
            if mostrar
            else QLineEdit.EchoMode.Password
        )

        self.campo_nova_senha.setEchoMode(
            modo
        )
        self.campo_confirmar_nova_senha.setEchoMode(
            modo
        )

    @staticmethod
    def formatar_data_hora(valor):
        if not valor:
            return ""

        texto = str(valor)
        data, _, hora = texto.partition(
            " "
        )

        partes = data.split("-")

        if len(partes) == 3:
            data = "/".join(
                reversed(partes)
            )

        return (
            f"{data} {hora[:5]}"
            .strip()
        )