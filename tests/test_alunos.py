from strongfit import (
    repositorio_alunos as repo,
)
from strongfit import servicos_alunos


def test_cadastrar_aluno(conexao):
    aluno_id = (
        servicos_alunos.cadastrar_aluno(
            conexao,
            "  Ana   Lima  ",
            "529.982.247-25",
            "2000-05-10",
            "86999990000",
            "ANA@EXAMPLE.COM",
            "Rua das Flores",
            "ativo",
        )
    )

    aluno = repo.obter_aluno(
        conexao,
        aluno_id,
    )

    assert aluno is not None
    assert aluno["nome"] == "Ana Lima"
    assert aluno["cpf"] == "52998224725"
    assert aluno["email"] == "ana@example.com"
    assert aluno["situacao"] == "ativo"
    
import pytest

from strongfit.erros import RegraNegocioErro


def test_nome_do_aluno_e_obrigatorio(
    conexao,
):
    with pytest.raises(
        RegraNegocioErro,
        match="nome",
    ):
        servicos_alunos.cadastrar_aluno(
            conexao,
            "",
            "",
            None,
            "",
            "",
            "",
            "ativo",
        )