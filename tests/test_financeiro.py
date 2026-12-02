from datetime import datetime

import pytest

from strongfit import repositorio_financeiro as repo
from strongfit import servicos_financeiro
from strongfit.erros import RegraNegocioErro


def preparar_mensalidade(conexao):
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
            "2026-12-01",
            "2027-01-01",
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
            "2027-01",
            "2027-01-01",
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


def test_registrar_pagamento_pix(
    conexao,
):
    dados = preparar_mensalidade(
        conexao
    )

    pagamento_id = (
        servicos_financeiro.registrar_pagamento(
            conexao,
            dados["mensalidade_id"],
            100.00,
            "pix",
            "Pagamento mensal via Pix",
            momento=datetime(
                2026,
                12,
                20,
                10,
                30,
            ),
        )
    )

    pagamento = (
        repo.buscar_pagamento_da_mensalidade(
            conexao,
            dados["mensalidade_id"],
        )
    )

    mensalidade = repo.obter_mensalidade(
        conexao,
        dados["mensalidade_id"],
    )

    assert pagamento_id > 0
    assert pagamento is not None
    assert float(pagamento["valor"]) == 100.00
    assert pagamento["forma_pagamento"] == "pix"
    assert pagamento["observacao"] == (
        "Pagamento mensal via Pix"
    )
    assert pagamento["data_pagamento"] == (
        "2026-12-20 10:30:00"
    )
    assert mensalidade["situacao"] == "paga"


def test_registrar_pagamento_em_dinheiro(
    conexao,
):
    dados = preparar_mensalidade(
        conexao
    )

    servicos_financeiro.registrar_pagamento(
        conexao,
        dados["mensalidade_id"],
        100.00,
        "dinheiro",
        "Recebido na recepção",
    )

    pagamento = (
        repo.buscar_pagamento_da_mensalidade(
            conexao,
            dados["mensalidade_id"],
        )
    )

    assert pagamento is not None
    assert pagamento["forma_pagamento"] == (
        "dinheiro"
    )
    assert pagamento["observacao"] == (
        "Recebido na recepção"
    )


def test_nao_permite_valor_diferente(
    conexao,
):
    dados = preparar_mensalidade(
        conexao
    )

    with pytest.raises(
        RegraNegocioErro,
        match="igual",
    ):
        servicos_financeiro.registrar_pagamento(
            conexao,
            dados["mensalidade_id"],
            90.00,
            "pix",
        )

    pagamento = (
        repo.buscar_pagamento_da_mensalidade(
            conexao,
            dados["mensalidade_id"],
        )
    )

    assert pagamento is None


def test_nao_permite_forma_invalida(
    conexao,
):
    dados = preparar_mensalidade(
        conexao
    )

    with pytest.raises(
        RegraNegocioErro,
        match="Pix ou Dinheiro",
    ):
        servicos_financeiro.registrar_pagamento(
            conexao,
            dados["mensalidade_id"],
            100.00,
            "cartao",
        )


def test_nao_permite_pagamento_duplicado(
    conexao,
):
    dados = preparar_mensalidade(
        conexao
    )

    servicos_financeiro.registrar_pagamento(
        conexao,
        dados["mensalidade_id"],
        100.00,
        "pix",
    )

    with pytest.raises(
        RegraNegocioErro,
        match="já foi paga",
    ):
        servicos_financeiro.registrar_pagamento(
            conexao,
            dados["mensalidade_id"],
            100.00,
            "dinheiro",
        )

    pagamentos = conexao.execute(
        """
        SELECT COUNT(*) AS quantidade
        FROM pagamento
        WHERE mensalidade_id = ?
        """,
        (
            dados["mensalidade_id"],
        ),
    ).fetchone()

    assert pagamentos["quantidade"] == 1


def test_nao_permite_pagar_mensalidade_cancelada(
    conexao,
):
    dados = preparar_mensalidade(
        conexao
    )

    conexao.execute(
        """
        UPDATE mensalidade
        SET situacao = 'cancelada'
        WHERE id = ?
        """,
        (
            dados["mensalidade_id"],
        ),
    )
    conexao.commit()

    with pytest.raises(
        RegraNegocioErro,
        match="cancelada",
    ):
        servicos_financeiro.registrar_pagamento(
            conexao,
            dados["mensalidade_id"],
            100.00,
            "pix",
        )