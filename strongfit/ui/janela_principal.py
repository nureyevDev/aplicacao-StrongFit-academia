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

