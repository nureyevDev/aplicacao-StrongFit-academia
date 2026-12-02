import pytest

from strongfit import repositorio_usuarios as repo
from strongfit import servicos_usuarios
from strongfit.erros import RegraNegocioErro


SENHA_TESTE = "SenhaSegura@2026"


def cadastrar_usuario(
    conexao,
    nome="Administrador",
    login="admin",
    senha=SENHA_TESTE,
    perfil="proprietario",
    ativo=True,
):
    return servicos_usuarios.cadastrar_usuario(
        conexao,
        nome,
        login,
        senha,
        perfil,
        ativo,
    )


def test_hash_nao_expoe_senha():
    senha_hash = (
        servicos_usuarios.gerar_hash_senha(
            SENHA_TESTE
        )
    )

    assert SENHA_TESTE not in senha_hash
    assert senha_hash.startswith(
        "pbkdf2_sha256$"
    )

    partes = senha_hash.split("$")

    assert len(partes) == 4
    assert int(partes[1]) > 0


def test_verificar_senha_correta():
    senha_hash = (
        servicos_usuarios.gerar_hash_senha(
            SENHA_TESTE
        )
    )

    assert servicos_usuarios.verificar_senha(
        SENHA_TESTE,
        senha_hash,
    ) is True


def test_rejeitar_senha_incorreta():
    senha_hash = (
        servicos_usuarios.gerar_hash_senha(
            SENHA_TESTE
        )
    )

    assert servicos_usuarios.verificar_senha(
        "SenhaErrada@2026",
        senha_hash,
    ) is False


def test_cadastrar_e_autenticar_usuario(
    conexao,
):
    usuario_id = cadastrar_usuario(
        conexao,
        nome="Gerente StrongFit",
        login="gerente",
        senha="Gerente@2026",
        perfil="gerente",
    )

    usuario = servicos_usuarios.autenticar(
        conexao,
        "gerente",
        "Gerente@2026",
    )

    assert usuario_id > 0
    assert usuario["id"] == usuario_id
    assert usuario["nome"] == (
        "Gerente StrongFit"
    )
    assert usuario["login"] == "gerente"
    assert usuario["perfil"] == "gerente"
    assert "senha_hash" not in usuario


def test_login_e_normalizado(
    conexao,
):
    cadastrar_usuario(
        conexao,
        login="recepcao",
        senha="Recepcao@2026",
        perfil="recepcao",
    )

    usuario = servicos_usuarios.autenticar(
        conexao,
        "  RECEPCAO  ",
        "Recepcao@2026",
    )

    assert usuario["login"] == "recepcao"


def test_nao_permite_login_duplicado(
    conexao,
):
    cadastrar_usuario(
        conexao,
        login="gerente",
        senha="Gerente@2026",
        perfil="gerente",
    )

    with pytest.raises(
        RegraNegocioErro,
        match="(?i)login",
    ):
        cadastrar_usuario(
            conexao,
            nome="Outro Gerente",
            login="GERENTE",
            senha="OutraSenha@2026",
            perfil="gerente",
        )


def test_senha_incorreta_e_recusada(
    conexao,
):
    cadastrar_usuario(
        conexao,
        login="recepcao",
        senha="Recepcao@2026",
        perfil="recepcao",
    )

    with pytest.raises(
        RegraNegocioErro,
        match="(?i)inválidos",
    ):
        servicos_usuarios.autenticar(
            conexao,
            "recepcao",
            "SenhaIncorreta",
        )


def test_usuario_inativo_nao_pode_entrar(
    conexao,
):
    cadastrar_usuario(
        conexao,
        login="funcionario",
        senha="Funcionario@2026",
        perfil="recepcao",
        ativo=False,
    )

    with pytest.raises(
        RegraNegocioErro,
        match="(?i)desativado",
    ):
        servicos_usuarios.autenticar(
            conexao,
            "funcionario",
            "Funcionario@2026",
        )


def test_senha_deve_ter_oito_caracteres(
    conexao,
):
    with pytest.raises(
        RegraNegocioErro,
        match="(?i)8 caracteres",
    ):
        cadastrar_usuario(
            conexao,
            login="teste",
            senha="1234567",
            perfil="recepcao",
        )


def test_alterar_propria_senha(
    conexao,
):
    usuario_id = cadastrar_usuario(
        conexao,
        senha="SenhaAntiga@2026",
    )

    servicos_usuarios.alterar_propria_senha(
        conexao,
        usuario_id,
        "SenhaAntiga@2026",
        "SenhaNova@2026",
        "SenhaNova@2026",
    )

    usuario = repo.buscar_usuario_por_login(
        conexao,
        "admin",
    )

    assert servicos_usuarios.verificar_senha(
        "SenhaNova@2026",
        usuario["senha_hash"],
    )

    assert not servicos_usuarios.verificar_senha(
        "SenhaAntiga@2026",
        usuario["senha_hash"],
    )


def test_troca_exige_senha_atual_correta(
    conexao,
):
    usuario_id = cadastrar_usuario(
        conexao,
        senha="SenhaAntiga@2026",
    )

    with pytest.raises(
        RegraNegocioErro,
        match="(?i)senha atual",
    ):
        servicos_usuarios.alterar_propria_senha(
            conexao,
            usuario_id,
            "SenhaErrada@2026",
            "SenhaNova@2026",
            "SenhaNova@2026",
        )


def test_nova_senha_precisa_ser_confirmada(
    conexao,
):
    usuario_id = cadastrar_usuario(
        conexao,
        senha="SenhaAntiga@2026",
    )

    with pytest.raises(
        RegraNegocioErro,
        match="(?i)confirmação",
    ):
        servicos_usuarios.alterar_propria_senha(
            conexao,
            usuario_id,
            "SenhaAntiga@2026",
            "SenhaNova@2026",
            "SenhaDiferente@2026",
        )


def test_nova_senha_deve_ser_diferente(
    conexao,
):
    usuario_id = cadastrar_usuario(
        conexao,
        senha="SenhaAntiga@2026",
    )

    with pytest.raises(
        RegraNegocioErro,
        match="(?i)diferente",
    ):
        servicos_usuarios.alterar_propria_senha(
            conexao,
            usuario_id,
            "SenhaAntiga@2026",
            "SenhaAntiga@2026",
            "SenhaAntiga@2026",
        )


def test_usuario_nao_pode_desativar_propria_conta(
    conexao,
):
    usuario_id = cadastrar_usuario(
        conexao
    )

    usuario_logado = {
        "id": usuario_id,
        "nome": "Administrador",
        "login": "admin",
        "perfil": "proprietario",
    }

    with pytest.raises(
        RegraNegocioErro,
        match="(?i)própria conta",
    ):
        servicos_usuarios.editar_usuario(
            conexao,
            usuario_id,
            "Administrador",
            "proprietario",
            False,
            usuario_logado,
        )


def test_mantem_um_proprietario_ativo(
    conexao,
):
    proprietario_id = cadastrar_usuario(
        conexao
    )

    outro_usuario_id = cadastrar_usuario(
        conexao,
        nome="Gerente",
        login="gerente",
        senha="Gerente@2026",
        perfil="gerente",
    )

    usuario_logado = {
        "id": outro_usuario_id,
        "nome": "Gerente",
        "login": "gerente",
        "perfil": "gerente",
    }

    with pytest.raises(
        RegraNegocioErro,
        match="(?i)um proprietário ativo",
    ):
        servicos_usuarios.editar_usuario(
            conexao,
            proprietario_id,
            "Administrador",
            "gerente",
            True,
            usuario_logado,
        )