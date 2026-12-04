import html
import sqlite3
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from PySide6.QtGui import QFont, QFontDatabase, QPageSize, QPdfWriter, QTextDocument
from PySide6.QtCore import QMarginsF
from PySide6.QtWidgets import QApplication

from strongfit import repositorio_financeiro as repo


PASTA_PROJETO = Path(__file__).resolve().parent.parent
PASTA_ASSETS = PASTA_PROJETO / "assets"
CAMINHO_LOGO = PASTA_ASSETS / "logo_strongfit.png"

_APLICACAO_CRIADA = None


def _garantir_aplicacao():
    """Garante uma QApplication para o QPdfWriter.

    Dentro do app ja existe uma. Fora dele (testes,
    scripts), uma e criada em silencio e guardada no
    modulo para nao ser coletada antes da hora.
    """
    global _APLICACAO_CRIADA

    if QApplication.instance() is not None:
        return

    _APLICACAO_CRIADA = QApplication([])


def pasta_padrao_recibos(conexao=None):
    """Pasta ``recibos/`` ao lado do banco de dados.

    O caminho do banco vem do proprio ``PRAGMA
    database_list`` da conexao. Se nao for possivel
    descobrir, usa a raiz do projeto.
    """
    if conexao is not None:
        try:
            linha = conexao.execute(
                "PRAGMA database_list"
            ).fetchone()

            if linha is not None:
                caminho_banco = linha[2]

                if caminho_banco:
                    return (
                        Path(caminho_banco).parent
                        / "recibos"
                    )
        except sqlite3.Error:
            pass

    return PASTA_PROJETO / "recibos"


def nome_arquivo_recibo(pagamento_id):
    """Nome padrao do arquivo: recibo_0001.pdf."""
    return f"recibo_{int(pagamento_id):04d}.pdf"


# --- Valor por extenso (pt-BR, ate R$ 999.999,99) ---

_UNIDADES = (
    "zero", "um", "dois", "três", "quatro",
    "cinco", "seis", "sete", "oito", "nove",
    "dez", "onze", "doze", "treze", "quatorze",
    "quinze", "dezesseis", "dezessete", "dezoito",
    "dezenove",
)

_DEZENAS = (
    "", "", "vinte", "trinta", "quarenta",
    "cinquenta", "sessenta", "setenta", "oitenta",
    "noventa",
)

_CENTENAS = (
    "", "cento", "duzentos", "trezentos",
    "quatrocentos", "quinhentos", "seiscentos",
    "setecentos", "oitocentos", "novecentos",
)


def _extenso_ate_999(numero):
    """Extenso de um numero de 0 a 999 ('' se for 0)."""
    if numero == 0:
        return ""

    if numero == 100:
        return "cem"

    partes = []
    centena, resto = divmod(numero, 100)

    if centena:
        partes.append(_CENTENAS[centena])

    if resto:
        if resto < 20:
            partes.append(_UNIDADES[resto])
        else:
            dezena, unidade = divmod(resto, 10)
            texto = _DEZENAS[dezena]

            if unidade:
                texto += f" e {_UNIDADES[unidade]}"

            partes.append(texto)

    return " e ".join(partes)


def _extenso_inteiro(numero):
    """Extenso de um inteiro de 0 a 999.999."""
    if numero == 0:
        return "zero"

    milhares, resto = divmod(numero, 1000)
    partes = []

    if milhares:
        if milhares == 1:
            partes.append("mil")
        else:
            partes.append(
                _extenso_ate_999(milhares) + " mil"
            )

    if resto:
        texto = _extenso_ate_999(resto)

        if milhares and resto <= 100:
            partes.append("e " + texto)
        else:
            partes.append(texto)

    return " ".join(partes)


def valor_por_extenso(valor):
    """Valor em reais por extenso.

    Ex.: 270.00 -> "duzentos e setenta reais";
    1.01 -> "um real e um centavo".
    """
    numero = Decimal(str(valor)).quantize(
        Decimal("0.01")
    )

    reais = int(numero)
    centavos = int((numero - reais) * 100)

    if reais == 0 and centavos == 0:
        return "zero reais"

    partes = []

    if reais:
        partes.append(
            _extenso_inteiro(reais)
            + (" real" if reais == 1 else " reais")
        )

    if centavos:
        partes.append(
            _extenso_inteiro(centavos)
            + (
                " centavo"
                if centavos == 1
                else " centavos"
            )
        )

    return " e ".join(partes)


# --- Formatacao dos dados do recibo ---


def formatar_moeda(valor):
    """Ex.: 270 -> "R$ 270,00"."""
    numero = float(valor)

    formatado = (
        f"{numero:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )

    return f"R$ {formatado}"


def formatar_data_hora(valor):
    """ISO "2026-12-04 10:30:00" -> "04/12/2026 10:30"."""
    if not valor:
        return ""

    texto = str(valor)
    data, _, hora = texto.partition(" ")
    partes = data.split("-")

    if len(partes) == 3:
        data = "/".join(reversed(partes))

    return f"{data} {hora[:5]}".strip()


def formatar_competencia(competencia):
    """Competencia "2027-02" -> "02/2027"."""
    if not competencia:
        return ""

    partes = str(competencia).split("-")

    if len(partes) == 2:
        return f"{partes[1]}/{partes[0]}"

    return str(competencia)


def formatar_cpf(cpf):
    """CPF "06263206314" -> "062.632.063-14"."""
    if not cpf:
        return ""

    digitos = "".join(
        caractere
        for caractere in str(cpf)
        if caractere.isdigit()
    )

    if len(digitos) != 11:
        return str(cpf)

    return (
        f"{digitos[:3]}.{digitos[3:6]}"
        f".{digitos[6:9]}-{digitos[9:]}"
    )


def _montar_html(pagamento, emitido_em):
    """Monta o HTML do recibo com os dados do pagamento."""
    numero = int(pagamento["id"])
    aluno = html.escape(str(pagamento["aluno"]))
    cpf = formatar_cpf(pagamento["cpf"])
    plano = html.escape(str(pagamento["plano"]))
    competencia = formatar_competencia(
        pagamento["competencia"]
    )
    data_pagamento = formatar_data_hora(
        pagamento["data_pagamento"]
    )
    forma = str(
        pagamento["forma_pagamento"]
    ).title()
    observacao = (pagamento["observacao"] or "").strip()
    valor = formatar_moeda(pagamento["valor"])
    extenso = valor_por_extenso(pagamento["valor"])
    emitido = emitido_em.strftime("%d/%m/%Y %H:%M")

    if CAMINHO_LOGO.is_file():
        caminho_logo = str(CAMINHO_LOGO).replace(
            "\\", "/"
        )
        logo = (
            f'<img src="{caminho_logo}" '
            'width="110" style="vertical-align: '
            'middle;">'
        )
    else:
        logo = ""

    linhas_observacao = ""

    if observacao:
        linhas_observacao = f"""
            <tr>
                <td><b>Observação</b></td>
                <td>{html.escape(observacao)}</td>
            </tr>
        """

    return f"""<!DOCTYPE html>
<html>
<body style="font-family: 'Google Sans', sans-serif;
             font-size: 12pt; color: #18181B;">
<div style="background-color: #F8C719; padding: 16px 20px;
            border-radius: 8px;">
  {logo}
  <span style="font-size: 20pt; font-weight: bold;">
    StrongFit Academia
  </span>
</div>

<h1 style="font-size: 18pt; margin-top: 28px;
           margin-bottom: 2px;">
  Recibo de Pagamento
</h1>
<p style="color: #525866; margin-top: 0;">
  Recibo n&ordm; {numero:04d}
</p>

<p style="line-height: 1.6;">
  Recebemos de <b>{aluno}</b>{f", CPF {cpf}," if cpf else ""} a
  import&acirc;ncia de <b>{valor}</b> ({extenso}), referente &agrave;
  mensalidade do plano <b>{plano}</b>, compet&ecirc;ncia
  <b>{competencia}</b>, paga em {data_pagamento} via
  <b>{html.escape(forma)}</b>.
</p>

<table style="width: 100%; border-collapse: collapse;
              margin-top: 20px;" cellpadding="8">
  <tr style="background-color: #F5F6F8;">
    <td style="width: 32%;"><b>Aluno</b></td>
    <td>{aluno}</td>
  </tr>
  <tr>
    <td><b>CPF</b></td>
    <td>{cpf or "&mdash;"}</td>
  </tr>
  <tr style="background-color: #F5F6F8;">
    <td><b>Plano</b></td>
    <td>{plano}</td>
  </tr>
  <tr>
    <td><b>Compet&ecirc;ncia</b></td>
    <td>{competencia}</td>
  </tr>
  <tr style="background-color: #F5F6F8;">
    <td><b>Data do pagamento</b></td>
    <td>{data_pagamento}</td>
  </tr>
  <tr>
    <td><b>Forma de pagamento</b></td>
    <td>{html.escape(forma)}</td>
  </tr>
  {linhas_observacao}
  <tr style="background-color: #FFF4C2;">
    <td><b>Valor pago</b></td>
    <td><b>{valor}</b></td>
  </tr>
</table>

<div style="margin-top: 70px; text-align: center;">
  <p style="margin-bottom: 2px;">
    ________________________________________
  </p>
  <p style="margin-top: 0;">StrongFit Academia</p>
</div>

<p style="color: #525866; font-size: 10pt;
          margin-top: 40px;">
  Emitido em {emitido}. Este recibo &eacute; o
  comprovante do pagamento registrado no sistema.
</p>
</body>
</html>
"""


def gerar_recibo_pdf(
    conexao,
    pagamento_id,
    caminho_destino=None,
):
    """Gera o recibo em PDF de um pagamento.

    ``pagamento_id`` e o id do pagamento (o numero do
    recibo). Sem ``caminho_destino``, salva em
    ``recibos/recibo_XXXX.pdf`` ao lado do banco.

    Retorna o ``Path`` do arquivo gerado. Levanta
    ``ValueError`` se o pagamento nao existir.
    """
    pagamento = repo.obter_pagamento(
        conexao,
        pagamento_id,
    )

    if pagamento is None:
        raise ValueError(
            "Pagamento não encontrado "
            f"(id {pagamento_id})."
        )

    if caminho_destino is not None:
        destino = Path(caminho_destino)

        if destino.suffix.lower() != ".pdf":
            destino = destino.with_suffix(".pdf")
    else:
        pasta = pasta_padrao_recibos(conexao)
        destino = (
            pasta / nome_arquivo_recibo(pagamento_id)
        )

    destino.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    _garantir_aplicacao()

    numero = int(pagamento["id"])
    emitido_em = datetime.now()

    escritor = QPdfWriter(str(destino))
    escritor.setPageSize(
        QPageSize(QPageSize.PageSizeId.A4)
    )
    escritor.setPageMargins(
        QMarginsF(18, 18, 18, 18)
    )
    escritor.setTitle(
        f"Recibo de Pagamento nº {numero:04d} "
        "- StrongFit Academia"
    )
    escritor.setCreator("StrongFit Academia")

    documento = QTextDocument()

    if "Google Sans" in QFontDatabase.families():
        documento.setDefaultFont(
            QFont("Google Sans", 11)
        )

    documento.setHtml(
        _montar_html(pagamento, emitido_em)
    )
    documento.print_(escritor)

    return destino
