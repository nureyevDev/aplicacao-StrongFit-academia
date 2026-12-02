import pytest

from strongfit import repositorio_alunos as repo
from strongfit import servicos_alunos
from strongfit.erros import RegraNegocioErro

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
        
def test_nao_permite_cpf_duplicado(
    conexao,
):
    servicos_alunos.cadastrar_aluno(
        conexao,
        "Ana Lima",
        "529.982.247-25",
        "2000-05-10",
        "86999990000",
        "ana@example.com",
        "Rua das Flores",
        "ativo",
    )

    with pytest.raises(
        RegraNegocioErro,
        match="CPF",
    ):
        servicos_alunos.cadastrar_aluno(
            conexao,
            "Maria Santos",
            "52998224725",
            "1998-08-15",
            "86988880000",
            "maria@example.com",
            "Rua Central",
            "ativo",
        )
        
def test_editar_aluno(
    conexao,
):
    aluno_id = servicos_alunos.cadastrar_aluno(
        conexao,
        "Ana Lima",
        "52998224725",
        "2000-05-10",
        "86999990000",
        "ana@example.com",
        "Rua das Flores",
        "ativo",
    )

    servicos_alunos.editar_aluno(
        conexao,
        aluno_id,
        "Ana Lima Santos",
        "52998224725",
        "2000-05-10",
        "86988881111",
        "ana.santos@example.com",
        "Avenida Central",
        "ativo",
    )

    aluno = repo.obter_aluno(
        conexao,
        aluno_id,
    )

    assert aluno["nome"] == "Ana Lima Santos"
    assert aluno["telefone"] == "86988881111"
    assert aluno["email"] == (
        "ana.santos@example.com"
    )
    assert aluno["endereco"] == (
        "Avenida Central"
    )