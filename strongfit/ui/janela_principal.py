from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from strongfit.recursos import caminho_logo
from strongfit.ui.pagina_alunos import PaginaAlunos
from strongfit.ui.pagina_inicio import PaginaInicio
from strongfit.ui.pagina_planos import PaginaPlanos
from strongfit.ui.pagina_matriculas import PaginaMatriculas
from strongfit.ui.pagina_pagamentos import PaginaPagamentos
from strongfit.ui.pagina_congelamentos import PaginaCongelamentos
from strongfit.ui.pagina_relatorios import PaginaRelatorios
from strongfit.ui.pagina_usuarios import PaginaUsuarios
from strongfit.ui.janela_alterar_senha import JanelaAlterarSenha



class JanelaPrincipal(QMainWindow):
    logout_solicitado = Signal()
    def __init__(self, conexao, usuario,):
        super().__init__()

        self.conexao = conexao
        self.usuario = usuario

        self.setWindowTitle(
            f"StrongFit Academia | "
            f"{self.usuario['nome']}"
        )
        
        self.setWindowIcon(
            QIcon(caminho_logo())
        )
        
        self.resize(1440, 850)
        self.setMinimumSize(1050, 650)

        self.montar_interface()
        self.aplicar_estilo()

        self.abrir_pagina(0)

    def montar_interface(self):
        central = QWidget()

        layout_principal = QHBoxLayout(central)
        layout_principal.setContentsMargins(0, 0, 0, 0)
        layout_principal.setSpacing(0)

        layout_principal.addWidget(
            self.criar_barra_lateral()
        )

        self.paginas = QStackedWidget()

        self.pagina_inicio = PaginaInicio(
            self.conexao
        )

        self.pagina_alunos = PaginaAlunos(
            self.conexao
        )

        self.pagina_planos = PaginaPlanos(
            self.conexao
        )

        
        self.pagina_matriculas = PaginaMatriculas(
            self.conexao
        )
        
        self.pagina_pagamentos = PaginaPagamentos(
            self.conexao
        )
        
        self.pagina_congelamentos = (
            PaginaCongelamentos(
                self.conexao
            )
        )
        
        self.pagina_relatorios = PaginaRelatorios(
            self.conexao
        )
        
        
        self.pagina_usuarios = PaginaUsuarios(
            self.conexao,
            self.usuario,
        )

        self.paginas.addWidget(
            self.pagina_inicio
        )

        self.paginas.addWidget(
            self.pagina_alunos
        )

        self.paginas.addWidget(
            self.pagina_planos
        )

        self.paginas.addWidget(
            self.pagina_matriculas
        )

        self.paginas.addWidget(
            self.pagina_pagamentos
        )
        
        self.paginas.addWidget(
            self.pagina_congelamentos
        )

        self.paginas.addWidget(
            self.pagina_relatorios
        )
        
        self.paginas.addWidget(
            self.pagina_usuarios
        )
        
        layout_principal.addWidget(
            self.paginas,
            1,
        )

        self.setCentralWidget(central)

    def criar_barra_lateral(self):
        barra = QFrame()
        barra.setObjectName("barraLateral")
        barra.setFixedWidth(230)

        layout = QVBoxLayout(barra)
        layout.setContentsMargins(
            16,
            22,
            16,
            22,
        )
        layout.setSpacing(8)

        logo = QLabel()
        logo.setObjectName("logoLateral")
        logo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        pixmap_logo = QPixmap(
            caminho_logo()
        )

        if not pixmap_logo.isNull():
            logo.setPixmap(
                pixmap_logo.scaled(
                    195,
                    82,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        else:
            logo.setText("StrongFit")

        descricao = QLabel(
            "Gestão da academia"
        )
        descricao.setObjectName(
            "descricaoSistema"
        )
        descricao.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(logo)
        layout.addWidget(descricao)
        layout.addSpacing(24)

        self.grupo_menu = QButtonGroup(self)
        self.grupo_menu.setExclusive(True)
        self.botoes_menu = []

        itens = [
            (
                "Visão geral",
                0,
                {
                    "recepcao",
                    "gerente",
                    "proprietario",
                },
            ),
            (
                "Alunos",
                1,
                {
                    "recepcao",
                    "gerente",
                    "proprietario",
                },
            ),
            (
                "Planos",
                2,
                {
                    "gerente",
                    "proprietario",
                },
            ),
            (
                "Matrículas",
                3,
                {
                    "recepcao",
                    "gerente",
                    "proprietario",
                },
            ),
            (
                "Pagamentos",
                4,
                {
                    "recepcao",
                    "gerente",
                    "proprietario",
                },
            ),
            (
                "Congelamentos",
                5,
                {
                    "gerente",
                    "proprietario",
                },
            ),
            (
                "Relatórios",
                6,
                {
                    "gerente",
                    "proprietario",
                },
            ),
           
            (
                "Usuários",
                7,
                {
                    "proprietario",
                },
            ),
            
        ]

        for texto, indice, perfis in itens:
            botao = QPushButton(texto)
            permitido = (
                self.usuario["perfil"]
                in perfis
            )

            botao.setEnabled(
                permitido
            )

            if not permitido:
                botao.setToolTip(
                    "Seu perfil não possui "
                    "permissão para este módulo."
                )
            botao.setCheckable(True)
            botao.setProperty("menu", True)

            botao.clicked.connect(
                lambda marcado=False, pagina=indice:
                self.abrir_pagina(pagina)
            )

            self.grupo_menu.addButton(
                botao,
                indice,
            )
            self.botoes_menu.append(botao)
            layout.addWidget(botao)

        self.botoes_menu[0].setChecked(True)
        
        usuario = QLabel(
            (
                f"{self.usuario['nome']}\n"
                f"{self.nome_perfil()}"
            )
        )
        usuario.setObjectName(
            "usuarioLogado"
        )
        usuario.setWordWrap(True)

        self.botao_minha_senha = QPushButton(
            "Alterar minha senha"
        )
        self.botao_minha_senha.setObjectName(
            "botaoMinhaSenha"
        )
        self.botao_minha_senha.clicked.connect(
            self.abrir_alteracao_senha
        )

        self.botao_sair = QPushButton(
            "Sair"
        )
        self.botao_sair.setObjectName(
            "botaoSair"
        )
        self.botao_sair.clicked.connect(
            self.solicitar_logout
        )

        layout.addStretch()
        layout.addWidget(usuario)
        layout.addWidget(
            self.botao_minha_senha
        )
        layout.addWidget(
            self.botao_sair
        )

        layout.addStretch()

        versao = QLabel("MVP 0.2")
        versao.setObjectName("versao")
        versao.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(versao)

        return barra

    def abrir_pagina(self, indice):
        print(
            "Índice solicitado:",
            indice,
            "| páginas disponíveis:",
            self.paginas.count(),
        )

        if indice < 0 or indice >= self.paginas.count():
            self.statusBar().showMessage(
                "Este módulo será implementado "
                "nas próximas etapas.",
                5000,
            )

            indice_atual = (
                self.paginas.currentIndex()
            )

            if (
                0
                <= indice_atual
                < len(self.botoes_menu)
            ):
                self.botoes_menu[
                    indice_atual
                ].setChecked(True)

            elif indice == 3:
                self.pagina_matriculas.atualizar_tudo()
                
            elif indice == 4:
                self.pagina_pagamentos.atualizar_tudo()
                
            elif indice == 5:
                self.pagina_congelamentos.atualizar_tudo()
            
            elif indice == 6:
                self.pagina_relatorios.atualizar_aba_atual()
                
            elif indice == 7:
                self.pagina_usuarios.atualizar_tabela()
                
                
        self.paginas.setCurrentIndex(indice)

        if indice == 0:
            self.pagina_inicio.atualizar()

        elif indice == 1:
            self.pagina_alunos.atualizar_tabela()

        elif indice == 2:
            self.pagina_planos.atualizar_tabela()
            
    def nome_perfil(self):
        nomes = {
            "recepcao": "Recepção",
            "gerente": "Gerente",
            "proprietario": "Proprietário",
        }

        return nomes.get(
            self.usuario["perfil"],
            self.usuario["perfil"].title(),
        )

    def abrir_alteracao_senha(self):
        janela = JanelaAlterarSenha(
            self.conexao,
            self.usuario,
            self,
        )

        janela.senha_alterada.connect(
            self.logout_apos_troca_senha
        )
        

        janela.exec()

    def solicitar_logout(self):
        resposta = QMessageBox.question(
            self,
            "Encerrar sessão",
            (
                "Deseja sair da conta atual "
                "e voltar para a tela de login?"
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

        self.logout_solicitado.emit()
        self.close()
        
    def logout_apos_troca_senha(self):
        self.logout_solicitado.emit()
        self.close()

    def aplicar_estilo(self):
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #f5f6f8;
            }

            QWidget {
                color: #18181b;
                font-family: "Segoe UI";
                font-size: 10pt;
            }

            /* Barra lateral amarela com texto e ícones em preto */
            QFrame#barraLateral {
                background-color: #f5c418;
                border: none;
                border-right: 1px solid #e2b108;
            }

            QLabel#nomeSistema {
                color: #111111;
                font-family: "Segoe UI Semibold";
                font-size: 22pt;
            }

            QLabel#descricaoSistema,
            QLabel#versao {
                color: #27272a;
            }

            QPushButton[menu="true"] {
                background-color: transparent;
                color: #18181b;
                border: none;
                border-radius: 8px;
                padding: 11px 14px;
                text-align: left;
                font-family: "Segoe UI Medium";
            }

            QPushButton[menu="true"]:hover {
                background-color: rgba(17, 17, 17, 0.08);
                color: #111111;
            }

            QPushButton[menu="true"]:checked {
                background-color: #18181b;
                color: #f5c418;
                font-family: "Segoe UI Semibold";
            }

            QPushButton[menu="true"]:disabled {
                color: rgba(24, 24, 27, 0.45);
                background-color: transparent;
                border: none;
            }

            QLabel#usuarioLogado {
                background-color: #18181b;
                color: #ffffff;
                border-radius: 8px;
                padding: 10px;
                font-family: "Segoe UI Semibold";
            }

            QPushButton#botaoMinhaSenha {
                background-color: #fff3b0;
                color: #18181b;
                border: 1px solid #18181b;
                border-radius: 8px;
                padding: 8px 14px;
                min-height: 27px;
                font-family: "Segoe UI Semibold";
            }

            QPushButton#botaoMinhaSenha:hover {
                background-color: #ffe875;
            }

            QPushButton#botaoPerigo,
            QPushButton#botaoSair {
                background-color: #c62828;
                color: #ffffff;
                border: 1px solid #a31d1d;
                border-radius: 8px;
                padding: 8px 14px;
                min-height: 27px;
                font-family: "Segoe UI Semibold";
            }

            QPushButton#botaoPerigo:hover,
            QPushButton#botaoSair:hover {
                background-color: #d32f2f;
            }

            QPushButton#botaoPerigo:pressed,
            QPushButton#botaoSair:pressed {
                background-color: #8e1818;
            }

            /* Títulos e textos da área principal clean */
            QLabel#tituloPagina {
                color: #111111;
                font-family: "Segoe UI Semibold";
                font-size: 22pt;
            }

            QLabel#subtituloPagina,
            QLabel#rotuloIndicador {
                color: #52525b;
                font-size: 10pt;
            }

            QLabel#tituloSecao {
                color: #18181b;
                font-family: "Segoe UI Semibold";
                font-size: 12pt;
            }

            QLabel#textoAuxiliar {
                color: #52525b;
                font-size: 9pt;
                padding: 6px;
            }

            QLabel#destaque,
            QLabel#mensagem {
                background-color: #fffbeb;
                color: #18181b;
                border: 1px solid #f3d049;
                border-radius: 8px;
                padding: 9px 12px;
                font-family: "Segoe UI Medium";
            }

            /* Cartões e indicadores */
            QFrame#cartao,
            QFrame#cartaoIndicador {
                background-color: #ffffff;
                border: 1px solid #e4e4e7;
                border-radius: 10px;
                padding: 12px;
            }

            QFrame#cartaoIndicador {
                padding: 6px 12px;
            }

            QFrame#cartaoIndicador:hover {
                border-color: #eab308;
            }

            QFrame#cartaoIndicador[destaque="sucesso"] {
                border-left: 5px solid #18181b;
            }

            QFrame#cartaoIndicador[destaque="aviso"] {
                border-left: 5px solid #eab308;
            }

            QFrame#cartaoIndicador[destaque="destaque"] {
                border-left: 5px solid #2563eb;
            }

            QFrame#cartaoIndicador[destaque="perigo"] {
                border-left: 5px solid #c62828;
            }

            QFrame#cartaoIndicador[destaque="neutro"] {
                border-left: 5px solid #71717a;
            }

            QLabel#valorIndicador {
                color: #111111;
                font-family: "Segoe UI Semibold";
                font-size: 24pt;
            }

            /* Campos de formulário */
            QLineEdit,
            QComboBox,
            QDateEdit,
            QDateTimeEdit,
            QSpinBox,
            QDoubleSpinBox,
            QTextEdit {
                background-color: #ffffff;
                color: #18181b;
                border: 1px solid #d4d4d8;
                border-radius: 8px;
                padding: 7px 10px;
                min-height: 28px;
            }

            QLineEdit:focus,
            QComboBox:focus,
            QDateEdit:focus,
            QDateTimeEdit:focus,
            QSpinBox:focus,
            QDoubleSpinBox:focus,
            QTextEdit:focus {
                border: 2px solid #18181b;
            }
            
            QLineEdit:disabled,
            QComboBox:disabled,
            QDateEdit:disabled,
            QDateTimeEdit:disabled,
            QSpinBox:disabled,
            QDoubleSpinBox:disabled,
            QTextEdit:disabled {
                background-color: #eeeeef;
                color: #71717a;
                border-color: #d4d4d8;
            }

            /* Botões padrão e primário */
            QPushButton {
                background-color: #f4f4f5;
                color: #18181b;
                border: 1px solid #d4d4d8;
                border-radius: 8px;
                padding: 8px 14px;
                min-height: 27px;
                font-family: "Segoe UI Medium";
            }

            QPushButton:hover {
                background-color: #e4e4e7;
                border-color: #a1a1aa;
            }
            
            QPushButton:disabled {
                background-color: #e4e4e7;
                color: #a1a1aa;
                border-color: #d4d4d8;
            }

            QPushButton#botaoPrimario {
                background-color: #18181b;
                color: #ffffff;
                border: 1px solid #18181b;
                font-family: "Segoe UI Semibold";
            }

            QPushButton#botaoPrimario:hover {
                background-color: #27272a;
            }

            QPushButton#botaoPrimario:pressed {
                background-color: #09090b;
            }

            /* Tabelas e cabeçalhos */
            QTableWidget {
                background-color: #ffffff;
                alternate-background-color: #fafafa;
                color: #18181b;
                gridline-color: #e4e4e7;
                border: 1px solid #e4e4e7;
                border-radius: 8px;
            }

            QTableWidget::item {
                padding: 7px;
            }

            QTableWidget::item:selected {
                background-color: #fef08a;
                color: #111111;
            }

            QHeaderView::section {
                background-color: #18181b;
                color: #ffffff;
                border: none;
                border-right: 1px solid #27272a;
                padding: 9px;
                font-family: "Segoe UI Semibold";
            }

            /* Abas */
            QTabWidget::pane {
                background-color: transparent;
                border: none;
            }

            QTabBar::tab {
                background-color: #e4e4e7;
                color: #27272a;
                border: 1px solid #d4d4d8;
                border-bottom: none;
                border-top-left-radius: 7px;
                border-top-right-radius: 7px;
                padding: 9px 16px;
                min-width: 130px;
                font-family: "Segoe UI Medium";
            }

            QTabBar::tab:selected {
                background-color: #18181b;
                color: #f5c418;
                font-family: "Segoe UI Semibold";
            }

            /* Checkboxes */
            QCheckBox {
                color: #18181b;
                spacing: 8px;
            }

            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 1px solid #a1a1aa;
                border-radius: 4px;
                background-color: #ffffff;
            }

            QCheckBox::indicator:checked {
                background-color: #18181b;
                border-color: #18181b;
            }

            /* Áreas de rolagem e splitter */
            QScrollArea#areaPaginaAlunos,
            QScrollArea#areaDashboard {
                background-color: transparent;
                border: none;
            }

            QScrollArea#areaPaginaAlunos > QWidget > QWidget,
            QScrollArea#areaDashboard > QWidget > QWidget {
                background-color: #f5f6f8;
            }

            QWidget#conteudoPaginaAlunos,
            QWidget#areaSuperiorAlunos,
            QWidget#conteudoDashboard {
                background-color: transparent;
            }

            QSplitter::handle {
                background-color: #e4e4e7;
                height: 5px;
            }

            QSplitter::handle:hover {
                background-color: #eab308;
            }

            QScrollBar:vertical {
                background-color: #f4f4f5;
                width: 12px;
                margin: 0;
            }

            QScrollBar::handle:vertical {
                background-color: #c4c4cc;
                border-radius: 6px;
                min-height: 35px;
            }

            QScrollBar::handle:vertical:hover {
                background-color: #a1a1aa;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
            }
            
            QLabel#logoLateral {
                background-color: transparent;
                border: none;
                padding: 2px;
            }

            QLabel#descricaoSistema {
                color: #27272a;
                font-family: "Segoe UI Medium";
                font-size: 9pt;
                padding-bottom: 8px;
            }
            """
        )