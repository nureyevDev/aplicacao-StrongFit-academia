import base64
import hashlib
import hmac
import os
import sqlite3

from strongfit import repositorio_usuarios as repo
from strongfit.erros import RegraNegocioErro


PERFIS = {
    "recepcao",
    "gerente",
    "proprietario",
}

ITERACOES_PBKDF2 = 600_000


def normalizar_texto(valor):
    return " ".join(
        (valor or "").split()
    )


def normalizar_login(valor):
    return (
        (valor or "")
        .strip()
        .lower()
    )


def gerar_hash_senha(senha):
    if not senha:
        raise RegraNegocioErro(
            "Informe a senha."
        )

    if len(senha) < 8:
        raise RegraNegocioErro(
            "A senha deve possuir pelo menos "
            "8 caracteres."
        )

    salt = os.urandom(16)

    hash_senha = hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode("utf-8"),
        salt,
        ITERACOES_PBKDF2,
    )

    salt_texto = base64.b64encode(
        salt
    ).decode("ascii")

    hash_texto = base64.b64encode(
        hash_senha
    ).decode("ascii")

    return (
        f"pbkdf2_sha256"
        f"${ITERACOES_PBKDF2}"
        f"${salt_texto}"
        f"${hash_texto}"
    )


def verificar_senha(
    senha,
    senha_armazenada,
):
    try:
        algoritmo, iteracoes, salt, hash_original = (
            senha_armazenada.split(
                "$",
                3,
            )
        )

        if algoritmo != "pbkdf2_sha256":
            return False

        salt_bytes = base64.b64decode(
            salt
        )

        hash_esperado = base64.b64decode(
            hash_original
        )

        hash_recebido = hashlib.pbkdf2_hmac(
            "sha256",
            senha.encode("utf-8"),
            salt_bytes,
            int(iteracoes),
        )

        return hmac.compare_digest(
            hash_recebido,
            hash_esperado,
        )

    except (
        ValueError,
        TypeError,
    ):
        return False


def cadastrar_usuario(
    conexao,
    nome,
    login,
    senha,
    perfil,
    ativo=True,
):
    nome = normalizar_texto(nome)
    login = normalizar_login(login)

    if not nome:
        raise RegraNegocioErro(
            "Informe o nome do usuário."
        )

    if len(login) < 3:
        raise RegraNegocioErro(
            "O login deve possuir pelo menos "
            "3 caracteres."
        )

    if perfil not in PERFIS:
        raise RegraNegocioErro(
            "Selecione um perfil válido."
        )

    if repo.buscar_usuario_por_login(
        conexao,
        login,
    ):
        raise RegraNegocioErro(
            "Este login já está sendo utilizado."
        )

    senha_hash = gerar_hash_senha(
        senha
    )

    try:
        with conexao:
            return repo.inserir_usuario(
                conexao,
                nome,
                login,
                senha_hash,
                perfil,
                ativo,
            )

    except sqlite3.IntegrityError as erro:
        raise RegraNegocioErro(
            "Não foi possível cadastrar o usuário."
        ) from erro


def autenticar(
    conexao,
    login,
    senha,
):
    login = normalizar_login(login)

    usuario = repo.buscar_usuario_por_login(
        conexao,
        login,
    )

    mensagem_padrao = (
        "Login ou senha inválidos."
    )

    if usuario is None:
        raise RegraNegocioErro(
            mensagem_padrao
        )

    if not usuario["ativo"]:
        raise RegraNegocioErro(
            "Este usuário está desativado."
        )

    if not verificar_senha(
        senha,
        usuario["senha_hash"],
    ):
        raise RegraNegocioErro(
            mensagem_padrao
        )

    return {
        "id": usuario["id"],
        "nome": usuario["nome"],
        "login": usuario["login"],
        "perfil": usuario["perfil"],
    }


def usuario_pode(
    usuario,
    *perfis_permitidos,
):
    return (
        usuario is not None
        and usuario.get("perfil")
        in perfis_permitidos
    )