import csv
import re
import unicodedata
from datetime import datetime
from pathlib import Path

from strongfit import servicos_alunos
from strongfit.erros import RegraNegocioErro


COLUNAS = {
    "nome": "nome",
    "cpf": "cpf",
    "data_nascimento": "data_nascimento",
    "data_de_nascimento": "data_nascimento",
    "nascimento": "data_nascimento",
    "telefone": "telefone",
    "email": "email",
    "e_mail": "email",
    "endereco": "endereco",
    "situacao": "situacao",
    "status": "situacao",
}

COLUNAS_OBRIGATORIAS = (
    "nome",
    "cpf",
    "data_nascimento",
    "telefone",
    "email",
    "endereco",
    "situacao",
)


def _normalizar_coluna(texto):
    """Tira acento, espaco e traco do nome da coluna."""
    texto = unicodedata.normalize(
        "NFKD",
        str(texto or ""),
    )
    texto = "".join(
        letra
        for letra in texto
        if not unicodedata.combining(letra)
    )
    texto = texto.strip().lower()
    texto = re.sub(r"[\s\-]+", "_", texto)
    texto = re.sub(r"[^a-z0-9_]", "", texto)
    return texto


def _detectar_delimitador(linha_cabecalho):
    """Virgula ou ponto e virgula, pelo cabecalho."""
    if linha_cabecalho.count(";") > linha_cabecalho.count(","):
        return ";"

    return ","


def _normalizar_data(texto):
    """dd/mm/aaaa ou aaaa-mm-dd -> aaaa-mm-dd.

    Vazio devolve None. Data invalida levanta
    RegraNegocioErro com mensagem para o usuario.
    """
    texto = (texto or "").strip()

    if not texto:
        return None

    for formato in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(
                texto,
                formato,
            ).strftime("%Y-%m-%d")
        except ValueError:
            continue

    raise RegraNegocioErro(
        "Data de nascimento inválida "
        f"(use dd/mm/aaaa): {texto}."
    )


def _normalizar_situacao(texto):
    """Situacao em minusculas, sem acento; vazio e ativo."""
    texto = _normalizar_coluna(texto)

    if not texto:
        return "ativo"

    return texto


def _linha_vazia(valores):
    return not any(
        str(valor or "").strip()
        for valor in valores
    )


def importar_alunos_csv(conexao, caminho_csv):
    """Importa alunos de um arquivo CSV.

    ``caminho_csv`` e o caminho do arquivo .csv.
    Devolve um dicionario com o resumo:

        {
            "total": <linhas de dados lidas>,
            "importados": <alunos cadastrados>,
            "erros": <linhas com erro>,
            "detalhes_erros": [
                {
                    "linha": <numero da linha no arquivo>,
                    "nome": <nome informado na linha>,
                    "erro": <motivo>,
                },
                ...
            ],
        }

    Levanta ValueError se o arquivo nao existir, nao
    for .csv ou nao tiver as colunas esperadas.
    """
    caminho = Path(caminho_csv)

    if not caminho.is_file():
        raise ValueError(
            f"Arquivo não encontrado: {caminho_csv}."
        )

    if caminho.suffix.lower() != ".csv":
        raise ValueError(
            "O arquivo precisa ser um .csv "
            f"(recebido: {caminho.name})."
        )

    with caminho.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as arquivo:
        primeira_linha = arquivo.readline()

        if not primeira_linha.strip():
            raise ValueError(
                "O arquivo CSV está vazio."
            )

        delimitador = _detectar_delimitador(
            primeira_linha
        )
        arquivo.seek(0)

        leitor = csv.DictReader(
            arquivo,
            delimiter=delimitador,
        )

        if leitor.fieldnames is None:
            raise ValueError(
                "O arquivo CSV não tem cabeçalho."
            )

        # Mapeia cada coluna do arquivo para o nome
        # interno esperado (nome, cpf, ...).
        mapeamento = {}

        for coluna in leitor.fieldnames:
            normalizada = _normalizar_coluna(coluna)
            interno = COLUNAS.get(normalizada)

            if interno is not None:
                mapeamento[coluna] = interno

        faltando = [
            coluna
            for coluna in COLUNAS_OBRIGATORIAS
            if coluna not in mapeamento.values()
        ]

        if faltando:
            raise ValueError(
                "O CSV não tem as colunas esperadas. "
                "Faltando: "
                + ", ".join(faltando)
                + ". Use o arquivo "
                "modelo_importacao_alunos.csv como base."
            )

        importados = 0
        detalhes_erros = []
        total = 0

        # A primeira linha de dados e a linha 2 do
        # arquivo (a linha 1 e o cabecalho).
        for numero_linha, linha in enumerate(
            leitor,
            start=2,
        ):
            valores = [
                linha.get(coluna)
                for coluna in leitor.fieldnames
            ]

            if _linha_vazia(valores):
                continue

            total += 1

            dados = {
                interno: (linha.get(coluna) or "").strip()
                for coluna, interno in mapeamento.items()
            }

            nome = dados.get("nome", "")

            try:
                servicos_alunos.cadastrar_aluno(
                    conexao,
                    dados.get("nome", ""),
                    dados.get("cpf", ""),
                    _normalizar_data(
                        dados.get("data_nascimento", "")
                    ),
                    dados.get("telefone", ""),
                    dados.get("email", ""),
                    dados.get("endereco", ""),
                    _normalizar_situacao(
                        dados.get("situacao", "")
                    ),
                )
                importados += 1

            except (RegraNegocioErro, ValueError) as erro:
                detalhes_erros.append(
                    {
                        "linha": numero_linha,
                        "nome": nome,
                        "erro": str(erro),
                    }
                )

    return {
        "total": total,
        "importados": importados,
        "erros": len(detalhes_erros),
        "detalhes_erros": detalhes_erros,
    }
