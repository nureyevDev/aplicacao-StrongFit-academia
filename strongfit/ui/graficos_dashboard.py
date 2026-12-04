from datetime import date

from PySide6.QtCore import QMargins, QPointF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QPainter,
    QPen,
)
from PySide6.QtCharts import (
    QAbstractBarSeries,
    QAreaSeries,
    QBarCategoryAxis,
    QBarSeries,
    QBarSet,
    QChart,
    QChartView,
    QLineSeries,
    QPieSeries,
    QValueAxis,
)
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsSimpleTextItem,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


MESES = {
    "01": "Jan",
    "02": "Fev",
    "03": "Mar",
    "04": "Abr",
    "05": "Mai",
    "06": "Jun",
    "07": "Jul",
    "08": "Ago",
    "09": "Set",
    "10": "Out",
    "11": "Nov",
    "12": "Dez",
}


def formatar_moeda_curta(valor):
    """"R$ 38.600": sem centavos, com separador de milhar pt-BR."""
    numero = float(valor or 0)
    formatado = f"{numero:,.0f}".replace(",", ".")
    return f"R$ {formatado}"


def _competencias_ultimos_meses(limite, fim_competencia=None):
    """Lista de competências ("YYYY-MM") terminando em fim_competencia."""
    if fim_competencia:
        ano, mes = str(fim_competencia)[:7].split("-")
        ano, mes = int(ano), int(mes)
    else:
        hoje = date.today()
        ano, mes = hoje.year, hoje.month

    competencias = []

    for recuo in range(limite - 1, -1, -1):
        total_meses = ano * 12 + (mes - 1) - recuo
        competencias.append(
            f"{total_meses // 12:04d}-{total_meses % 12 + 1:02d}"
        )

    return competencias


class CartaoGraficoReceita(QFrame):
    def __init__(self):
        super().__init__()

        self.setObjectName("cartaoGrafico")
        self.setMinimumHeight(390)

        self._serie_linha = None
        # A série inferior TAMBÉM precisa ficar guardada: o
        # QAreaSeries não mantém vivas as QLineSeries superior
        # e inferior no PySide6 — se a referência Python morrer,
        # o C++ apaga a série e o gráfico quebra (segfault) no
        # próximo ciclo de eventos. Ver atualizar().
        self._serie_inferior = None
        # A área TAMBÉM fica guardada: é ela que é adicionada
        # ao gráfico (e tem os eixos anexados), então é com ela
        # que _reposicionar_rotulos_ponto() chama mapToPosition.
        # A linha superior, sozinha, não tem eixos anexados e o
        # mapToPosition com ela devolve o mesmo ponto degenerado
        # para todos os pontos (rótulos empilhados no topo).
        self._serie_area = None
        self._pontos = []
        self._rotulos_ponto = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(
            20,
            16,
            20,
            16,
        )
        layout.setSpacing(4)

        titulo = QLabel(
            "Receita mensal"
        )
        titulo.setObjectName(
            "tituloSecao"
        )

        self.subtitulo = QLabel(
            "Evolução nos últimos 6 meses"
        )
        self.subtitulo.setObjectName(
            "subtituloGrafico"
        )

        self.grafico = QChart()
        self.grafico.legend().hide()
        self.grafico.setBackgroundVisible(
            False
        )
        self.grafico.setPlotAreaBackgroundVisible(
            False
        )
        self.grafico.setMargins(
            QMargins(0, 10, 0, 0)
        )

        self.grafico.plotAreaChanged.connect(
            self._reposicionar_rotulos_ponto
        )

        # Os eixos são criados UMA vez aqui e reutilizados em
        # atualizar(): recriá-los a cada atualização deixava os
        # rótulos antigos órfãos na cena (removeAxis não remove
        # os itens de texto do eixo), e a cada refresh os rótulos
        # do eixo apareciam duplicados (fantasma). Em atualizar()
        # só mudam as categorias do eixo X e a faixa do eixo Y.
        self._eixo_x = QBarCategoryAxis()
        self._eixo_x.setLabelsColor(
            QColor("#667085")
        )
        self._eixo_x.setGridLineVisible(False)

        self._eixo_y = QValueAxis()
        # Sem casas decimais e sem valores crus: "R$ 50000".
        # O QtCharts não aplica separador de milhar no eixo; os
        # valores exatos, formatados em pt-BR, estão nos rótulos
        # dos pontos, acima da linha.
        self._eixo_y.setLabelFormat(
            "R$ %.0f"
        )
        self._eixo_y.setLabelsColor(
            QColor("#667085")
        )
        self._eixo_y.setGridLineColor(
            QColor("#E3E6EB")
        )
        self._eixo_y.setMinorGridLineVisible(
            False
        )

        self.grafico.addAxis(
            self._eixo_x,
            Qt.AlignmentFlag.AlignBottom,
        )
        self.grafico.addAxis(
            self._eixo_y,
            Qt.AlignmentFlag.AlignLeft,
        )

        self.visualizacao = QChartView(
            self.grafico
        )
        self.visualizacao.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )
        self.visualizacao.setMinimumHeight(
            310
        )

        layout.addWidget(titulo)
        layout.addWidget(self.subtitulo)
        layout.addWidget(
            self.visualizacao,
            1,
        )

    def atualizar(self, linhas):
        # _rotulos_ponto guarda tuplas (rotulo, indice, total):
        # é preciso desempacotar antes de chamar .scene().
        # QGraphicsSimpleTextItem não é QObject e não tem
        # deleteLater(): basta remover da cena e soltar a
        # referência — o Python recolhe o objeto.
        for rotulo, _indice, _total in self._rotulos_ponto:
            cena = rotulo.scene()
            if cena is not None:
                cena.removeItem(rotulo)

        self._rotulos_ponto = []
        self._pontos = []

        # Primeiro remove as séries antigas do gráfico e só
        # depois solta as referências: enquanto a área existir,
        # ela ainda aponta para as linhas superior e inferior.
        self.grafico.removeAllSeries()

        # Os eixos NÃO são removidos nem recriados aqui: são os
        # mesmos do __init__ (ver comentário lá). Só as séries
        # e os rótulos dos pontos são refeitos.
        self._serie_linha = None
        self._serie_inferior = None
        self._serie_area = None

        linha_superior = QLineSeries()
        linha_inferior = QLineSeries()

        caneta = QPen(
            QColor("#18191E")
        )
        caneta.setWidth(3)

        linha_superior.setPen(caneta)
        linha_superior.setPointsVisible(
            True
        )
        # Sem rótulos automáticos: o Qt imprimiria "R$ 38600.0".
        # Os rótulos formatados são desenhados em _criar_rotulos_ponto.
        linha_superior.setPointLabelsVisible(
            False
        )

        categorias = []
        maior_valor = 0.0

        for indice, linha in enumerate(
            linhas
        ):
            total = float(
                linha["total"] or 0
            )

            competencia = str(
                linha["competencia"]
            )

            mes = competencia.split("-")[
                1
            ]

            categorias.append(
                MESES.get(
                    mes,
                    mes,
                )
            )

            linha_superior.append(
                indice,
                total,
            )

            linha_inferior.append(
                indice,
                0,
            )

            self._pontos.append(
                (indice, total)
            )

            maior_valor = max(
                maior_valor,
                total,
            )

        if not categorias:
            categorias = [
                "Sem dados"
            ]

            linha_superior.append(
                0,
                0,
            )
            linha_inferior.append(
                0,
                0,
            )

            self._pontos.append((0, 0.0))

        self._serie_linha = linha_superior
        self._serie_inferior = linha_inferior

        area = QAreaSeries(
            linha_superior,
            linha_inferior,
        )

        area.setColor(
            QColor(
                248,
                199,
                25,
                70,
            )
        )
        area.setBorderColor(
            QColor("#18191E")
        )

        self._serie_area = area

        self.grafico.addSeries(area)

        # Eixos reutilizados do __init__: só as categorias e a
        # faixa mudam. A configuração (cores, formato, grades)
        # é a mesma de antes.
        self._eixo_x.clear()
        self._eixo_x.append(categorias)

        limite_superior = max(
            maior_valor * 1.25,
            100,
        )

        self._eixo_y.setRange(
            0,
            limite_superior,
        )
        self._eixo_y.setTickCount(6)

        area.attachAxis(self._eixo_x)
        area.attachAxis(self._eixo_y)

        self._criar_rotulos_ponto()
        self._reposicionar_rotulos_ponto()

    def _criar_rotulos_ponto(self):
        cena = self.grafico.scene()
        if cena is None:
            return

        fonte = QFont("Google Sans", 9)
        fonte.setBold(True)

        for indice, total in self._pontos:
            rotulo = QGraphicsSimpleTextItem(
                formatar_moeda_curta(total)
            )
            rotulo.setFont(fonte)
            rotulo.setBrush(QColor("#18191E"))
            cena.addItem(rotulo)
            self._rotulos_ponto.append(
                (rotulo, indice, total)
            )

    def _reposicionar_rotulos_ponto(self, *_args):
        if self._serie_area is None:
            return

        for rotulo, indice, total in self._rotulos_ponto:
            # A área é a série adicionada ao gráfico e com os
            # eixos anexados: só com ela o mapToPosition devolve
            # a posição real de cada ponto. Com a linha superior
            # (sem eixos) todos os pontos caíam no mesmo lugar.
            posicao = self.grafico.mapToPosition(
                QPointF(indice, total),
                self._serie_area,
            )
            largura = rotulo.boundingRect().width()
            altura = rotulo.boundingRect().height()
            rotulo.setPos(
                posicao.x() - largura / 2,
                posicao.y() - altura - 6,
            )


class CartaoGraficoPlanos(QFrame):
    CORES = [
        "#F8C719",
        "#18191E",
        "#7D8590",
        "#F97316",
        "#2563EB",
        "#16A34A",
    ]

    def __init__(self):
        super().__init__()

        self.setObjectName("cartaoGrafico")
        self.setMinimumHeight(390)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(
            20,
            16,
            20,
            16,
        )
        layout.setSpacing(4)

        titulo = QLabel(
            "Distribuição dos planos"
        )
        titulo.setObjectName(
            "tituloSecao"
        )

        self.subtitulo = QLabel(
            "Matrículas ativas por plano"
        )
        self.subtitulo.setObjectName(
            "subtituloGrafico"
        )

        self.grafico = QChart()
        self.grafico.setBackgroundVisible(
            False
        )
        self.grafico.setPlotAreaBackgroundVisible(
            False
        )
        self.grafico.setAnimationOptions(
            QChart.AnimationOption
            .SeriesAnimations
        )

        # Legenda do Qt escondida: a legenda é a lateral própria.
        self.grafico.legend().hide()

        self.grafico.plotAreaChanged.connect(
            self._reposicionar_total
        )

        self.visualizacao = QChartView(
            self.grafico
        )
        self.visualizacao.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )
        self.visualizacao.setMinimumHeight(
            310
        )

        # Total no centro do donut, sobre a viewport do gráfico.
        self.rotulo_total = QLabel(
            self.visualizacao.viewport()
        )
        self.rotulo_total.setObjectName(
            "totalDonut"
        )
        self.rotulo_total.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self.rotulo_total.setText(
            "0<br>"
            "<span style='font-size: 9pt; "
            "color: #667085;'>matrículas</span>"
        )

        self.painel_legenda = QWidget()
        self.painel_legenda.setMinimumWidth(170)
        self.painel_legenda.setMaximumWidth(230)

        self.layout_legenda = QVBoxLayout(
            self.painel_legenda
        )
        self.layout_legenda.setContentsMargins(
            4,
            48,
            0,
            8,
        )
        self.layout_legenda.setSpacing(10)

        area_grafico = QHBoxLayout()
        area_grafico.setContentsMargins(0, 0, 0, 0)
        area_grafico.setSpacing(4)
        area_grafico.addWidget(
            self.visualizacao,
            1,
        )
        area_grafico.addWidget(
            self.painel_legenda,
            0,
        )

        layout.addWidget(titulo)
        layout.addWidget(
            self.subtitulo
        )
        layout.addLayout(
            area_grafico,
            1,
        )

    def atualizar(self, linhas):
        self.grafico.removeAllSeries()

        serie = QPieSeries()
        serie.setHoleSize(0.52)
        serie.setPieSize(0.82)

        total = sum(
            int(linha["quantidade"] or 0)
            for linha in linhas
        )

        itens_legenda = []

        if total == 0:
            fatia = serie.append(
                "Sem matrículas",
                1,
            )
            fatia.setColor(
                QColor("#E3E6EB")
            )
            fatia.setLabelVisible(False)
            fatia.setBorderColor(
                QColor("#FFFFFF")
            )
            fatia.setBorderWidth(2)

            itens_legenda.append(
                ("#E3E6EB", "Sem matrículas ativas", 0, 0.0)
            )

        else:
            for indice, linha in enumerate(
                linhas
            ):
                quantidade = int(
                    linha["quantidade"]
                    or 0
                )

                percentual = (
                    quantidade
                    / total
                    * 100
                )

                fatia = serie.append(
                    str(linha["plano"]),
                    quantidade,
                )

                cor = self.CORES[
                    indice
                    % len(self.CORES)
                ]

                fatia.setColor(
                    QColor(cor)
                )

                fatia.setBorderColor(
                    QColor("#FFFFFF")
                )

                fatia.setBorderWidth(2)
                fatia.setLabelVisible(False)

                itens_legenda.append(
                    (
                        cor,
                        str(linha["plano"]),
                        quantidade,
                        percentual,
                    )
                )

        self.subtitulo.setText(
            f"Total de {total} matrícula(s) ativas."
        )

        self.rotulo_total.setText(
            f"<span style='font-size: 20pt; "
            f"font-weight: bold;'>{total}</span><br>"
            "<span style='font-size: 9pt; "
            "color: #667085;'>matrículas</span>"
        )
        self.rotulo_total.adjustSize()

        self._preencher_legenda(itens_legenda)

        self.grafico.addSeries(
            serie
        )

        self._reposicionar_total()

    def _preencher_legenda(self, itens):
        while self.layout_legenda.count():
            item = self.layout_legenda.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        for cor, nome, quantidade, percentual in itens:
            linha = QWidget()
            layout_linha = QHBoxLayout(linha)
            layout_linha.setContentsMargins(
                0, 0, 0, 0
            )
            layout_linha.setSpacing(8)

            bolinha = QLabel()
            bolinha.setObjectName("legendaCor")
            bolinha.setFixedSize(12, 12)
            bolinha.setStyleSheet(
                f"background-color: {cor}; "
                "border-radius: 6px;"
            )

            rotulo_nome = QLabel(nome)
            rotulo_nome.setObjectName(
                "legendaNome"
            )

            rotulo_valor = QLabel(
                f"{quantidade}  ({percentual:.0f}%)"
            )
            rotulo_valor.setObjectName(
                "legendaQuantidade"
            )

            layout_linha.addWidget(bolinha)
            layout_linha.addWidget(
                rotulo_nome,
                1,
            )
            layout_linha.addWidget(rotulo_valor)

            self.layout_legenda.addWidget(linha)

        self.layout_legenda.addStretch(1)

    def _reposicionar_total(self, *_args):
        if self.rotulo_total is None:
            return

        try:
            centro = self.visualizacao.mapFromScene(
                self.grafico.plotArea().center()
            )
        except Exception:
            centro = self.visualizacao.rect().center()

        self.rotulo_total.adjustSize()
        self.rotulo_total.move(
            int(centro.x() - self.rotulo_total.width() / 2),
            int(centro.y() - self.rotulo_total.height() / 2),
        )

    def resizeEvent(self, evento):
        super().resizeEvent(evento)
        self._reposicionar_total()


class CartaoGraficoMovimentacao(QFrame):
    """Barras agrupadas: novas matrículas x encerramentos.

    Últimos 3 meses. Amarelo #F8C719 para novas, preto #18191E
    para encerradas, rótulos de valor fora da barra e legenda
    embaixo do gráfico.
    """

    def __init__(self):
        super().__init__()

        self.setObjectName("cartaoGrafico")
        self.setMinimumHeight(340)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(
            20,
            16,
            20,
            16,
        )
        layout.setSpacing(4)

        titulo = QLabel(
            "Movimentação de alunos"
        )
        titulo.setObjectName(
            "tituloSecao"
        )

        self.subtitulo = QLabel(
            "Comparativo de entradas e saídas."
        )
        self.subtitulo.setObjectName(
            "subtituloGrafico"
        )

        self.grafico = QChart()
        self.grafico.setBackgroundVisible(
            False
        )
        self.grafico.setPlotAreaBackgroundVisible(
            False
        )
        self.grafico.setMargins(
            QMargins(0, 10, 0, 0)
        )

        self.grafico.legend().setVisible(True)
        self.grafico.legend().setAlignment(
            Qt.AlignmentFlag.AlignBottom
        )
        self.grafico.legend().setLabelColor(
            QColor("#344054")
        )
        self.grafico.legend().setFont(
            QFont("Google Sans", 9)
        )

        self.visualizacao = QChartView(
            self.grafico
        )
        self.visualizacao.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )
        self.visualizacao.setMinimumHeight(
            260
        )

        layout.addWidget(titulo)
        layout.addWidget(self.subtitulo)
        layout.addWidget(
            self.visualizacao,
            1,
        )

    def atualizar(self, linhas):
        self.grafico.removeAllSeries()

        for eixo in list(
            self.grafico.axes()
        ):
            self.grafico.removeAxis(eixo)

        linhas = list(linhas or [])

        if not linhas:
            linhas = [
                {
                    "competencia": competencia,
                    "novas": 0,
                    "encerradas": 0,
                }
                for competencia in (
                    _competencias_ultimos_meses(3)
                )
            ]

        categorias = []
        valores_novas = []
        valores_encerradas = []
        maior_valor = 0

        for linha in linhas:
            competencia = str(
                linha["competencia"]
            )
            mes = competencia.split("-")[1]
            categorias.append(
                MESES.get(mes, mes)
            )

            novas = int(linha["novas"] or 0)
            encerradas = int(
                linha["encerradas"] or 0
            )

            valores_novas.append(novas)
            valores_encerradas.append(encerradas)
            maior_valor = max(
                maior_valor,
                novas,
                encerradas,
            )

        conjunto_novas = QBarSet("Novas matrículas")
        conjunto_novas.setColor(QColor("#F8C719"))
        conjunto_novas.setBorderColor(
            QColor("#F8C719")
        )
        # A fonte/cor dos rótulos de valor é do QBarSet,
        # não da série: QBarSeries não tem esse método.
        conjunto_novas.setLabelFont(
            QFont("Google Sans", 9)
        )
        conjunto_novas.setLabelColor(
            QColor("#18191E")
        )
        conjunto_novas.append(valores_novas)

        conjunto_encerradas = QBarSet("Encerramentos")
        conjunto_encerradas.setColor(
            QColor("#18191E")
        )
        conjunto_encerradas.setBorderColor(
            QColor("#18191E")
        )
        conjunto_encerradas.setLabelFont(
            QFont("Google Sans", 9)
        )
        conjunto_encerradas.setLabelColor(
            QColor("#18191E")
        )
        conjunto_encerradas.append(valores_encerradas)

        serie = QBarSeries()
        serie.append(conjunto_novas)
        serie.append(conjunto_encerradas)
        serie.setBarWidth(0.55)
        serie.setLabelsVisible(True)
        serie.setLabelsPosition(
            QAbstractBarSeries.LabelsPosition
            .LabelsOutsideEnd
        )
        serie.setLabelsFormat("@value")

        self.grafico.addSeries(serie)

        eixo_x = QBarCategoryAxis()
        eixo_x.append(categorias)
        eixo_x.setLabelsColor(
            QColor("#667085")
        )
        eixo_x.setGridLineVisible(False)

        eixo_y = QValueAxis()
        eixo_y.setLabelFormat("%d")
        eixo_y.setLabelsColor(
            QColor("#667085")
        )
        eixo_y.setGridLineColor(
            QColor("#E3E6EB")
        )
        eixo_y.setMinorGridLineVisible(False)
        eixo_y.setRange(
            0,
            max(maior_valor * 1.25, 5),
        )
        eixo_y.setTickCount(5)

        self.grafico.addAxis(
            eixo_x,
            Qt.AlignmentFlag.AlignBottom,
        )
        self.grafico.addAxis(
            eixo_y,
            Qt.AlignmentFlag.AlignLeft,
        )

        serie.attachAxis(eixo_x)
        serie.attachAxis(eixo_y)

        total = sum(valores_novas) + sum(
            valores_encerradas
        )

        if total == 0:
            self.subtitulo.setText(
                "Comparativo de entradas e saídas — "
                "sem movimentação no período."
            )
        else:
            self.subtitulo.setText(
                "Comparativo de entradas e saídas."
            )
