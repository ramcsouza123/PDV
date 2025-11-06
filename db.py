import os
import sqlite3
from pathlib import Path
from datetime import datetime

# Caminho do banco (arquivo pdv.sqlite3 na mesma pasta do projeto)
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "pdv.sqlite3"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # permite acessar colunas por nome
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Usuários
    cur.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT DEFAULT 'admin',
        active INTEGER DEFAULT 1
    );
    """)

    # Produtos
    cur.execute("""
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo TEXT UNIQUE NOT NULL,
        nome TEXT NOT NULL,
        categoria TEXT,
        custo REAL DEFAULT 0,
        preco REAL NOT NULL,
        estoque INTEGER DEFAULT 0,
        estoque_min INTEGER DEFAULT 0
    );
    """)

    # Clientes
    cur.execute("""
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        telefone TEXT,
        limite_credito REAL DEFAULT 0,
        ativo INTEGER DEFAULT 1,
        observacao TEXT
    );
    """)

    # Vendas
    cur.execute("""
    CREATE TABLE IF NOT EXISTS vendas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        data TEXT NOT NULL,
        total REAL NOT NULL,
        desconto REAL DEFAULT 0,
        forma_pagamento TEXT NOT NULL,
        cliente_id INTEGER,
        observacao TEXT,
        status TEXT DEFAULT 'CONCLUIDA',
        FOREIGN KEY (cliente_id) REFERENCES clientes(id)
    );
    """)

    # Itens da venda
    cur.execute("""
    CREATE TABLE IF NOT EXISTS itens_venda (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        venda_id INTEGER NOT NULL,
        produto_id INTEGER NOT NULL,
        codigo TEXT NOT NULL,
        nome TEXT NOT NULL,
        quantidade INTEGER NOT NULL,
        preco_unit REAL NOT NULL,
        subtotal REAL NOT NULL,
        FOREIGN KEY (venda_id) REFERENCES vendas(id),
        FOREIGN KEY (produto_id) REFERENCES produtos(id)
    );
    """)

    # Índices úteis
    cur.execute("CREATE INDEX IF NOT EXISTS idx_produtos_nome ON produtos(nome);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_itens_venda_venda ON itens_venda(venda_id);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_vendas_data ON vendas(data);")

    conn.commit()
    conn.close()

def seed_admin():
    """Cria usuário admin/1234 caso ainda não exista."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM usuarios WHERE username = ?", ("admin",))
    if cur.fetchone() is None:
        cur.execute(
            "INSERT INTO usuarios (username, password, role, active) VALUES (?, ?, ?, ?)",
            ("admin", "1234", "admin", 1),
        )
        conn.commit()
    conn.close()
