from pathlib import Path
_PASTA_ASSETS = Path(__file__).resolve().parent.parent / "assets"
_URL_SETA_CIMA = str(
    _PASTA_ASSETS / "seta_cima.png"
).replace("\\", "/")
_URL_SETA_BAIXO = str(
    _PASTA_ASSETS / "seta_baixo.png"
).replace("\\", "/")

ESTILO_GLOBAL = """
/* =========================================================
   BASE DA APLICAÇÃO
   ========================================================= */

QMainWindow,
QDialog,
QWidget#pagina,
QWidget#conteudoDashboard,
QWidget#conteudoPaginaAlunos {
    background-color: #F7F8FA;
}

/* =========================================================
   TELA DE LOGIN
   ========================================================= */

QWidget#janelaLogin {
    background-color: #F8C719;
}

QWidget#janelaLogin QLabel {
    background-color: transparent;
    color: #18181B;
}

QWidget#janelaLogin QLabel#logoLogin {
    background-color: transparent;
    border: none;
    padding: 4px;
}

QWidget#janelaLogin QLabel#subtituloLogin {
    background-color: transparent;
    color: #3F3F46;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 500;
    font-size: 10pt;
}

QWidget#janelaLogin QLabel#rotuloCampo {
    background-color: transparent;
    color: #18181B;
    border: none;
    padding: 0 0 3px 0;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}

QWidget#janelaLogin QFrame#cartao {
    background-color: #FFFFFF;
    border: 1px solid #E1B00A;
    border-radius: 14px;
}

QWidget#janelaLogin QLineEdit {
    background-color: #FFFFFF;
    color: #18181B;
    border: 1px solid #C9CDD4;
    border-radius: 9px;
    padding: 9px 12px;
    min-height: 34px;
}

QWidget#janelaLogin QLineEdit:hover {
    border-color: #9096A0;
}

QWidget#janelaLogin QLineEdit:focus {
    border: 2px solid #18181B;
}

QWidget#janelaLogin QCheckBox {
    background-color: transparent;
    color: #18181B;
}

QWidget#janelaLogin QPushButton#botaoEntrar {
    background-color: #D62F2F;
    color: #FFFFFF;
    border: 1px solid #BC2222;
    border-radius: 9px;
    padding: 10px 16px;
    min-height: 34px;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}

QWidget#janelaLogin QPushButton#botaoEntrar:hover {
    background-color: #E23C3C;
    color: #FFFFFF;
    border-color: #B91C1C;
}

QWidget#janelaLogin QPushButton#botaoEntrar:pressed {
    background-color: #A91F1F;
    color: #FFFFFF;
}

QWidget#janelaLogin QPushButton#botaoEntrar:disabled {
    background-color: #E5E7EB;
    color: #9CA3AF;
    border-color: #D1D5DB;
}

QWidget#janelaLogin QLabel#mensagem {
    background-color: #FFF4C2;
    color: #3F3500;
    border: 1px solid #D9A900;
    border-radius: 9px;
    padding: 10px 12px;
}

QWidget {
    color: #18181B;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-size: 10pt;
}

QLabel {
    background-color: transparent;
}


/* =========================================================
   BARRA LATERAL
   ========================================================= */

QFrame#barraLateral {
    background-color: #F8C719;
    border: none;
    border-right: 1px solid #E5B710;
}

QLabel#logoLateral {
    background-color: transparent;
    border: none;
    padding: 2px;
}

QLabel#descricaoSistema {
    color: #27272A;
    font-size: 9pt;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 500;
    padding-bottom: 10px;
}

QPushButton[menu="true"] {
    background-color: transparent;
    color: #18181B;
    border: none;
    border-radius: 10px;
    padding: 12px 15px;
    min-height: 28px;
    text-align: left;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 500;
    font-size: 10pt;
}

QPushButton[menu="true"]:hover {
    background-color: rgba(24, 24, 27, 0.09);
}

QPushButton[menu="true"]:checked {
    background-color: #18181B;
    color: #F8C719;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}

QPushButton[menu="true"]:disabled {
    background-color: transparent;
    color: rgba(24, 24, 27, 0.38);
    border: none;
}

QLabel#usuarioLogado {
    background-color: transparent;
    color: #18181B;
    border-top: 1px solid rgba(24, 24, 27, 0.16);
    border-radius: 0;
    padding: 14px 5px 8px 5px;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}

QPushButton#botaoMinhaSenha {
    background-color: transparent;
    color: #18181B;
    border: 1px solid #18181B;
    border-radius: 9px;
    padding: 9px 14px;
    min-height: 30px;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}

QPushButton#botaoMinhaSenha:hover {
    background-color: rgba(24, 24, 27, 0.08);
}

QPushButton#botaoSair {
    background-color: #D62F2F;
    color: #FFFFFF;
    border: 1px solid #BC2222;
    border-radius: 9px;
    padding: 9px 14px;
    min-height: 30px;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}

QPushButton#botaoSair:hover {
    background-color: #E23C3C;
}

QPushButton#botaoSair:pressed {
    background-color: #A91F1F;
}

QLabel#versao {
    color: #3F3F46;
    font-size: 8pt;
    padding-top: 5px;
}


/* =========================================================
   TÍTULOS
   ========================================================= */

QLabel#tituloPagina {
    color: #111318;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
    font-size: 23pt;
}

QLabel#subtituloPagina {
    color: #667085;
    font-size: 10pt;
}

QLabel#tituloSecao {
    color: #18181B;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
    font-size: 12pt;
}

QLabel#textoAuxiliar {
    color: #71717A;
    font-size: 9pt;
}


/* =========================================================
   CARTÕES
   ========================================================= */

QFrame#cartao,
QFrame#cartaoGrafico,
QFrame#cartaoTabela {
    background-color: #FFFFFF;
    border: 1px solid #E3E6EB;
    border-radius: 12px;
}

QFrame#cartaoIndicador {
    background-color: #FFFFFF;
    border: 1px solid #E3E6EB;
    border-radius: 12px;
}

QFrame#cartao:hover,
QFrame#cartaoIndicador:hover {
    border-color: #C7CBD2;
}

QLabel#valorIndicador {
    color: #15171C;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
    font-size: 22pt;
}

QLabel#rotuloIndicador {
    color: #667085;
    font-size: 10pt;
}

QLabel#variacaoPositiva {
    color: #139C50;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
    font-size: 9pt;
}

QLabel#variacaoNegativa {
    color: #DC2626;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
    font-size: 9pt;
}

QLabel#iconeIndicador {
    background-color: #FFF4C2;
    color: #C78F00;
    border-radius: 20px;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
    font-size: 15pt;
    min-width: 40px;
    min-height: 40px;
    max-width: 40px;
    max-height: 40px;
}


/* =========================================================
   CAMPOS DE FORMULÁRIO
   ========================================================= */

QLineEdit,
QComboBox,
QDateEdit,
QDateTimeEdit,
QSpinBox,
QDoubleSpinBox,
QTextEdit {
    background-color: #FFFFFF;
    color: #18181B;
    border: 1px solid #D7DAE0;
    border-radius: 9px;
    padding: 8px 11px;
    min-height: 30px;
    selection-background-color: #F8C719;
    selection-color: #18181B;
}

QLineEdit:hover,
QComboBox:hover,
QDateEdit:hover,
QDateTimeEdit:hover,
QSpinBox:hover,
QDoubleSpinBox:hover,
QTextEdit:hover {
    border-color: #AEB3BC;
}

QLineEdit:focus,
QComboBox:focus,
QDateEdit:focus,
QDateTimeEdit:focus,
QSpinBox:focus,
QDoubleSpinBox:focus,
QTextEdit:focus {
    border: 2px solid #24262D;
}

QLineEdit:disabled,
QComboBox:disabled,
QDateEdit:disabled,
QDateTimeEdit:disabled,
QSpinBox:disabled,
QDoubleSpinBox:disabled,
QTextEdit:disabled {
    background-color: #ECEEF1;
    color: #8C919B;
    border-color: #D7DAE0;
}

QComboBox {
    padding-right: 32px;
}

/* IMPORTANTE: nao estilizar QComboBox::drop-down nem
   QDateEdit::drop-down. Ao estilizar ::drop-down, o Qt
   deixa de desenhar a seta nativa e o botao fica um
   retangulo cinza vazio (bug visto na Gestao de alunos).
   Sem regra para ::drop-down, o estilo Fusion desenha a
   seta normalmente. O mesmo vale para o botao do
   calendario do QDateEdit/QDateTimeEdit. */

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #18181B;
    border: 1px solid #D7DAE0;
    border-radius: 0px;
    padding: 0px;
    outline: none;
    selection-background-color: #F8C719;
    selection-color: #18181B;
}

/* O respiro fica nos itens, nao na lista: padding na
   QAbstractItemView deixava aparecer o fundo do frame
   do popup como uma borda escura e grossa em volta da
   lista (bug visto no Windows). Sem padding e sem
   border-radius na lista, o popup e um retangulo
   branco limpo com borda fina. */
QComboBox QAbstractItemView::item {
    min-height: 32px;
    padding: 8px 12px;
    border: none;
}

QComboBox QAbstractItemView::item:hover {
    background-color: #FFF4C2;
}

QComboBox QAbstractItemView::item:selected {
    background-color: #F8C719;
    color: #18181B;
}

/* =========================================================
   CALENDARIO (popup do QDateEdit / QDateTimeEdit)
   ========================================================= */

QCalendarWidget QWidget#qt_calendar_navigationbar {
    background-color: #F8C719;
}

QCalendarWidget QToolButton {
    background-color: transparent;
    color: #18181B;
    border: none;
    border-radius: 6px;
    min-height: 28px;
    padding: 4px 8px;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}

QCalendarWidget QToolButton:hover {
    background-color: #E5B710;
}

QCalendarWidget QToolButton:pressed {
    background-color: #D9A900;
}

QCalendarWidget QAbstractItemView {
    background-color: #FFFFFF;
    color: #18181B;
    outline: none;
    selection-background-color: #F8C719;
    selection-color: #18181B;
}

QCalendarWidget QAbstractItemView:disabled {
    color: #A0A4AC;
}

QCalendarWidget QAbstractItemView::item:hover {
    background-color: #FFF4C2;
}

/* Setas dos spinboxes: ao estilizar ::up-button /
   ::down-button, o Qt deixa de desenhar as setas
   nativas. Por isso as setas sao imagens explicitas
   (::up-arrow / ::down-arrow, em assets/). Sem a
   imagem, os botoes ficam dois retangulos cinzas
   vazios (bug visto na Gestao de planos). O campo
   em si tem borda e raio no bloco de campos acima;
   borda/raio no QSpinBox tambem apagam as setas
   nativas, por isso elas so existem como imagem. */
QAbstractSpinBox::up-button,
QAbstractSpinBox::down-button {
    width: 25px;
    background-color: #F5F6F8;
    border: none;
    border-left: 1px solid #E3E6EB;
}

QAbstractSpinBox::up-button:hover,
QAbstractSpinBox::down-button:hover {
    background-color: #E5E7EB;
}

QAbstractSpinBox::up-arrow {
    image: url("__URL_SETA_CIMA__");
    width: 12px;
    height: 8px;
}

QAbstractSpinBox::down-arrow {
    image: url("__URL_SETA_BAIXO__");
    width: 12px;
    height: 8px;
}


/* =========================================================
   BOTÕES
   ========================================================= */

QPushButton {
    background-color: #FFFFFF;
    color: #18181B;
    border: 1px solid #D7DAE0;
    border-radius: 9px;
    padding: 9px 15px;
    min-height: 29px;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #F3F4F6;
    border-color: #AEB3BC;
}

QPushButton:pressed {
    background-color: #E5E7EB;
}

QPushButton:disabled {
    background-color: #E9EBEE;
    color: #A0A4AC;
    border-color: #D7DAE0;
}

QPushButton#botaoPrimario {
    background-color: #18191E;
    color: #FFFFFF;
    border: 1px solid #18191E;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}

QPushButton#botaoPrimario:hover {
    background-color: #292B32;
}

QPushButton#botaoPrimario:pressed {
    background-color: #090A0C;
}

QPushButton#botaoPerigo {
    background-color: #D62F2F;
    color: #FFFFFF;
    border: 1px solid #BC2222;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}

QPushButton#botaoPerigo:hover {
    background-color: #E23C3C;
}

QPushButton#botaoSecundario {
    background-color: #FFF3B5;
    color: #18181B;
    border: 1px solid #E2BE24;
}


/* =========================================================
   CHECKBOXES
   ========================================================= */

QCheckBox {
    color: #18181B;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    background-color: #FFFFFF;
    border: 1px solid #AEB3BC;
    border-radius: 5px;
}

QCheckBox::indicator:hover {
    border-color: #18181B;
}

QCheckBox::indicator:checked {
    background-color: #18181B;
    border-color: #18181B;
}


/* =========================================================
   TABELAS
   ========================================================= */

QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #FAFAFB;
    color: #18181B;
    border: 1px solid #E3E6EB;
    border-radius: 9px;
    gridline-color: #E9EBEE;
    outline: none;
}

QTableWidget::item {
    padding: 8px;
    border-bottom: 1px solid #EEF0F2;
}

QTableWidget::item:hover {
    background-color: #FFF9DC;
}

QTableWidget::item:selected {
    background-color: #FFF0A3;
    color: #18181B;
}

QHeaderView::section {
    background-color: #F5F6F8;
    color: #344054;
    border: none;
    border-bottom: 1px solid #E3E6EB;
    border-right: 1px solid #E9EBEE;
    padding: 10px;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}

QTableCornerButton::section {
    background-color: #F5F6F8;
    border: none;
    border-bottom: 1px solid #E3E6EB;
}


/* =========================================================
   ABAS
   ========================================================= */

QTabWidget::pane {
    background-color: transparent;
    border: none;
}

QTabBar::tab {
    background-color: #ECEEF1;
    color: #525866;
    border: 1px solid #D7DAE0;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 10px 17px;
    min-width: 125px;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 500;
}

QTabBar::tab:hover {
    background-color: #E3E5E9;
}

QTabBar::tab:selected {
    background-color: #18191E;
    color: #F8C719;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}


/* =========================================================
   MENSAGENS E STATUS
   ========================================================= */

QLabel#mensagem,
QLabel#destaque {
    background-color: #FFF9DC;
    color: #3F3500;
    border: 1px solid #EFD45D;
    border-radius: 9px;
    padding: 10px 12px;
}

QLabel#statusPendente {
    background-color: #FFF3CD;
    color: #A16207;
    border-radius: 12px;
    padding: 5px 10px;
}

QLabel#statusAtrasado {
    background-color: #FEE2E2;
    color: #C81E1E;
    border-radius: 12px;
    padding: 5px 10px;
}

QLabel#statusPago {
    background-color: #DCFCE7;
    color: #15803D;
    border-radius: 12px;
    padding: 5px 10px;
}


/* =========================================================
   SCROLL
   ========================================================= */

QScrollArea {
    background-color: transparent;
    border: none;
}

QScrollArea > QWidget > QWidget {
    background-color: #F7F8FA;
}

QScrollBar:vertical {
    background-color: transparent;
    width: 11px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background-color: #C6CAD1;
    border-radius: 5px;
    min-height: 35px;
}

QScrollBar::handle:vertical:hover {
    background-color: #9BA1AB;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background-color: transparent;
    height: 11px;
    margin: 2px;
}

QScrollBar::handle:horizontal {
    background-color: #C6CAD1;
    border-radius: 5px;
    min-width: 35px;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0;
}


/* =========================================================
   SPLITTER E TOOLTIPS
   ========================================================= */

QSplitter::handle {
    background-color: #E3E6EB;
    height: 5px;
    width: 5px;
}

QSplitter::handle:hover {
    background-color: #F8C719;
}

QToolTip {
    background-color: #18191E;
    color: #FFFFFF;
    border: 1px solid #F8C719;
    padding: 6px;
}


/* =========================================================
   NOVO — DASHBOARD "VISÃO GERAL" (revisão do MVP 0.2)
   Acrescentado sem remover nenhum seletor acima: tudo o que
   já existia continua valendo; as regras abaixo só refinam
   os componentes novos do dashboard.
   ========================================================= */

/* Subtítulo dos cartões de gráfico ("Evolução nos últimos...") */
QLabel#subtituloGrafico {
    color: #667085;
    font-size: 9pt;
    padding-bottom: 6px;
}

/* Total no centro do donut de planos */
QLabel#totalDonut {
    background-color: transparent;
    color: #15171C;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
    font-size: 20pt;
    qproperty-alignment: AlignCenter;
}

/* Legenda lateral do donut */
QLabel#legendaCor {
    background-color: #E3E6EB;
    border-radius: 6px;
    min-width: 12px;
    min-height: 12px;
    max-width: 12px;
    max-height: 12px;
}

QLabel#legendaNome {
    color: #344054;
    font-size: 10pt;
}

QLabel#legendaQuantidade {
    color: #18181B;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
    font-size: 10pt;
}

/* Variação neutra dos KPI cards ("sem base anterior", "0%") */
QLabel#variacaoNeutra {
    color: #667085;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
    font-size: 9pt;
}

/* Ícone do KPI conforme o destaque do cartão.
   A cor de fundo vem da propriedade dinâmica "destaque"
   definida em CartaoIndicador. */
QFrame#cartaoIndicador[destaque="padrao"] QLabel#iconeIndicador {
    background-color: #FFF4C2;
    color: #C78F00;
}

QFrame#cartaoIndicador[destaque="sucesso"] QLabel#iconeIndicador {
    background-color: #DCFCE7;
    color: #15803D;
}

QFrame#cartaoIndicador[destaque="perigo"] QLabel#iconeIndicador {
    background-color: #FEE2E2;
    color: #C81E1E;
}

QFrame#cartaoIndicador[destaque="aviso"] QLabel#iconeIndicador {
    background-color: #FFEDD5;
    color: #C2410C;
}

QFrame#cartaoIndicador[destaque="destaque"] QLabel#iconeIndicador {
    background-color: #DBEAFE;
    color: #1D4ED8;
}

QFrame#cartaoIndicador[destaque="neutro"] QLabel#iconeIndicador {
    background-color: #E5E7EB;
    color: #525866;
}

/* Cartão de gráfico: leve destaque ao passar o mouse */
QFrame#cartaoGrafico:hover {
    border-color: #C7CBD2;
}

QChartView {
    background-color: transparent;
    border: none;
}

/* =========================================================
   SELETORES MODERNOS (mês, filtros) E CAMPO DE BUSCA
   ========================================================= */

QLineEdit#campoBusca {
    padding-left: 12px;
    border-radius: 10px;
    min-height: 34px;
}

QComboBox#seletorMes {
    min-height: 34px;
    border-radius: 10px;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
    padding-left: 12px;
}

/* Popup do combo: sem cantos arredondados nem padding na
   lista (ver regra acima) — o respiro fica nos itens. */
QComboBox QAbstractItemView::item {
    min-height: 32px;
    padding: 8px 12px;
}

QComboBox QAbstractItemView::item:hover {
    background-color: #FFF4C2;
}

/* QDateEdit segue o mesmo padrão dos combos */
QDateEdit,
QDateTimeEdit {
    border-radius: 10px;
    min-height: 34px;
}

/* =========================================================
   BOTÕES — estados que faltavam
   ========================================================= */

QPushButton#botaoPrimario:disabled {
    background-color: #E5E7EB;
    color: #9CA3AF;
    border-color: #D1D5DB;
}

QPushButton#botaoSecundario:hover {
    background-color: #FFEC8A;
    border-color: #C9A900;
}

QPushButton#botaoSecundario:pressed {
    background-color: #F5D90A;
}

QPushButton#botaoSecundario:disabled {
    background-color: #E9EBEE;
    color: #A0A4AC;
    border-color: #D7DAE0;
}

QPushButton#botaoPerigo:pressed {
    background-color: #A91F1F;
}

QPushButton#botaoPerigo:disabled {
    background-color: #E5E7EB;
    color: #9CA3AF;
    border-color: #D1D5DB;
}

/* Botão fantasma ("Ver todos →"): só texto, sem fundo */
QPushButton#botaoFantasma {
    background-color: transparent;
    color: #2563EB;
    border: none;
    border-radius: 8px;
    padding: 6px 10px;
    min-height: 24px;
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
}

QPushButton#botaoFantasma:hover {
    background-color: #EFF6FF;
    border-color: transparent;
}

QPushButton#botaoFantasma:pressed {
    background-color: #DBEAFE;
}

QPushButton#botaoFantasma:disabled {
    background-color: transparent;
    color: #A0A4AC;
    border-color: transparent;
}

/* =========================================================
   TABELAS — cabeçalho limpo e pills de status
   ========================================================= */

QHeaderView::section {
    font-size: 9pt;
    text-transform: uppercase;
    letter-spacing: 0.4px;
}

QLabel#statusPendente,
QLabel#statusAtrasado,
QLabel#statusPago {
    font-family: "Google Sans", "Segoe UI", sans-serif;
    font-weight: 700;
    font-size: 9pt;
    min-width: 78px;
    padding: 5px 12px;
    qproperty-alignment: AlignCenter;
}

/* =========================================================
   SCROLLBAR FINA
   ========================================================= */

QScrollBar:vertical {
    width: 8px;
}

QScrollBar::handle:vertical {
    border-radius: 4px;
}

QScrollBar:horizontal {
    height: 8px;
}

QScrollBar::handle:horizontal {
    border-radius: 4px;
}
""".replace(
    "__URL_SETA_CIMA__", _URL_SETA_CIMA
).replace(
    "__URL_SETA_BAIXO__", _URL_SETA_BAIXO
)
