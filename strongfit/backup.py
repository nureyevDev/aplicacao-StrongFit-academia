import sqlite3
from datetime import datetime
from pathlib import Path


QUANTIDADE_PADRAO = 7
PREFIXO_ARQUIVO = "strongfit_"


def pasta_padrao_backups(caminho_banco=None):
    """Pasta ``backups/`` na raiz do projeto.

    Se o caminho do banco for informado, a pasta fica ao lado
    dele; senao, fica na raiz do projeto (pai do pacote).
    """
    if caminho_banco is not None:
        return Path(caminho_banco).parent / "backups"

    return (
        Path(__file__).resolve().parent.parent
        / "backups"
    )


def nome_arquivo_backup(agora=None):
    """Nome do arquivo de backup, com data e hora.

    O formato ``AAAA-MM-DD_HHMMSS`` faz a ordem alfabetica
    ser a mesma ordem cronologica, o que simplifica manter
    so os mais recentes.
    """
    momento = agora or datetime.now()

    return (
        f"{PREFIXO_ARQUIVO}"
        f"{momento.strftime('%Y-%m-%d_%H%M%S')}.db"
    )


def limpar_backups_antigos(
    pasta_backups,
    manter=QUANTIDADE_PADRAO,
):
    """Apaga os backups mais antigos, mantendo os ``manter``
    mais recentes.

    So toca em arquivos ``strongfit_*.db`` dentro da pasta.
    Falhas ao apagar um arquivo sao ignoradas: um backup
    antigo a mais nunca pode quebrar o app.
    """
    pasta = Path(pasta_backups)

    if not pasta.is_dir():
        return

    arquivos = sorted(
        (
            arquivo
            for arquivo in pasta.iterdir()
            if (
                arquivo.is_file()
                and arquivo.name.startswith(
                    PREFIXO_ARQUIVO
                )
                and arquivo.suffix == ".db"
            )
        ),
        key=lambda arquivo: arquivo.name,
        reverse=True,
    )

    for arquivo in arquivos[manter:]:
        try:
            arquivo.unlink()
        except OSError:
            pass


def fazer_backup(
    caminho_banco,
    pasta_backups=None,
    conexao=None,
    manter=QUANTIDADE_PADRAO,
):
    """Cria um backup do banco de dados.

    ``caminho_banco`` e o ``strongfit.db`` do projeto.
    ``conexao`` pode ser a conexao ja aberta do app (o
    ideal, porque o ``backup()`` usa a conexao viva e
    copia de forma consistente mesmo com o banco aberto);
    sem ela, uma conexao propria e aberta so para o backup
    e fechada em seguida.

    Retorna ``(caminho_do_backup, mensagem)``. Se nao for
    possivel criar o backup, retorna ``(None, motivo)`` —
    nunca levanta excecao por falta do banco: na primeira
    execucao, quando o ``strongfit.db`` ainda nao existe,
    simplesmente nao ha nada para copiar.
    """
    pasta = (
        Path(pasta_backups)
        if pasta_backups is not None
        else pasta_padrao_backups(caminho_banco)
    )

    if caminho_banco is None and conexao is None:
        return (
            None,
            "Backup não criado: caminho do banco "
            "não informado.",
        )

    if (
        caminho_banco is not None
        and conexao is None
        and not Path(caminho_banco).is_file()
    ):
        return (
            None,
            "Backup não criado: o banco de dados "
            "ainda não existe (primeira execução).",
        )

    try:
        pasta.mkdir(
            parents=True,
            exist_ok=True,
        )
    except OSError as erro:
        return (
            None,
            f"Backup não criado: não foi possível "
            f"criar a pasta de backups ({erro}).",
        )

    destino = pasta / nome_arquivo_backup()

    conexao_propria = None
    origem = conexao

    try:
        if origem is None:
            conexao_propria = sqlite3.connect(
                str(caminho_banco)
            )
            origem = conexao_propria

        copia = sqlite3.connect(str(destino))

        try:
            origem.backup(copia)
        finally:
            copia.close()
    except sqlite3.Error as erro:
        try:
            destino.unlink()
        except OSError:
            pass

        return (
            None,
            f"Backup não criado: erro ao copiar "
            f"o banco de dados ({erro}).",
        )
    finally:
        if conexao_propria is not None:
            conexao_propria.close()

    limpar_backups_antigos(
        pasta,
        manter=manter,
    )

    return (
        destino,
        f"Backup criado em {destino}",
    )
