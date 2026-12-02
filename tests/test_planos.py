import pytest

from strongfit import repositorio_planos as repo
from strongfit import servicos_planos
from strongfit.erros import RegraNegocioErro


def test_cadastrar_plano(conexao):
    plano_id = servicos_planos.cadastrar_plano(
        conexao,
        " Trimestral ",
        3,
        270.00,
        True,
    )

    plano = repo.obter_plano(
        conexao,
        plano_id,
    )

    assert plano is not None
    assert plano["nome"] == "Trimestral"
    assert plano["duracao_meses"] == 3
    assert float(plano["valor"]) == 270.00
    assert plano["ativo"] == 1


def test_nao_permite_plano_duplicado(
    conexao,
):
    servicos_planos.cadastrar_plano(
        conexao,
        "Mensal",
        1,
        100.00,
        True,
    )

    with pytest.raises(
        RegraNegocioErro,
        match="Já existe",
    ):
        servicos_planos.cadastrar_plano(
            conexao,
            "mensal",
            1,
            120.00,
            True,
        )


def test_editar_plano(conexao):
    plano_id = servicos_planos.cadastrar_plano(
        conexao,
        "Semestral",
        6,
        510.00,
        True,
    )

    servicos_planos.editar_plano(
        conexao,
        plano_id,
        "Semestral Plus",
        6,
        480.00,
        True,
    )

    plano = repo.obter_plano(
        conexao,
        plano_id,
    )

    assert plano["nome"] == "Semestral Plus"
    assert plano["duracao_meses"] == 6
    assert float(plano["valor"]) == 480.00
    assert plano["ativo"] == 1


def test_inativar_plano(conexao):
    plano_id = servicos_planos.cadastrar_plano(
        conexao,
        "Anual",
        12,
        900.00,
        True,
    )

    servicos_planos.definir_plano_ativo(
        conexao,
        plano_id,
        False,
    )

    plano = repo.obter_plano(
        conexao,
        plano_id,
    )

    assert plano["ativo"] == 0


def test_excluir_plano_sem_matricula(
    conexao,
):
    plano_id = servicos_planos.cadastrar_plano(
        conexao,
        "Experimental",
        1,
        50.00,
        True,
    )

    servicos_planos.excluir_plano(
        conexao,
        plano_id,
    )

    plano = repo.obter_plano(
        conexao,
        plano_id,
    )

    assert plano is None
    
def test_plano_com_matricula_nao_pode_ser_excluido(
    conexao,
):
    aluno_id = conexao.execute(
        """
        INSERT INTO aluno (
            nome,
            cpf,
            situacao
        )
        VALUES (?, ?, ?)
        """,
        (
            "Ana Lima",
            "52998224725",
            "ativo",
        ),
    ).lastrowid

    plano_id = servicos_planos.cadastrar_plano(
        conexao,
        "Mensal",
        1,
        100.00,
        True,
    )

    conexao.execute(
        """
        INSERT INTO matricula (
            aluno_id,
            plano_id,
            data_inicio,
            data_vencimento,
            valor_contratado,
            situacao
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            aluno_id,
            plano_id,
            "2026-12-01",
            "2027-01-01",
            100.00,
            "ativa",
        ),
    )

    conexao.commit()

    with pytest.raises(
        RegraNegocioErro,
        match="matrículas",
    ):
        servicos_planos.excluir_plano(
            conexao,
            plano_id,
        )

    plano = repo.obter_plano(
        conexao,
        plano_id,
    )

    assert plano is not None