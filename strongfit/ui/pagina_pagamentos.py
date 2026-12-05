from PySide6.QtCore import QDateTime, Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDateTimeEdit,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from strongfit import repositorio_financeiro as repo
from strongfit import servicos_financeiro
from strongfit.recibo import (
    gerar_recibo_pdf,
    nome_arquivo_recibo,
    pasta_padrao_recibos,
)
from strongfit.erros import RegraNegocioErro
from strongfit.servicos_inadimplencia import atualizar_inadimplencia


class PaginaPagamentos(QWidget):
    def __init__(self, conexao):
        super().__init__()

        self.conexao = conexao
        self.mensalidade_selecionada_id = None

        self.montar_interface()
        self.atualizar_tudo()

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
            "Gestão financeira"
        )
        titulo.setObjectName(
            "tituloPagina"
        )

        subtitulo = QLabel(
            "Consulte mensalidades e registre "
            "pagamentos dos alunos."
        )
        subtitulo.setObjectName(
            "subtituloPagina"
        )

        layout_principal.addWidget(titulo)
        layout_principal.addWidget(subtitulo)

        self.abas = QTabWidget()

        self.abas.addTab(
            self.criar_aba_mensalidades(),
            "Mensalidades",
        )

        self.abas.addTab(
            self.criar_aba_historico(),
            "Histórico de pagamentos",
        )
        
        self.abas.addTab(
            self.criar_aba_inadimplentes(),
            "Inadimplentes",
        )

        self.abas.currentChanged.connect(
            lambda _indice: self.atualizar_tudo()
        )

        layout_principal.addWidget(
            self.abas,
            1,
        )

        self.mensagem = QLabel(
            "Selecione uma mensalidade para registrar o pagamento."
        )
        self.mensagem.setObjectName(
            "mensagem"
        )
        self.mensagem.setWordWrap(True)

        layout_principal.addWidget(
            self.mensagem
        )
        
    def criar_aba_inadimplentes(self):
        aba = QWidget()

        layout = QVBoxLayout(aba)
        layout.setContentsMargins(
            10,
            10,
            10,
            10,
        )
        layout.setSpacing(12)

        topo = QHBoxLayout()

        titulo = QLabel(
            "Alunos inadimplentes"
        )
        titulo.setObjectName(
            "tituloSecao"
        )

        self.campo_pesquisa_inadimplentes = (
            QLineEdit()
        )
        self.campo_pesquisa_inadimplentes.setPlaceholderText(
            "Pesquisar por nome ou CPF"
        )

        topo.addWidget(titulo)
        topo.addStretch()
        topo.addWidget(
            self.campo_pesquisa_inadimplentes
        )

        self.tabela_inadimplentes = QTableWidget(
            0,
            7,
        )

        self.tabela_inadimplentes.setHorizontalHeaderLabels(
            [
                "ID",
                "Aluno",
                "CPF",
                "Telefone",
                "Plano",
                "Vencimento mais antigo",
                "Total pendente",
            ]
        )

        self.configurar_tabela(
            self.tabela_inadimplentes
        )

        cabecalho = (
            self.tabela_inadimplentes
            .horizontalHeader()
        )

       
        cabecalho.setSectionResizeMode(
            0,
            QHeaderView
            .ResizeMode
            .Interactive,
        )

        cabecalho.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch,
        )

        for coluna in range(2, 7):
            cabecalho.setSectionResizeMode(
                coluna,
                QHeaderView
                .ResizeMode
                .Interactive,
            )

        self.tabela_inadimplentes.setColumnWidth(0, 60)
        self.tabela_inadimplentes.setColumnWidth(2, 130)
        self.tabela_inadimplentes.setColumnWidth(3, 150)
        self.tabela_inadimplentes.setColumnWidth(4, 110)
        self.tabela_inadimplentes.setColumnWidth(5, 150)
        self.tabela_inadimplentes.setColumnWidth(6, 120)

        self.campo_pesquisa_inadimplentes.textChanged.connect(
            self.atualizar_inadimplentes
        )

        layout.addLayout(topo)
        layout.addWidget(
            self.tabela_inadimplentes
        )

        return aba

    def atualizar_inadimplentes(self):
        linhas = repo.listar_inadimplentes(
            self.conexao,
            self.campo_pesquisa_inadimplentes.text(),
        )


        self.tabela_inadimplentes.setUpdatesEnabled(False)

        try:
            self.tabela_inadimplentes.setRowCount(
                len(linhas)
            )

            for linha, aluno in enumerate(
                linhas
            ):
                valores = [
                    aluno["aluno_id"],
                    aluno["aluno"],
                    aluno["cpf"] or "",
                    aluno["telefone"] or "",
                    aluno["plano"],
                    self.formatar_data(
                        aluno["vencimento_mais_antigo"]
                    ),
                    self.formatar_moeda(
                        aluno["total_pendente"]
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
                        5,
                        6,
                    ):
                        item.setTextAlignment(
                            Qt.AlignmentFlag.AlignCenter
                        )

                    self.tabela_inadimplentes.setItem(
                        linha,
                        coluna,
                        item,
                    )
        finally:
            self.tabela_inadimplentes.setUpdatesEnabled(True)

    def criar_aba_mensalidades(self):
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
            self.criar_formulario_pagamento(),
            2,
        )

        layout.addWidget(
            self.criar_lista_mensalidades(),
            4,
        )

        return aba

    def criar_formulario_pagamento(self):
        frame = QFrame()
        frame.setObjectName("cartao")

        layout = QVBoxLayout(frame)
        layout.setSpacing(12)

        titulo = QLabel(
            "Registrar pagamento"
        )
        titulo.setObjectName(
            "tituloSecao"
        )

        layout.addWidget(titulo)

        self.rotulo_aluno = QLabel(
            "Nenhuma mensalidade selecionada"
        )
        self.rotulo_aluno.setObjectName(
            "destaque"
        )
        self.rotulo_aluno.setWordWrap(True)

        layout.addWidget(
            self.rotulo_aluno
        )

        formulario = QFormLayout()

        self.campo_valor = QDoubleSpinBox()
        self.campo_valor.setRange(
            0,
            999999.99,
        )
        self.campo_valor.setDecimals(2)
        self.campo_valor.setPrefix(
            "R$ "
        )

        self.combo_forma = QComboBox()
        self.combo_forma.addItem(
            "Selecione",
            None,
        )
        self.combo_forma.addItem(
            "Pix",
            "pix",
        )
        self.combo_forma.addItem(
            "Dinheiro",
            "dinheiro",
        )

        self.data_pagamento = QDateTimeEdit(
            QDateTime.currentDateTime()
        )
        self.data_pagamento.setCalendarPopup(
            True
        )
        self.data_pagamento.setDisplayFormat(
            "dd/MM/yyyy HH:mm"
        )

        self.campo_observacao = QTextEdit()
        self.campo_observacao.setPlaceholderText(
            "Observação opcional"
        )
        self.campo_observacao.setMaximumHeight(
            90
        )

        formulario.addRow(
            "Valor",
            self.campo_valor,
        )
        formulario.addRow(
            "Forma",
            self.combo_forma,
        )
        formulario.addRow(
            "Data",
            self.data_pagamento,
        )
        formulario.addRow(
            "Observação",
            self.campo_observacao,
        )

        layout.addLayout(formulario)

        self.botao_pagar = QPushButton(
            "Registrar pagamento"
        )
        self.botao_pagar.setObjectName(
            "botaoPrimario"
        )
        self.botao_pagar.setEnabled(False)

        self.botao_pagar.clicked.connect(
            self.registrar_pagamento
        )

        self.botao_limpar = QPushButton(
            "Limpar seleção"
        )
        self.botao_limpar.clicked.connect(
            self.limpar_selecao
        )

        botoes = QHBoxLayout()
        botoes.addWidget(
            self.botao_pagar
        )
        botoes.addWidget(
            self.botao_limpar
        )

        layout.addLayout(botoes)
        layout.addStretch()

        return frame

    def criar_lista_mensalidades(self):
        frame = QFrame()
        frame.setObjectName("cartao")

        layout = QVBoxLayout(frame)
        layout.setSpacing(12)

        topo = QHBoxLayout()

        titulo = QLabel(
            "Mensalidades"
        )
        titulo.setObjectName(
            "tituloSecao"
        )

        self.campo_pesquisa = QLineEdit()
        self.campo_pesquisa.setPlaceholderText(
            "Pesquisar aluno ou plano"
        )

        self.filtro_situacao = QComboBox()
        self.filtro_situacao.addItem(
            "Todas",
            None,
        )
        self.filtro_situacao.addItem(
            "Pendentes",
            "pendente",
        )
        self.filtro_situacao.addItem(
            "Pagas",
            "paga",
        )
        self.filtro_situacao.addItem(
            "Atrasadas",
            "atrasada",
        )
        self.filtro_situacao.addItem(
            "Canceladas",
            "cancelada",
        )

        topo.addWidget(titulo)
        topo.addStretch()
        topo.addWidget(
            self.campo_pesquisa
        )
        topo.addWidget(
            self.filtro_situacao
        )

        self.tabela_mensalidades = QTableWidget(
            0,
            8,
        )

        self.tabela_mensalidades.setHorizontalHeaderLabels(
            [
                "ID",
                "Aluno",
                "Plano",
                "Competência",
                "Vencimento",
                "Valor",
                "Situação",
                "Pagamento",
            ]
        )

        self.configurar_tabela(
            self.tabela_mensalidades
        )

        cabecalho = (
            self.tabela_mensalidades
            .horizontalHeader()
        )

        # ResizeToContents faz o cabecalho remediar todas as
        # linhas a cada setItem(): com a base cheia a aba
        # trava ao alternar. Interactive mantem o
        # redimensionar manual, com larguras iniciais fixas.
        cabecalho.setSectionResizeMode(
            0,
            QHeaderView
            .ResizeMode
            .Interactive,
        )
        cabecalho.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch,
        )

        for coluna in range(2, 8):
            cabecalho.setSectionResizeMode(
                coluna,
                QHeaderView
                .ResizeMode
                .Interactive,
            )

        self.tabela_mensalidades.setColumnWidth(0, 60)
        self.tabela_mensalidades.setColumnWidth(2, 110)
        self.tabela_mensalidades.setColumnWidth(3, 100)
        self.tabela_mensalidades.setColumnWidth(4, 110)
        self.tabela_mensalidades.setColumnWidth(5, 110)
        self.tabela_mensalidades.setColumnWidth(6, 110)
        self.tabela_mensalidades.setColumnWidth(7, 130)

        self.tabela_mensalidades.itemSelectionChanged.connect(
            self.selecionar_mensalidade
        )

        self.campo_pesquisa.textChanged.connect(
            self.atualizar_mensalidades
        )

        self.filtro_situacao.currentIndexChanged.connect(
            self.atualizar_mensalidades
        )

        layout.addLayout(topo)
        layout.addWidget(
            self.tabela_mensalidades
        )

        return frame

    def criar_aba_historico(self):
        aba = QWidget()

        layout = QVBoxLayout(aba)
        layout.setContentsMargins(
            10,
            10,
            10,
            10,
        )

        topo = QHBoxLayout()

        titulo = QLabel(
            "Pagamentos realizados"
        )
        titulo.setObjectName(
            "tituloSecao"
        )

        self.campo_pesquisa_historico = QLineEdit()
        self.campo_pesquisa_historico.setPlaceholderText(
            "Pesquisar aluno, plano ou forma"
        )

        topo.addWidget(titulo)
        topo.addStretch()
        topo.addWidget(
            self.campo_pesquisa_historico
        )

        self.botao_recibo = QPushButton(
            "Gerar recibo (PDF)"
        )
        self.botao_recibo.setObjectName(
            "botaoSecundario"
        )
        self.botao_recibo.setEnabled(False)
        self.botao_recibo.clicked.connect(
            self.gerar_recibo_historico
        )

        topo.addWidget(
            self.botao_recibo
        )

        self.tabela_pagamentos = QTableWidget(
            0,
            8,
        )

        self.tabela_pagamentos.setHorizontalHeaderLabels(
            [
                "ID",
                "Aluno",
                "Plano",
                "Competência",
                "Data",
                "Valor",
                "Forma",
                "Observação",
            ]
        )

        self.configurar_tabela(
            self.tabela_pagamentos
        )

        cabecalho = (
            self.tabela_pagamentos
            .horizontalHeader()
        )

        cabecalho.setSectionResizeMode(
            0,
            QHeaderView
            .ResizeMode
            .Interactive,
        )
        cabecalho.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch,
        )
        cabecalho.setSectionResizeMode(
            7,
            QHeaderView.ResizeMode.Stretch,
        )

        for coluna in range(2, 7):
            cabecalho.setSectionResizeMode(
                coluna,
                QHeaderView
                .ResizeMode
                .Interactive,
            )

        self.tabela_pagamentos.setColumnWidth(0, 60)
        self.tabela_pagamentos.setColumnWidth(2, 110)
        self.tabela_pagamentos.setColumnWidth(3, 100)
        self.tabela_pagamentos.setColumnWidth(4, 140)
        self.tabela_pagamentos.setColumnWidth(5, 110)
        self.tabela_pagamentos.setColumnWidth(6, 110)

        self.campo_pesquisa_historico.textChanged.connect(
            self.atualizar_historico
        )

        self.tabela_pagamentos.itemSelectionChanged.connect(
            self.atualizar_botao_recibo
        )

        layout.addLayout(topo)
        layout.addWidget(
            self.tabela_pagamentos
        )

        return aba

    @staticmethod
    def configurar_tabela(tabela):
        tabela.setSelectionBehavior(
            QAbstractItemView
            .SelectionBehavior
            .SelectRows
        )
        tabela.setSelectionMode(
            QAbstractItemView
            .SelectionMode
            .SingleSelection
        )
        tabela.setEditTriggers(
            QAbstractItemView
            .EditTrigger
            .NoEditTriggers
        )
        tabela.setAlternatingRowColors(
            True
        )
        tabela.verticalHeader().setVisible(
            False
        )

    def atualizar_mensalidades(self):
        linhas = repo.listar_mensalidades(
            self.conexao,
            self.campo_pesquisa.text(),
            self.filtro_situacao.currentData(),
        )

        self.tabela_mensalidades.setUpdatesEnabled(False)

        try:
            self.tabela_mensalidades.setRowCount(
                len(linhas)
            )

            for linha, mensalidade in enumerate(
                linhas
            ):
                valores = [
                    mensalidade["id"],
                    mensalidade["aluno"],
                    mensalidade["plano"],
                    mensalidade["competencia"],
                    self.formatar_data(
                        mensalidade["data_vencimento"]
                    ),
                    self.formatar_moeda(
                        mensalidade["valor"]
                    ),
                    mensalidade["situacao"].title(),
                    (
                        self.formatar_data_hora(
                            mensalidade["data_pagamento"]
                        )
                        if mensalidade["data_pagamento"]
                        else ""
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
                        6,
                        7,
                    ):
                        item.setTextAlignment(
                            Qt.AlignmentFlag.AlignCenter
                        )

                    self.tabela_mensalidades.setItem(
                        linha,
                        coluna,
                        item,
                    )

            self.tabela_mensalidades.clearSelection()
            self.limpar_selecao()
        finally:
            self.tabela_mensalidades.setUpdatesEnabled(True)

    def atualizar_historico(self):
        linhas = repo.listar_pagamentos(
            self.conexao,
            self.campo_pesquisa_historico.text(),
        )

        self.tabela_pagamentos.setUpdatesEnabled(False)

        try:
            self.tabela_pagamentos.setRowCount(
                len(linhas)
            )

            for linha, pagamento in enumerate(
                linhas
            ):
                valores = [
                    pagamento["id"],
                    pagamento["aluno"],
                    pagamento["plano"],
                    pagamento["competencia"],
                    self.formatar_data_hora(
                        pagamento["data_pagamento"]
                    ),
                    self.formatar_moeda(
                        pagamento["valor"]
                    ),
                    pagamento[
                        "forma_pagamento"
                    ].title(),
                    pagamento["observacao"] or "",
                ]

                for coluna, valor in enumerate(
                    valores
                ):
                    self.tabela_pagamentos.setItem(
                        linha,
                        coluna,
                        QTableWidgetItem(
                            str(valor)
                        ),
                    )

            self.atualizar_botao_recibo()
        finally:
            self.tabela_pagamentos.setUpdatesEnabled(True)

    def selecionar_mensalidade(self):
        linha = (
            self.tabela_mensalidades
            .currentRow()
        )

        if linha < 0:
            return

        mensalidade_id = int(
            self.tabela_mensalidades.item(
                linha,
                0,
            ).text()
        )

        mensalidade = repo.obter_mensalidade(
            self.conexao,
            mensalidade_id,
        )

        if mensalidade is None:
            return

        self.mensalidade_selecionada_id = (
            mensalidade_id
        )

        self.campo_valor.setValue(
            float(mensalidade["valor"])
        )

        self.rotulo_aluno.setText(
            (
                f"{mensalidade['aluno']}\n"
                f"Plano: {mensalidade['plano']}\n"
                f"Vencimento: "
                f"{self.formatar_data(mensalidade['data_vencimento'])}"
            )
        )

        pode_pagar = (
            mensalidade["situacao"]
            in (
                "pendente",
                "atrasada",
            )
        )

        self.botao_pagar.setEnabled(
            pode_pagar
        )

        if not pode_pagar:
            self.mensagem.setText(
                "A mensalidade selecionada não pode "
                "receber um novo pagamento."
            )

    def registrar_pagamento(self):
        if (
            self.mensalidade_selecionada_id
            is None
        ):
            QMessageBox.warning(
                self,
                "StrongFit Academia",
                "Selecione uma mensalidade.",
            )
            return

        try:
            pagamento_id = servicos_financeiro.registrar_pagamento(
                self.conexao,
                self.mensalidade_selecionada_id,
                self.campo_valor.value(),
                self.combo_forma.currentData(),
                self.campo_observacao
                .toPlainText(),
                momento=(
                    self.data_pagamento
                    .dateTime()
                    .toPython()
                ),
            )

        except RegraNegocioErro as erro:
            QMessageBox.warning(
                self,
                "StrongFit Academia",
                str(erro),
            )
            return

        self.atualizar_tudo()

        self.mensagem.setText(
            "Pagamento registrado com sucesso."
        )

        self.perguntar_recibo(pagamento_id)

    def perguntar_recibo(self, pagamento_id):
        """Pergunta se gera o recibo do pagamento novo."""
        resposta = QMessageBox.question(
            self,
            "StrongFit Academia",
            "Pagamento registrado com sucesso.\n"
            "Deseja gerar o recibo em PDF?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )

        if resposta != QMessageBox.StandardButton.Yes:
            return

        self.gerar_recibo(pagamento_id)

    def gerar_recibo(
        self,
        pagamento_id,
        caminho_destino=None,
    ):
        """Gera o PDF do recibo e oferece abrir o arquivo."""
        try:
            caminho = gerar_recibo_pdf(
                self.conexao,
                pagamento_id,
                caminho_destino=caminho_destino,
            )
        except ValueError as erro:
            QMessageBox.warning(
                self,
                "StrongFit Academia",
                str(erro),
            )
            return None
        except OSError as erro:
            QMessageBox.warning(
                self,
                "StrongFit Academia",
                "Não foi possível salvar o recibo: "
                f"{erro}",
            )
            return None

        resposta = QMessageBox.question(
            self,
            "StrongFit Academia",
            "Recibo salvo em:\n"
            f"{caminho}\n\n"
            "Deseja abrir o arquivo?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if resposta == QMessageBox.StandardButton.Yes:
            QDesktopServices.openUrl(
                QUrl.fromLocalFile(str(caminho))
            )

        return caminho

    def atualizar_botao_recibo(self):
        """Habilita o botão de recibo só com seleção."""
        self.botao_recibo.setEnabled(
            self.tabela_pagamentos.currentRow() >= 0
        )

    def gerar_recibo_historico(self):
        """Gera o recibo do pagamento selecionado."""
        linha = self.tabela_pagamentos.currentRow()

        if linha < 0:
            QMessageBox.warning(
                self,
                "StrongFit Academia",
                "Selecione um pagamento no histórico.",
            )
            return

        pagamento_id = int(
            self.tabela_pagamentos.item(
                linha,
                0,
            ).text()
        )

        sugestao = str(
            pasta_padrao_recibos(self.conexao)
            / nome_arquivo_recibo(pagamento_id)
        )

        caminho, _filtro = QFileDialog.getSaveFileName(
            self,
            "Salvar recibo em PDF",
            sugestao,
            "Arquivo PDF (*.pdf)",
        )

        if not caminho:
            return

        self.gerar_recibo(
            pagamento_id,
            caminho_destino=caminho,
        )

    def limpar_selecao(self):
        self.mensalidade_selecionada_id = None

        self.rotulo_aluno.setText(
            "Nenhuma mensalidade selecionada"
        )

        self.campo_valor.setValue(0)
        self.combo_forma.setCurrentIndex(0)
        self.data_pagamento.setDateTime(
            QDateTime.currentDateTime()
        )
        self.campo_observacao.clear()
        self.botao_pagar.setEnabled(False)

        if hasattr(
            self,
            "tabela_mensalidades",
        ):
            self.tabela_mensalidades.clearSelection()

    def atualizar_tudo(self):
        atualizar_inadimplencia(
            self.conexao
        )

        self.atualizar_mensalidades()
        self.atualizar_historico()

    @staticmethod
    def formatar_data(data_iso):
        if not data_iso:
            return ""

        partes = (
            str(data_iso)
            .split(" ")[0]
            .split("-")
        )

        if len(partes) != 3:
            return str(data_iso)

        return "/".join(
            reversed(partes)
        )

    @staticmethod
    def formatar_data_hora(valor):
        if not valor:
            return ""

        texto = str(valor)
        data, _, hora = texto.partition(" ")

        partes = data.split("-")

        if len(partes) == 3:
            data = "/".join(
                reversed(partes)
            )

        return (
            f"{data} {hora[:5]}"
            .strip()
        )

    @staticmethod
    def formatar_moeda(valor):
        numero = float(valor)

        formatado = (
            f"{numero:,.2f}"
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )

        return f"R$ {formatado}"