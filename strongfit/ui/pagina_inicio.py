from datetime import date

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from strongfit import (
    repositorio_dashboard as repo,
)
from strongfit.servicos_inadimplencia import (
    atualizar_inadimplencia,
)

from strongfit.ui.graficos_dashboard import (
    CartaoGraficoMovimentacao,
    CartaoGraficoPlanos,
    CartaoGraficoReceita,
)


MESES_COMPLETOS = {
    1: "Janeiro",
    2: "Fevereiro",
    3: "Março",
    4: "Abril",
    5: "Maio",
    6: "Junho",
    7: "Julho",
    8: "Agosto",
    9: "Setembro",
    10: "Outubro",
    11: "Novembro",
    12: "Dezembro",
}

DESTAQUES = {
    "padrao",
    "sucesso",
    "perigo",
    "aviso",
    "destaque",
    "neutro",
}


def competencia_anterior(competencia):
    """'2026-12' -> '2026-11'."""
    ano, mes = str(competencia)[:7].split("-")
    ano, mes = int(ano), int(mes)

    if mes == 1:
        return f"{ano - 1:04d}-12"

    return f"{ano:04d}-{mes - 1:02d}"


def variacao_percentual(atual, anterior):
    if anterior is None:
        return None

    anterior = float(anterior or 0)
    atual = float(atual or 0)

    if anterior == 0:
        return None

    return (atual - anterior) / anterior * 100


class CartaoIndicador(QFrame):
    def __init__(
        self,
        titulo,
        icone="•",
        destaque="padrao",
    ):
        super().__init__()

        if icone in DESTAQUES:
            destaque = icone
            icone = "•"

        self.setObjectName(
            "cartaoIndicador"
        )
        self.setProperty(
            "destaque",
            destaque,
        )
        self.setMinimumHeight(132)

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(
            18,
            16,
            18,
            14,
        )
        layout.setSpacing(4)

        linha_topo = QHBoxLayout()
        linha_topo.setContentsMargins(0, 0, 0, 0)

        self.icone = QLabel(str(icone))
        self.icone.setObjectName(
            "iconeIndicador"
        )
        self.icone.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        linha_topo.addWidget(self.icone)
        linha_topo.addStretch(1)

        self.valor = QLabel("0")
        self.valor.setObjectName(
            "valorIndicador"
        )

        self.rotulo = QLabel(titulo)
        self.rotulo.setObjectName(
            "rotuloIndicador"
        )
        self.rotulo.setWordWrap(True)

        self.variacao = QLabel("")
        self.variacao.setObjectName(
            "variacaoNeutra"
        )
        self.variacao.setWordWrap(True)

        layout.addLayout(linha_topo)
        layout.addWidget(self.valor)
        layout.addWidget(self.rotulo)
        layout.addWidget(self.variacao)

    def definir_valor(self, texto):
        self.valor.setText(str(texto))

    def definir_variacao(
        self,
        percentual,
        invertido=False,
    ):
        
        if percentual is None:
            self.variacao.setText(
                "sem base anterior"
            )
            self._aplicar_estilo_variacao(
                "variacaoNeutra"
            )
            return

        if percentual == 0:
            self.variacao.setText(
                "0% em relação ao mês anterior"
            )
            self._aplicar_estilo_variacao(
                "variacaoNeutra"
            )
            return

        subiu = percentual > 0
        seta = "↗" if subiu else "↘"

        self.variacao.setText(
            f"{seta} {percentual:+.0f}% "
            "em relação ao mês anterior"
        )

        bom = (not subiu) if invertido else subiu

        self._aplicar_estilo_variacao(
            "variacaoPositiva" if bom
            else "variacaoNegativa"
        )

    def _aplicar_estilo_variacao(
        self,
        object_name,
    ):
        self.variacao.setObjectName(object_name)
        estilo = self.variacao.style()
        estilo.unpolish(self.variacao)
        estilo.polish(self.variacao)
        self.variacao.update()


class PaginaInicio(QWidget):
    def __init__(self, conexao):
        super().__init__()

        self.conexao = conexao
        self._vencimentos = []
        self._mostrar_todos_vencimentos = False

        self.montar_interface()

        QTimer.singleShot(
            0,
            self.atualizar,
        )

    def montar_interface(self):
        layout_externo = QVBoxLayout(self)
        layout_externo.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        area_rolagem = QScrollArea()
        area_rolagem.setObjectName(
            "areaDashboard"
        )
        area_rolagem.setWidgetResizable(True)
        area_rolagem.setFrameShape(
            QFrame.Shape.NoFrame
        )
        area_rolagem.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        area_rolagem.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        conteudo = QWidget()
        conteudo.setObjectName(
            "conteudoDashboard"
        )
        conteudo.setMinimumWidth(900)

        layout = QVBoxLayout(conteudo)
        layout.setContentsMargins(
            24,
            24,
            24,
            24,
        )
        layout.setSpacing(18)

        layout.addLayout(self.criar_cabecalho())
        layout.addLayout(self.criar_cartoes_indicadores())
        layout.addLayout(self.criar_linha_graficos())
        layout.addLayout(self.criar_linha_inferior())

        self.mensagem = QLabel(
            "Painel aguardando atualização."
        )
        self.mensagem.setObjectName(
            "mensagem"
        )
        self.mensagem.setWordWrap(True)

        layout.addWidget(self.mensagem)

        area_rolagem.setWidget(conteudo)
        layout_externo.addWidget(
            area_rolagem
        )

    def criar_cabecalho(self):
        cabecalho = QHBoxLayout()
        cabecalho.setSpacing(12)

        textos = QVBoxLayout()
        textos.setSpacing(2)

        titulo = QLabel(
            "Visão geral"
        )
        titulo.setObjectName(
            "tituloPagina"
        )

        self.subtitulo = QLabel(
            "Acompanhe os resultados da sua academia."
        )
        self.subtitulo.setObjectName(
            "subtituloPagina"
        )

        textos.addWidget(titulo)
        textos.addWidget(self.subtitulo)

        self.seletor_mes = QComboBox()
        self.seletor_mes.setObjectName(
            "seletorMes"
        )
        self.seletor_mes.setMinimumWidth(170)

        hoje = date.today()
        ano, mes = hoje.year, hoje.month

       
        for recuo in range(5, -1, -1):
            total_meses = ano * 12 + (mes - 1) - recuo
            ano_item = total_meses // 12
            mes_item = total_meses % 12 + 1
            competencia = (
                f"{ano_item:04d}-{mes_item:02d}"
            )
            self.seletor_mes.addItem(
                f"{MESES_COMPLETOS[mes_item]} {ano_item}",
                competencia,
            )

        self.seletor_mes.setCurrentIndex(5)

        self.botao_atualizar = QPushButton(
            "↻  Atualizar painel"
        )
        self.botao_atualizar.setObjectName(
            "botaoPrimario"
        )
        self.botao_atualizar.setMinimumWidth(
            160
        )
        self.botao_atualizar.clicked.connect(
            self.atualizar
        )

        cabecalho.addLayout(textos, 1)
        cabecalho.addWidget(
            self.seletor_mes,
            0,
            Qt.AlignmentFlag.AlignBottom,
        )
        cabecalho.addWidget(
            self.botao_atualizar,
            0,
            Qt.AlignmentFlag.AlignBottom,
        )

        self.seletor_mes.currentIndexChanged.connect(
            self.atualizar
        )

        return cabecalho

    def criar_cartoes_indicadores(self):
        grade = QGridLayout()
        grade.setSpacing(14)

        self.cartao_alunos = CartaoIndicador(
            "Alunos cadastrados",
            "👥",
            "padrao",
        )

        self.cartao_matriculas = CartaoIndicador(
            "Matrículas ativas",
            "📄",
            "destaque",
        )

        self.cartao_receita = CartaoIndicador(
            "Receita do mês",
            "$",
            "sucesso",
        )

        self.cartao_atraso = CartaoIndicador(
            "Valor em atraso",
            "⚠",
            "perigo",
        )

        grade.addWidget(
            self.cartao_alunos,
            0,
            0,
        )
        grade.addWidget(
            self.cartao_matriculas,
            0,
            1,
        )
        grade.addWidget(
            self.cartao_receita,
            0,
            2,
        )
        grade.addWidget(
            self.cartao_atraso,
            0,
            3,
        )

        for coluna in range(4):
            grade.setColumnStretch(
                coluna,
                1,
            )

        return grade

    def criar_linha_graficos(self):
        linha = QHBoxLayout()
        linha.setSpacing(16)

        self.cartao_grafico_receita = (
            CartaoGraficoReceita()
        )

        self.cartao_grafico_planos = (
            CartaoGraficoPlanos()
        )

        linha.addWidget(
            self.cartao_grafico_receita,
            2,
        )
        linha.addWidget(
            self.cartao_grafico_planos,
            1,
        )

        return linha

    def criar_linha_inferior(self):
        linha = QHBoxLayout()
        linha.setSpacing(16)

        linha.addWidget(
            self.criar_cartao_vencimentos(),
            3,
        )

        self.cartao_grafico_movimentacao = (
            CartaoGraficoMovimentacao()
        )

        linha.addWidget(
            self.cartao_grafico_movimentacao,
            2,
        )

        return linha

    def criar_cartao_vencimentos(self):
        frame = QFrame()
        frame.setObjectName("cartao")
        frame.setMinimumHeight(340)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(10)

        titulo = QLabel(
            "Próximos vencimentos"
        )
        titulo.setObjectName(
            "tituloSecao"
        )

        barra_ferramentas = QHBoxLayout()
        barra_ferramentas.setSpacing(10)

        self.campo_busca = QLineEdit()
        self.campo_busca.setObjectName(
            "campoBusca"
        )
        self.campo_busca.setPlaceholderText(
            "🔍  Buscar aluno..."
        )
        self.campo_busca.setClearButtonEnabled(True)
        self.campo_busca.textChanged.connect(
            self.aplicar_filtro_vencimentos
        )

        self.filtro_situacao = QComboBox()
        self.filtro_situacao.setObjectName(
            "seletorMes"
        )
        self.filtro_situacao.addItem(
            "Todas as situações",
            None,
        )
        self.filtro_situacao.addItem(
            "Pendente",
            "pendente",
        )
        self.filtro_situacao.addItem(
            "Em atraso",
            "atrasada",
        )
        self.filtro_situacao.currentIndexChanged.connect(
            self.aplicar_filtro_vencimentos
        )

        barra_ferramentas.addWidget(
            self.campo_busca,
            1,
        )
        barra_ferramentas.addWidget(
            self.filtro_situacao,
            0,
        )

        self.tabela_vencimentos = QTableWidget(
            0,
            5,
        )

        self.tabela_vencimentos.setHorizontalHeaderLabels(
            [
                "Aluno",
                "Plano",
                "Vencimento",
                "Valor",
                "Situação",
            ]
        )

        self.configurar_tabela(
            self.tabela_vencimentos
        )

        cabecalho = (
            self.tabela_vencimentos
            .horizontalHeader()
        )

        cabecalho.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch,
        )
        cabecalho.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch,
        )

        for coluna in range(2, 5):
            cabecalho.setSectionResizeMode(
                coluna,
                QHeaderView
                .ResizeMode
                .ResizeToContents,
            )

        rodape = QHBoxLayout()
        rodape.setContentsMargins(0, 0, 0, 0)

        self.rotulo_contagem_vencimentos = QLabel("")
        self.rotulo_contagem_vencimentos.setObjectName(
            "textoAuxiliar"
        )

        self.botao_ver_todos = QPushButton(
            "Ver todos  →"
        )
        self.botao_ver_todos.setObjectName(
            "botaoFantasma"
        )
        self.botao_ver_todos.clicked.connect(
            self.alternar_ver_todos_vencimentos
        )

        rodape.addWidget(
            self.rotulo_contagem_vencimentos,
            1,
        )
        rodape.addWidget(self.botao_ver_todos)

        layout.addWidget(titulo)
        layout.addLayout(barra_ferramentas)
        layout.addWidget(
            self.tabela_vencimentos,
            1,
        )
        layout.addLayout(rodape)

        return frame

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


    def competencia_selecionada(self):
        competencia = self.seletor_mes.currentData()

        if competencia:
            return str(competencia)

        return date.today().strftime("%Y-%m")

    def atualizar(self):
        try:
            atualizar_inadimplencia(
                self.conexao
            )

            hoje = date.today()
            competencia = (
                self.competencia_selecionada()
            )
            competencia_ant = competencia_anterior(
                competencia
            )

            ano, mes = (
                int(parte)
                for parte in competencia.split("-")
            )
            inicio_mes = date(ano, mes, 1)

            if mes == 12:
                inicio_proximo_mes = date(
                    ano + 1,
                    1,
                    1,
                )
            else:
                inicio_proximo_mes = date(
                    ano,
                    mes + 1,
                    1,
                )

            alunos = repo.resumo_alunos(
                self.conexao
            )

            financeiro = (
                repo.resumo_financeiro_mes(
                    self.conexao,
                    competencia,
                    inicio_mes.isoformat(),
                    inicio_proximo_mes.isoformat(),
                )
            )

            matriculas = (
                repo.contar_matriculas_por_situacao(
                    self.conexao
                )
            )

            vencimentos = (
                repo.listar_proximos_vencimentos(
                    self.conexao,
                    hoje.isoformat(),
                    limite=50,
                )
            )

            receita_meses = (
                repo.listar_receita_ultimos_meses(
                    self.conexao,
                    limite=6,
                    fim_competencia=competencia,
                )
            )

            distribuicao = (
                repo.distribuicao_planos_ativos(
                    self.conexao
                )
            )

            movimentacao = (
                repo.movimentacao_ultimos_meses(
                    self.conexao,
                    limite=3,
                    fim_competencia=competencia,
                )
            )

            receita_anterior = (
                repo.receita_por_competencia(
                    self.conexao,
                    competencia_ant,
                )
            )
            alunos_novos = repo.alunos_novos_no_mes(
                self.conexao,
                competencia,
            )
            alunos_novos_ant = repo.alunos_novos_no_mes(
                self.conexao,
                competencia_ant,
            )
            matriculas_novas = (
                repo.matriculas_novas_no_mes(
                    self.conexao,
                    competencia,
                )
            )
            matriculas_novas_ant = (
                repo.matriculas_novas_no_mes(
                    self.conexao,
                    competencia_ant,
                )
            )
            atraso_atual = repo.valor_em_atraso(
                self.conexao
            )
            atraso_anterior = repo.valor_em_atraso(
                self.conexao,
                competencia_ant,
            )

        except Exception as erro:
            self.mensagem.setText(
                "Não foi possível atualizar o painel: "
                f"{erro}"
            )
            return

        self.cartao_alunos.definir_valor(
            alunos["total"]
        )
        self.cartao_alunos.definir_variacao(
            variacao_percentual(
                alunos_novos,
                alunos_novos_ant,
            )
        )

        self.cartao_matriculas.definir_valor(
            matriculas["ativa"]
        )
        self.cartao_matriculas.definir_variacao(
            variacao_percentual(
                matriculas_novas,
                matriculas_novas_ant,
            )
        )

        self.cartao_receita.definir_valor(
            self.formatar_moeda_curta(
                financeiro["receita_mes"]
            )
        )
        self.cartao_receita.definir_variacao(
            variacao_percentual(
                financeiro["receita_mes"],
                receita_anterior,
            )
        )

        self.cartao_atraso.definir_valor(
            self.formatar_moeda_curta(
                atraso_atual
            )
        )
    
        self.cartao_atraso.definir_variacao(
            variacao_percentual(
                atraso_atual,
                atraso_anterior,
            ),
            invertido=True,
        )

        self.cartao_grafico_receita.atualizar(
            receita_meses
        )
        self.cartao_grafico_planos.atualizar(
            distribuicao
        )
        self.cartao_grafico_movimentacao.atualizar(
            movimentacao
        )

        
        self._vencimentos = list(vencimentos)
        self.aplicar_filtro_vencimentos()

        self.subtitulo.setText(
            "Acompanhe os resultados da sua academia.  "
            f"Dados de {MESES_COMPLETOS[mes]} de {ano}, "
            f"atualizados em {hoje.strftime('%d/%m/%Y')}."
        )

        self.mensagem.setText(
            "Painel atualizado com sucesso."
        )


    def alternar_ver_todos_vencimentos(self):
        self._mostrar_todos_vencimentos = (
            not self._mostrar_todos_vencimentos
        )

        self.botao_ver_todos.setText(
            "Ver menos  ↑"
            if self._mostrar_todos_vencimentos
            else "Ver todos  →"
        )

        self.aplicar_filtro_vencimentos()

    def aplicar_filtro_vencimentos(self, *_args):
        busca = (
            self.campo_busca.text()
            .strip()
            .lower()
        )
        situacao = self.filtro_situacao.currentData()

        filtrados = []

        for vencimento in self._vencimentos:
            if situacao and vencimento["situacao"] != situacao:
                continue

            if busca and busca not in str(
                vencimento["aluno"]
            ).lower():
                continue

            filtrados.append(vencimento)

        total_filtrado = len(filtrados)

        if not self._mostrar_todos_vencimentos:
            filtrados = filtrados[:8]

        self.preencher_vencimentos(filtrados)

        if total_filtrado == 0:
            self.rotulo_contagem_vencimentos.setText(
                "Nenhum vencimento pendente ou em atraso."
            )
        else:
            self.rotulo_contagem_vencimentos.setText(
                f"Mostrando {len(filtrados)} de "
                f"{total_filtrado} vencimento(s)."
            )

    def preencher_vencimentos(
        self,
        vencimentos,
    ):
        tabela = self.tabela_vencimentos

        tabela.setRowCount(0)
        tabela.setRowCount(
            len(vencimentos)
        )

        for linha, vencimento in enumerate(
            vencimentos
        ):
            situacao = str(
                vencimento["situacao"]
            )

            tabela.setItem(
                linha,
                0,
                QTableWidgetItem(
                    str(vencimento["aluno"])
                ),
            )
            tabela.setItem(
                linha,
                1,
                QTableWidgetItem(
                    str(vencimento["plano"])
                ),
            )
            tabela.setItem(
                linha,
                2,
                QTableWidgetItem(
                    self.formatar_data(
                        vencimento[
                            "data_vencimento"
                        ]
                    )
                ),
            )
            tabela.setItem(
                linha,
                3,
                QTableWidgetItem(
                    self.formatar_moeda(
                        vencimento["valor"]
                    )
                ),
            )

            rotulo_situacao = QLabel(
                "Pendente"
                if situacao == "pendente"
                else "Em atraso"
            )
            rotulo_situacao.setObjectName(
                "statusPendente"
                if situacao == "pendente"
                else "statusAtrasado"
            )
            rotulo_situacao.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            tabela.setCellWidget(
                linha,
                4,
                rotulo_situacao,
            )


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
    def formatar_moeda(valor):
        numero = float(valor or 0)

        formatado = (
            f"{numero:,.2f}"
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )

        return f"R$ {formatado}"

    @staticmethod
    def formatar_moeda_curta(valor):
        """Moeda sem centavos, para os KPI cards: "R$ 38.600"."""
        numero = float(valor or 0)

        formatado = (
            f"{numero:,.0f}"
            .replace(",", ".")
        )

        return f"R$ {formatado}"
