from datetime import date

import pytest

from strongfit import repositorio_congelamentos as repo
from strongfit import servicos_congelamentos
from strongfit.erros import RegraNegocioErro
from strongfit.servicos_inadimplencia import (
    atualizar_inadimplencia,
)


def preparar_cenario(conexao):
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
            "2026-01-01",
            "2026-02-01",
            100.00,
            "ativa",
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
            "2026-02",
            "2026-02-01",
            100.00,
            "pendente",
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


def test_registrar_congelamento(conexao):
    dados = preparar_cenario(
        conexao
    )

    congelamento_id = (
        servicos_congelamentos
        .registrar_congelamento(
            conexao,
            dados["matricula_id"],
            date(2026, 1, 15),
            date(2026, 2, 15),
            "Viagem",
        )
    )

    congelamento = repo.obter_congelamento(
        conexao,
        congelamento_id,
    )

    situacoes = obter_situacoes(
        conexao,
        dados,
    )

    assert congelamento is not None
    assert congelamento["motivo"] == "Viagem"
    assert congelamento["data_inicio"] == (
        "2026-01-15"
    )
    assert congelamento[
        "data_fim_prevista"
    ] == "2026-02-15"
    assert congelamento["data_fim_real"] is None
    assert situacoes["matricula"] == (
        "congelada"
    )
    assert situacoes["aluno"] == "congelado"


def test_motivo_e_obrigatorio(conexao):
    dados = preparar_cenario(
        conexao
    )

    with pytest.raises(
        RegraNegocioErro,
        match="(?i)motivo",
    ):
        servicos_congelamentos.registrar_congelamento(
            conexao,
            dados["matricula_id"],
            date(2026, 1, 15),
            date(2026, 2, 15),
            "",
        )


def test_previsao_nao_pode_ser_anterior(
    conexao,
):
    dados = preparar_cenario(
        conexao
    )

    with pytest.raises(
        RegraNegocioErro,
        match="(?i)anterior",
    ):
        servicos_congelamentos.registrar_congelamento(
            conexao,
            dados["matricula_id"],
            date(2026, 2, 15),
            date(2026, 1, 15),
            "Viagem",
        )


def test_nao_permite_segundo_congelamento_aberto(
    conexao,
):
    dados = preparar_cenario(
        conexao
    )

    servicos_congelamentos.registrar_congelamento(
        conexao,
        dados["matricula_id"],
        date(2026, 1, 15),
        date(2026, 2, 15),
        "Viagem",
    )

    with pytest.raises(RegraNegocioErro):
        servicos_congelamentos.registrar_congelamento(
            conexao,
            dados["matricula_id"],
            date(2026, 1, 20),
            date(2026, 2, 20),
            "Atestado médico",
        )


def test_congelado_nao_fica_inadimplente(
    conexao,
):
    dados = preparar_cenario(
        conexao
    )

    servicos_congelamentos.registrar_congelamento(
        conexao,
        dados["matricula_id"],
        date(2026, 1, 15),
        date(2026, 2, 15),
        "Atestado médico",
    )

    atualizar_inadimplencia(
        conexao,
        hoje=date(2026, 3, 1),
    )

    situacoes = obter_situacoes(
        conexao,
        dados,
    )

    assert situacoes["matricula"] == (
        "congelada"
    )
    assert situacoes["aluno"] == "congelado"
    assert situacoes["mensalidade"] == (
        "pendente"
    )


def test_encerrar_congelamento(conexao):
    dados = preparar_cenario(
        conexao
    )

    congelamento_id = (
        servicos_congelamentos
        .registrar_congelamento(
            conexao,
            dados["matricula_id"],
            date(2026, 1, 15),
            date(2026, 2, 15),
            "Viagem",
        )
    )

    servicos_congelamentos.encerrar_congelamento(
        conexao,
        congelamento_id,
        date(2026, 2, 10),
    )

    congelamento = repo.obter_congelamento(
        conexao,
        congelamento_id,
    )

    situacoes = obter_situacoes(
        conexao,
        dados,
    )

    assert congelamento["data_fim_real"] == (
        "2026-02-10"
    )
    assert situacoes["matricula"] == "ativa"
    assert situacoes["aluno"] == "ativo"


def test_nao_permite_encerrar_duas_vezes(
    conexao,
):
    dados = preparar_cenario(
        conexao
    )

    congelamento_id = (
        servicos_congelamentos
        .registrar_congelamento(
            conexao,
            dados["matricula_id"],
            date(2026, 1, 15),
            date(2026, 2, 15),
            "Viagem",
        )
    )

    servicos_congelamentos.encerrar_congelamento(
        conexao,
        congelamento_id,
        date(2026, 2, 10),
    )

    with pytest.raises(
        RegraNegocioErro,
        match="(?i)já foi encerrado",
    ):
        servicos_congelamentos.encerrar_congelamento(
            conexao,
            congelamento_id,
            date(2026, 2, 11),
        )