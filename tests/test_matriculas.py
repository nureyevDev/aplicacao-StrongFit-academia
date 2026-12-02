from datetime import date

import pytest

from strongfit import repositorio_matriculas as repo
from strongfit import servicos_matriculas
from strongfit.erros import RegraNegocioErro


def criar_aluno(conexao):
    cursor = conexao.execute(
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
    )

    conexao.commit()

    return cursor.lastrowid


def criar_plano(
    conexao,
    nome="Mensal",
    duracao_meses=1,
    valor=100.00,
    ativo=1,
):
    cursor = conexao.execute(
        """
        INSERT INTO plano (
            nome,
            duracao_meses,
            valor,
            ativo
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            nome,
            duracao_meses,
            valor,
            ativo,
        ),
    )

    conexao.commit()

    return cursor.lastrowid


def test_adicionar_um_mes_em_data_com_dia_31():
    resultado = servicos_matriculas.adicionar_meses(
        date(2027, 1, 31),
        1,
    )

    assert resultado == date(
        2027,
        2,
        28,
    )


def test_adicionar_um_mes_em_ano_bissexto():
    resultado = servicos_matriculas.adicionar_meses(
        date(2028, 1, 31),
        1,
    )

    assert resultado == date(
        2028,
        2,
        29,
    )


def test_adicionar_tres_meses():
    resultado = servicos_matriculas.adicionar_meses(
        date(2026, 11, 24),
        3,
    )

    assert resultado == date(
        2027,
        2,
        24,
    )


def test_criar_matricula(conexao):
    aluno_id = criar_aluno(
        conexao
    )
    plano_id = criar_plano(
        conexao
    )

    matricula_id = (
        servicos_matriculas.criar_matricula(
            conexao,
            aluno_id,
            plano_id,
            date(2026, 12, 2),
            100.00,
        )
    )

    matricula = repo.obter_matricula(
        conexao,
        matricula_id,
    )

    assert matricula is not None
    assert matricula["aluno_id"] == aluno_id
    assert matricula["plano_id"] == plano_id
    assert matricula["data_inicio"] == (
        "2026-12-02"
    )
    assert matricula["data_vencimento"] == (
        "2027-01-02"
    )
    assert float(
        matricula["valor_contratado"]
    ) == 100.00
    assert matricula["situacao"] == "ativa"


def test_criar_matricula_gera_mensalidade(
    conexao,
):
    aluno_id = criar_aluno(
        conexao
    )
    plano_id = criar_plano(
        conexao
    )

    matricula_id = (
        servicos_matriculas.criar_matricula(
            conexao,
            aluno_id,
            plano_id,
            date(2026, 12, 2),
            100.00,
        )
    )

    mensalidade = conexao.execute(
        """
        SELECT
            matricula_id,
            competencia,
            data_vencimento,
            valor,
            situacao
        FROM mensalidade
        WHERE matricula_id = ?
        """,
        (matricula_id,),
    ).fetchone()

    assert mensalidade is not None
    assert mensalidade["matricula_id"] == (
        matricula_id
    )
    assert mensalidade["competencia"] == (
        "2027-01"
    )
    assert mensalidade["data_vencimento"] == (
        "2027-01-02"
    )
    assert float(
        mensalidade["valor"]
    ) == 100.00
    assert mensalidade["situacao"] == (
        "pendente"
    )


def test_nao_permite_duas_matriculas_abertas(
    conexao,
):
    aluno_id = criar_aluno(
        conexao
    )
    plano_id = criar_plano(
        conexao
    )

    servicos_matriculas.criar_matricula(
        conexao,
        aluno_id,
        plano_id,
        date(2026, 12, 2),
        100.00,
    )

    with pytest.raises(
        RegraNegocioErro,
        match="já possui",
    ):
        servicos_matriculas.criar_matricula(
            conexao,
            aluno_id,
            plano_id,
            date(2027, 1, 2),
            100.00,
        )


def test_nao_permite_matricula_com_plano_inativo(
    conexao,
):
    aluno_id = criar_aluno(
        conexao
    )

    plano_id = criar_plano(
        conexao,
        nome="Plano suspenso",
        duracao_meses=1,
        valor=100.00,
        ativo=0,
    )

    with pytest.raises(
        RegraNegocioErro,
        match="inativo",
    ):
        servicos_matriculas.criar_matricula(
            conexao,
            aluno_id,
            plano_id,
            date(2026, 12, 2),
            100.00,
        )


def test_encerrar_matricula(conexao):
    aluno_id = criar_aluno(
        conexao
    )
    plano_id = criar_plano(
        conexao
    )

    matricula_id = (
        servicos_matriculas.criar_matricula(
            conexao,
            aluno_id,
            plano_id,
            date(2026, 12, 2),
            100.00,
        )
    )

    servicos_matriculas.encerrar_matricula(
        conexao,
        matricula_id,
    )

    matricula = repo.obter_matricula(
        conexao,
        matricula_id,
    )

    aluno = conexao.execute(
        """
        SELECT situacao
        FROM aluno
        WHERE id = ?
        """,
        (aluno_id,),
    ).fetchone()

    assert matricula["situacao"] == (
        "encerrada"
    )
    assert aluno["situacao"] == "inativo"