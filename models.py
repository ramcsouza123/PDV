from typing import List, Dict, Optional
from datetime import date
from db import get_connection
from utils import today_iso

# -------- USUÁRIOS --------
def login_user(username: str, password: str) -> Optional[dict]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """SELECT * FROM usuarios WHERE username=? AND password=? AND active=1""",
        (username, password),
    )
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


# -------- PRODUTOS --------
def next_codigo_produto() -> str:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT MAX(CAST(codigo AS INTEGER)) AS max_cod FROM produtos;")
    row = cur.fetchone()
    conn.close()
    max_cod = int(row["max_cod"] or 0) + 1
    return f"{max_cod:04d}"


def add_produto(data: Dict) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO produtos (codigo, nome, categoria, custo, preco, estoque, estoque_min)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["codigo"],
            data["nome"],
            data.get("categoria") or "",
            float(data.get("custo") or 0),
            float(data["preco"]),
            int(data.get("estoque") or 0),
            int(data.get("estoque_min") or 0),
        ),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def update_produto(produto_id: int, data: Dict):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE produtos
        SET nome=?, categoria=?, custo=?, preco=?, estoque=?, estoque_min=?
        WHERE id=?
        """,
        (
            data["nome"],
            data.get("categoria") or "",
            float(data.get("custo") or 0),
            float(data["preco"]),
            int(data.get("estoque") or 0),
            int(data.get("estoque_min") or 0),
            produto_id,
        ),
    )
    conn.commit()
    conn.close()


def delete_produto(produto_id: int) -> bool:
    """Só permite excluir se nunca foi vendido."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT 1 FROM itens_venda WHERE produto_id=? LIMIT 1", (produto_id,)
    )
    used = cur.fetchone() is not None
    if used:
        conn.close()
        return False

    cur.execute("DELETE FROM produtos WHERE id=?", (produto_id,))
    conn.commit()
    conn.close()
    return True


def list_produtos(busca: str = "") -> List[dict]:
    conn = get_connection()
    cur = conn.cursor()
    if busca:
        like = f"%{busca}%"
        cur.execute(
            """SELECT * FROM produtos
               WHERE nome LIKE ? OR codigo LIKE ?
               ORDER BY nome ASC""",
            (like, like),
        )
    else:
        cur.execute("SELECT * FROM produtos ORDER BY nome ASC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_produto_by_id(pid: int) -> Optional[dict]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM produtos WHERE id=?", (pid,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


# -------- CLIENTES --------
def add_cliente(data: Dict) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO clientes (nome, telefone, limite_credito, ativo, observacao)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            data["nome"],
            data.get("telefone") or "",
            float(data.get("limite_credito") or 0),
            int(data.get("ativo", 1)),
            data.get("observacao") or "",
        ),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def update_cliente(cid: int, data: Dict):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE clientes
        SET nome=?, telefone=?, limite_credito=?, ativo=?, observacao=?
        WHERE id=?
        """,
        (
            data["nome"],
            data.get("telefone") or "",
            float(data.get("limite_credito") or 0),
            int(data.get("ativo", 1)),
            data.get("observacao") or "",
            cid,
        ),
    )
    conn.commit()
    conn.close()


def list_clientes(busca: str = "", somente_ativos: bool = True) -> List[dict]:
    conn = get_connection()
    cur = conn.cursor()
    sql = "SELECT * FROM clientes WHERE 1=1"
    params = []
    if busca:
        sql += " AND nome LIKE ?"
        params.append(f"%{busca}%")
    if somente_ativos:
        sql += " AND ativo=1"
    sql += " ORDER BY nome ASC"
    cur.execute(sql, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_cliente(cid: int) -> Optional[dict]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM clientes WHERE id=?", (cid,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


# -------- VENDAS --------
def criar_venda(
    carrinho: List[Dict],
    desconto: float,
    forma_pagamento: str,
    cliente_id: Optional[int],
    observacao: str,
) -> int:
    """
    carrinho = [{produto_id, codigo, nome, quantidade, preco_unit}]
    """
    total_bruto = sum(
        item["quantidade"] * float(item["preco_unit"]) for item in carrinho
    )
    total = max(0.0, total_bruto - float(desconto or 0))

    conn = get_connection()
    cur = conn.cursor()

    # Se pagamento "A prazo", valida cliente e limite
    if forma_pagamento.lower().startswith("a prazo"):
        if not cliente_id:
            conn.close()
            raise ValueError("Selecione um cliente para venda 'A prazo'.")

        cli = get_cliente(cliente_id)
        if not cli or cli.get("ativo") != 1:
            conn.close()
            raise ValueError("Cliente inválido/inativo.")

        limite_disp = float(cli.get("limite_credito") or 0)
        if limite_disp < total:
            conn.close()
            raise ValueError(
                f"Venda excede limite do cliente. Limite disponível: {limite_disp:.2f}"
            )

    # Valida estoque atual de cada item
    for item in carrinho:
        cur.execute(
            "SELECT estoque FROM produtos WHERE id=?", (item["produto_id"],)
        )
        row = cur.fetchone()
        if row is None:
            conn.close()
            raise ValueError(f"Produto {item['codigo']} não encontrado.")
        estoque_atual = int(row["estoque"] or 0)
        if estoque_atual < int(item["quantidade"]):
            conn.close()
            raise ValueError(
                f"Estoque insuficiente para {item['nome']} (disp: {estoque_atual})."
            )

    # Cria registro da venda
    cur.execute(
        """
        INSERT INTO vendas (data, total, desconto, forma_pagamento, cliente_id, observacao, status)
        VALUES (?, ?, ?, ?, ?, ?, 'CONCLUIDA')
        """,
        (
            today_iso(),
            total,
            float(desconto or 0),
            forma_pagamento,
            cliente_id,
            observacao or "",
        ),
    )
    venda_id = cur.lastrowid

    # Grava itens e baixa do estoque
    for item in carrinho:
        qtd = int(item["quantidade"])
        preco = float(item["preco_unit"])
        cur.execute(
            """
            INSERT INTO itens_venda
            (venda_id, produto_id, codigo, nome, quantidade, preco_unit, subtotal)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                venda_id,
                item["produto_id"],
                item["codigo"],
                item["nome"],
                qtd,
                preco,
                qtd * preco,
            ),
        )
        # baixa estoque
        cur.execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id=?",
            (qtd, item["produto_id"]),
        )

    # Se foi "A prazo", desconta do limite do cliente AGORA
    if forma_pagamento.lower().startswith("a prazo") and cliente_id:
        cur.execute(
            "UPDATE clientes SET limite_credito = limite_credito - ? WHERE id=?",
            (total, cliente_id),
        )

    conn.commit()
    conn.close()
    return venda_id


def listar_vendas_de(data_ref: Optional[date] = None) -> List[dict]:
    """
    Lista vendas do dia, já trazendo nome do cliente.
    """
    from datetime import date as _date
    if data_ref is None:
        data_ref = _date.today()

    conn = get_connection()
    cur = conn.cursor()
    prefixo = data_ref.isoformat()  # yyyy-mm-dd

    cur.execute(
        """
        SELECT v.*,
               c.nome AS cliente_nome
        FROM vendas v
        LEFT JOIN clientes c ON c.id = v.cliente_id
        WHERE substr(v.data, 1, 10) = ?
        ORDER BY v.id DESC
        """,
        (prefixo,),
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_venda(venda_id: int) -> Optional[dict]:
    """
    Pega 1 venda específica com dados do cliente.
    Isso é pro popup de detalhes.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT v.*,
               c.nome AS cliente_nome
        FROM vendas v
        LEFT JOIN clientes c ON c.id = v.cliente_id
        WHERE v.id=?
        """,
        (venda_id,),
    )
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def itens_da_venda(venda_id: int) -> List[dict]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM itens_venda WHERE venda_id=? ORDER BY id ASC", (venda_id,)
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def cancelar_venda_do_dia(venda_id: int) -> bool:
    """
    Cancela venda do DIA (se for de hoje) e devolve estoque.
    Obs: não devolvemos limite do cliente ainda.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM vendas WHERE id=?", (venda_id,))
    v = cur.fetchone()
    if v is None:
        conn.close()
        return False

    from datetime import date as _date
    # só pode cancelar se:
    # - status = CONCLUIDA
    # - data é de hoje
    if (v["status"] != "CONCLUIDA") or (
        v["data"][:10] != _date.today().isoformat()
    ):
        conn.close()
        return False

    # devolve estoque
    cur.execute(
        "SELECT produto_id, quantidade FROM itens_venda WHERE venda_id=?",
        (venda_id,),
    )
    for row in cur.fetchall():
        cur.execute(
            "UPDATE produtos SET estoque = estoque + ? WHERE id=?",
            (row["quantidade"], row["produto_id"]),
        )

    # marca cancelada
    cur.execute(
        "UPDATE vendas SET status='CANCELADA' WHERE id=?", (venda_id,)
    )

    conn.commit()
    conn.close()
    return True
