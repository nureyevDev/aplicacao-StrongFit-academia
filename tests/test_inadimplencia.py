from datetime import date

from strongfit import servicos_financeiro
from strongfit.servicos_inadimplencia import (
    atualizar_inadimplencia,
)


def preparar_cenario(
    conexao,
    vencimento="2026-01-10",
    situacao_mensalidade="pendente",
    situacao_matricula="ativa",
    situacao_aluno="ativo",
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
            situacao_aluno,
        ),
    ).lastrowid

    plano_id = conexao.execute(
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
            "Mensal",
            1,
            100.00,
            1,
        ),
    ).lastrowid

    matricula_id = conexao.execute(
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
            "2025-12-10",
            vencimento,
            100.00,
            situacao_matricula,
        ),
    ).lastrowid

    mensalidade_id = conexao.execute(
        """
        INSERT INTO mensalidade (
            matricula_id,
            competencia,
            data_vencimento,
            valor,
            situacao
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            matricula_id,
            "2026-01",
            vencimento,
            100.00,
            situacao_mensalidade,
        ),
    ).lastrowid

    conexao.commit()

    return {
        "aluno_id": aluno_id,
        "plano_id": plano_id,
        "matricula_id": matricula_id,
        "mensalidade_id": mensalidade_id,
    }


def obter_situacoes(
    conexao,
    dados,
):
    aluno = conexao.execute(
        """
        SELECT situacao
        FROM aluno
        WHERE id = ?
        """,
        (dados["aluno_id"],),
    ).fetchone()

    matricula = conexao.execute(
        """
        SELECT situacao
        FROM matricula
        WHERE id = ?
        """,
        (dados["matricula_id"],),
    ).fetchone()

    mensalidade = conexao.execute(
        """
        SELECT situacao
        FROM mensalidade
        WHERE id = ?
        """,
        (dados["mensalidade_id"],),
    ).fetchone()

    return {
        "aluno": aluno["situacao"],
        "matricula": matricula["situacao"],
        "mensalidade": mensalidade["situacao"],
    }


def test_marca_mensalidade_como_atrasada(
    conexao,
):
    dados = preparar_cenario(
        conexao
    )

    quantidade = atualizar_inadimplencia(
        conexao,
        hoje=date(2026, 2, 1),
    )

    situacoes = obter_situacoes(
        conexao,
        dados,
    )

    assert quantidade == 1
    assert situacoes["mensalidade"] == (
        "atrasada"
    )


def test_marca_aluno_como_inadimplente(
    conexao,
):
    dados = preparar_cenario(
        conexao
    )

    atualizar_inadimplencia(
        conexao,
        hoje=date(2026, 2, 1),
    )

    situacoes = obter_situacoes(
        conexao,
        dados,
    )

    assert situacoes["aluno"] == (
        "inadimplente"
    )
    assert situacoes["matricula"] == (
        "ativa"
    )


def test_vencimento_hoje_nao_e_atrasado(
    conexao,
):
    dados = preparar_cenario(
        conexao,
        vencimento="2026-02-01",
    )

    quantidade = atualizar_inadimplencia(
        conexao,
        hoje=date(2026, 2, 1),
    )

    situacoes = obter_situacoes(
        conexao,
        dados,
    )

    assert quantidade == 0
    assert situacoes["mensalidade"] == (
        "pendente"
    )
    assert situacoes["aluno"] == "ativo"


def test_mensalidade_paga_nao_fica_atrasada(
    conexao,
):
    dados = preparar_cenario(
        conexao,
        vencimento="2026-01-10",
        situacao_mensalidade="paga",
    )

    quantidade = atualizar_inadimplencia(
        conexao,
        hoje=date(2026, 2, 1),
    )

    situacoes = obter_situacoes(
        conexao,
        dados,
    )

    assert quantidade == 0
    assert situacoes["mensalidade"] == "paga"
    assert situacoes["aluno"] == "ativo"


def test_pagamento_regulariza_aluno(
    conexao,
):
    dados = preparar_cenario(
        conexao
    )

    atualizar_inadimplencia(
        conexao,
        hoje=date(2026, 2, 1),
    )

    servicos_financeiro.registrar_pagamento(
        conexao,
        dados["mensalidade_id"],
        100.00,
        "pix",
        "Regularização",
    )

    situacoes = obter_situacoes(
        conexao,
        dados,
    )

    assert situacoes["mensalidade"] == "paga"
    assert situacoes["aluno"] == "ativo"


def test_matricula_congelada_nao_gera_inadimplencia(
    conexao,
):
    dados = preparar_cenario(
        conexao,
        vencimento="2026-01-10",
        situacao_matricula="congelada",
        situacao_aluno="congelado",
    )

    quantidade = atualizar_inadimplencia(
        conexao,
        hoje=date(2026, 2, 1),
    )

    situacoes = obter_situacoes(
        conexao,
        dados,
    )

    assert quantidade == 0
    assert situacoes["mensalidade"] == (
        "pendente"
    )
    assert situacoes["matricula"] == (
        "congelada"
    )
    assert situacoes["aluno"] == (
        "congelado"
    )