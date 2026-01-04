#!/usr/bin/env python3
"""
init_db.py
Inicializa banco de dados SQLite com dados de exemplo.
"""

import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path


# Dados de exemplo
NOMES = ["João", "Maria", "Pedro", "Ana", "Carlos", "Julia", "Lucas", "Fernanda", "Rafael", "Camila"]
SOBRENOMES = ["Silva", "Santos", "Oliveira", "Souza", "Lima", "Costa", "Pereira", "Almeida", "Ferreira", "Rodrigues"]
CIDADES = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba", "Porto Alegre", "Salvador", "Brasília", "Recife"]

PRODUTOS = [
    ("Notebook Dell", 3500.00, "Eletrônicos"),
    ("Mouse Logitech", 150.00, "Eletrônicos"),
    ("Teclado Mecânico", 350.00, "Eletrônicos"),
    ("Monitor 24\"", 1200.00, "Eletrônicos"),
    ("Cadeira Gamer", 1500.00, "Móveis"),
    ("Mesa de Escritório", 800.00, "Móveis"),
    ("Webcam HD", 200.00, "Eletrônicos"),
    ("Headset Bluetooth", 300.00, "Eletrônicos"),
    ("SSD 1TB", 500.00, "Eletrônicos"),
    ("Impressora HP", 900.00, "Eletrônicos"),
    ("Tablet Samsung", 2000.00, "Eletrônicos"),
    ("Smartphone Xiaomi", 1500.00, "Eletrônicos"),
    ("Carregador USB-C", 80.00, "Acessórios"),
    ("Case para Notebook", 120.00, "Acessórios"),
    ("Hub USB", 100.00, "Acessórios"),
    ("Mousepad XL", 70.00, "Acessórios"),
    ("Suporte Notebook", 150.00, "Acessórios"),
    ("Luz de Mesa LED", 90.00, "Acessórios"),
    ("Câmera IP", 250.00, "Eletrônicos"),
    ("Roteador WiFi 6", 400.00, "Eletrônicos"),
]


def create_tables(conn: sqlite3.Connection):
    """Cria as tabelas do banco."""
    conn.executescript("""
        DROP TABLE IF EXISTS vendas_itens;
        DROP TABLE IF EXISTS vendas;
        DROP TABLE IF EXISTS produtos;
        DROP TABLE IF EXISTS clientes;
        
        CREATE TABLE clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT,
            cidade TEXT,
            data_cadastro DATE DEFAULT CURRENT_DATE
        );
        
        CREATE TABLE produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            preco DECIMAL(10,2) NOT NULL,
            categoria TEXT,
            estoque INTEGER DEFAULT 100
        );
        
        CREATE TABLE vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER REFERENCES clientes(id),
            data DATE NOT NULL,
            total DECIMAL(10,2) DEFAULT 0,
            status TEXT DEFAULT 'concluida'
        );
        
        CREATE TABLE vendas_itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venda_id INTEGER REFERENCES vendas(id),
            produto_id INTEGER REFERENCES produtos(id),
            quantidade INTEGER NOT NULL,
            preco_unitario DECIMAL(10,2) NOT NULL,
            subtotal DECIMAL(10,2) NOT NULL
        );
    """)
    conn.commit()


def populate_clientes(conn: sqlite3.Connection, n: int = 50):
    """Popula tabela de clientes."""
    clientes = []
    for i in range(n):
        nome = f"{random.choice(NOMES)} {random.choice(SOBRENOMES)}"
        email = f"cliente{i+1}@email.com"
        cidade = random.choice(CIDADES)
        data = datetime.now() - timedelta(days=random.randint(30, 365))
        clientes.append((nome, email, cidade, data.strftime("%Y-%m-%d")))
    
    conn.executemany(
        "INSERT INTO clientes (nome, email, cidade, data_cadastro) VALUES (?, ?, ?, ?)",
        clientes
    )
    conn.commit()
    print(f"✅ {n} clientes inseridos")


def populate_produtos(conn: sqlite3.Connection):
    """Popula tabela de produtos."""
    produtos = [(p[0], p[1], p[2], random.randint(10, 200)) for p in PRODUTOS]
    
    conn.executemany(
        "INSERT INTO produtos (nome, preco, categoria, estoque) VALUES (?, ?, ?, ?)",
        produtos
    )
    conn.commit()
    print(f"✅ {len(PRODUTOS)} produtos inseridos")


def populate_vendas(conn: sqlite3.Connection, n: int = 200):
    """Popula tabelas de vendas e itens."""
    # Busca IDs de clientes e produtos
    clientes = [r[0] for r in conn.execute("SELECT id FROM clientes").fetchall()]
    produtos = [(r[0], r[1]) for r in conn.execute("SELECT id, preco FROM produtos").fetchall()]
    
    for _ in range(n):
        # Dados da venda
        cliente_id = random.choice(clientes)
        data = datetime.now() - timedelta(days=random.randint(0, 180))
        
        # Insere venda
        cursor = conn.execute(
            "INSERT INTO vendas (cliente_id, data, status) VALUES (?, ?, ?)",
            (cliente_id, data.strftime("%Y-%m-%d"), "concluida")
        )
        venda_id = cursor.lastrowid
        
        # Itens da venda (1 a 5 produtos)
        total = 0
        n_itens = random.randint(1, 5)
        produtos_venda = random.sample(produtos, min(n_itens, len(produtos)))
        
        for prod_id, preco in produtos_venda:
            qtd = random.randint(1, 3)
            subtotal = preco * qtd
            total += subtotal
            
            conn.execute(
                "INSERT INTO vendas_itens (venda_id, produto_id, quantidade, preco_unitario, subtotal) "
                "VALUES (?, ?, ?, ?, ?)",
                (venda_id, prod_id, qtd, preco, subtotal)
            )
        
        # Atualiza total da venda
        conn.execute("UPDATE vendas SET total = ? WHERE id = ?", (total, venda_id))
    
    conn.commit()
    print(f"✅ {n} vendas inseridas")


def main():
    """Função principal."""
    print("="*60)
    print("  Inicializando Banco de Dados")
    print("="*60)
    
    # Cria diretório se não existir
    db_dir = Path("data")
    db_dir.mkdir(exist_ok=True)
    
    db_path = db_dir / "sample.db"
    
    # Remove banco existente
    if db_path.exists():
        db_path.unlink()
        print(f"🗑️  Banco anterior removido")
    
    # Conecta e popula
    conn = sqlite3.connect(db_path)
    
    print("\n📊 Criando tabelas...")
    create_tables(conn)
    
    print("\n👥 Inserindo clientes...")
    populate_clientes(conn, 50)
    
    print("\n📦 Inserindo produtos...")
    populate_produtos(conn)
    
    print("\n💰 Inserindo vendas...")
    populate_vendas(conn, 200)
    
    # Estatísticas
    print("\n" + "="*60)
    print("  📊 Estatísticas do Banco")
    print("="*60)
    
    stats = [
        ("Clientes", "SELECT COUNT(*) FROM clientes"),
        ("Produtos", "SELECT COUNT(*) FROM produtos"),
        ("Vendas", "SELECT COUNT(*) FROM vendas"),
        ("Itens de Venda", "SELECT COUNT(*) FROM vendas_itens"),
        ("Total Vendas", "SELECT printf('R$ %.2f', SUM(total)) FROM vendas"),
    ]
    
    for nome, query in stats:
        result = conn.execute(query).fetchone()[0]
        print(f"  {nome}: {result}")
    
    conn.close()
    
    print("\n" + "="*60)
    print(f"  ✅ Banco criado: {db_path}")
    print("="*60)


if __name__ == "__main__":
    main()
