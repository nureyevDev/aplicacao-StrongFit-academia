def inserir_usuario(
    conexao,
    nome,
    login,
    senha_hash,
    perfil,
    ativo=True,
):
    cursor = conexao.execute(
        """
        INSERT INTO usuario (
            nome,
            login,
            senha_hash,
            perfil,
            ativo
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            nome,
            login,
            senha_hash,
            perfil,
            int(ativo),
        ),
    )

    return cursor.lastrowid


def buscar_usuario_por_login(
    conexao,
    login,
):
    return conexao.execute(
        """
        SELECT
            id,
            nome,
            login,
            senha_hash,
            perfil,
            ativo,
            criado_em
        FROM usuario
        WHERE login = ?
        """,
        (login,),
    ).fetchone()


def obter_usuario(
    conexao,
    usuario_id,
):
    return conexao.execute(
        """
        SELECT
            id,
            nome,
            login,
            perfil,
            ativo,
            criado_em
        FROM usuario
        WHERE id = ?
        """,
        (usuario_id,),
    ).fetchone()


def listar_usuarios(
    conexao,
    pesquisa="",
):
    termo = f"%{pesquisa.strip()}%"

    return conexao.execute(
        """
        SELECT
            id,
            nome,
            login,
            perfil,
            ativo,
            criado_em
        FROM usuario
        WHERE nome LIKE ? COLLATE NOCASE
           OR login LIKE ? COLLATE NOCASE
        ORDER BY nome COLLATE NOCASE
        """,
        (
            termo,
            termo,
        ),
    ).fetchall()


def atualizar_senha(
    conexao,
    usuario_id,
    senha_hash,
):
    conexao.execute(
        """
        UPDATE usuario
        SET senha_hash = ?
        WHERE id = ?
        """,
        (
            senha_hash,
            usuario_id,
        ),
    )


def atualizar_usuario(
    conexao,
    usuario_id,
    nome,
    perfil,
    ativo,
):
    conexao.execute(
        """
        UPDATE usuario
        SET
            nome = ?,
            perfil = ?,
            ativo = ?
        WHERE id = ?
        """,
        (
            nome,
            perfil,
            int(ativo),
            usuario_id,
        ),
    )
    
def contar_usuarios_ativos_por_perfil(
    conexao,
    perfil,
):
    linha = conexao.execute(
        """
        SELECT COUNT(*) AS quantidade
        FROM usuario
        WHERE perfil = ?
          AND ativo = 1
        """,
        (perfil,),
    ).fetchone()

    return linha["quantidade"]


def contar_usuarios_ativos(
    conexao,
):
    linha = conexao.execute(
        """
        SELECT COUNT(*) AS quantidade
        FROM usuario
        WHERE ativo = 1
        """
    ).fetchone()

    return linha["quantidade"]


def excluir_usuario(
    conexao,
    usuario_id,
):
    conexao.execute(
        """
        DELETE FROM usuario
        WHERE id = ?
        """,
        (usuario_id,),
    )