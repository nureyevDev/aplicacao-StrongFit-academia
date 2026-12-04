from PySide6.QtWidgets import (
    QAbstractItemView,
    QAbstractSpinBox,
    QCalendarWidget,
    QComboBox,
    QDateEdit,
    QFrame,
    QListView,
)


def configurar_combo(combo):
    """Aplica o padrao visual a um QComboBox.

    Nao muda itens, dados, sinais nem layout: so o
    comportamento visual do popup.
    """
    if combo is None:
        return None

    combo.setMaxVisibleItems(12)
    combo.setSizeAdjustPolicy(
        QComboBox.SizeAdjustPolicy
        .AdjustToContentsOnFirstShow
    )

    vista = combo.view()

    if vista is None:
        return combo

    vista.setVerticalScrollMode(
        QAbstractItemView.ScrollMode.ScrollPerPixel
    )
    vista.setHorizontalScrollMode(
        QAbstractItemView.ScrollMode.ScrollPerPixel
    )

    if isinstance(vista, QListView):
        vista.setUniformItemSizes(True)

    vista.setFrameShape(QFrame.Shape.NoFrame)

    # Janela do popup: o QFrame que envolve a lista.
    # Sem frame e com fundo branco, para o anel em volta
    # da lista nao herdar nenhuma cor escura do sistema.
    # (Nao adianta setPalette: ao mostrar a janela o Qt
    # reaplica a paleta da aplicacao e o branco some.
    # O stylesheet proprio do widget sobrevive.)
    janela = vista.window()

    if (
        janela is not None
        and janela is not combo
        and isinstance(janela, QFrame)
    ):
        janela.setFrameShape(QFrame.Shape.NoFrame)
        janela.setStyleSheet(
            "background-color: #FFFFFF;"
            " border: none;"
        )
        janela.setAutoFillBackground(True)

    return combo


def configurar_data_edit(edit):
    """Aplica o padrao visual a um QDateEdit.

    Garante o popup de calendario e deixa o calendario
    limpo: sem coluna de numero da semana e com os dias
    da semana em letra unica (S T Q Q S S D).
    Nao muda formato de exibicao, data nem sinais.
    """
    if edit is None:
        return None

    edit.setCalendarPopup(True)

    calendario = edit.calendarWidget()

    if calendario is None:
        return edit

    calendario.setVerticalHeaderFormat(
        QCalendarWidget.VerticalHeaderFormat
        .NoVerticalHeader
    )
    calendario.setHorizontalHeaderFormat(
        QCalendarWidget.HorizontalHeaderFormat
        .SingleLetterDayNames
    )

    return edit


def configurar_spinbox(spinbox):
    """Aplica o padrao visual a um QSpinBox/QDoubleSpinBox.

    Garante explicitamente os botoes com as setas
    nativas de aumentar/diminuir (▲▼). O tema
    (tema.py) nao estiliza mais
    ``QAbstractSpinBox::up-button`` / ``::down-button``,
    porque ao estilizar esses subcontroles o Qt deixa
    de desenhar as setas nativas e os botoes ficam dois
    retangulos cinzas vazios (bug visto na Gestao de
    planos, nos campos Duracao e Valor). Nao muda
    range, passo, prefixo, sufixo, valor nem sinais.
    """
    if spinbox is None:
        return None

    spinbox.setButtonSymbols(
        QAbstractSpinBox.ButtonSymbols.UpDownArrows
    )

    return spinbox
