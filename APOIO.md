# 📚 Material de Apoio - Chat with SQL

## Text-to-SQL: Perguntas em Linguagem Natural

> Referência técnica para sistemas de consulta conversacional.

---

## 📋 Índice

1. [Visão Geral](#1-visão-geral)
2. [Arquitetura](#2-arquitetura)
3. [Schema Inspection](#3-schema-inspection)
4. [Text-to-SQL](#4-text-to-sql)
5. [Segurança](#5-segurança)
6. [Prompt Engineering](#6-prompt-engineering)
7. [Bancos Suportados](#7-bancos-suportados)
8. [Boas Práticas](#8-boas-práticas)
9. [Troubleshooting](#9-troubleshooting)

---

## 1. Visão Geral

### O Problema

Acessar dados requer conhecimento técnico:
- Estrutura das tabelas
- Sintaxe SQL
- Relacionamentos

### A Solução: Text-to-SQL

```
"Quantos clientes compraram no mês?"
         ↓
    [Text-to-SQL]
         ↓
SELECT COUNT(DISTINCT cliente_id)
FROM vendas
WHERE data >= '2024-01-01'
         ↓
    [Execução]
         ↓
"42 clientes compraram no mês"
```

---

## 2. Arquitetura

```
┌─────────────────────────────────────────────────────────┐
│                    CHAT WITH SQL                        │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Pergunta                                               │
│     │                                                   │
│     ▼                                                   │
│  ┌─────────────────────────────────────┐                │
│  │      SCHEMA INSPECTOR               │                │
│  │      Extrai estrutura do banco      │                │
│  └─────────────────┬───────────────────┘                │
│                    │                                    │
│                    ▼                                    │
│  ┌─────────────────────────────────────┐                │
│  │      TEXT-TO-SQL (LLM)              │                │
│  │      Gera query SQL                 │                │
│  └─────────────────┬───────────────────┘                │
│                    │                                    │
│                    ▼                                    │
│  ┌─────────────────────────────────────┐                │
│  │      SQL VALIDATOR                  │                │
│  │      Verifica segurança             │                │
│  └─────────────────┬───────────────────┘                │
│                    │                                    │
│                    ▼                                    │
│  ┌─────────────────────────────────────┐                │
│  │      QUERY EXECUTOR                 │                │
│  │      Executa no banco               │                │
│  └─────────────────┬───────────────────┘                │
│                    │                                    │
│                    ▼                                    │
│  ┌─────────────────────────────────────┐                │
│  │      ANSWER GENERATOR               │                │
│  │      Resposta natural               │                │
│  └─────────────────────────────────────┘                │
│                                                         │
│  Resposta                                               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 3. Schema Inspection

### SQLite

```python
# Listar tabelas
SELECT name FROM sqlite_master WHERE type='table'

# Colunas de uma tabela
PRAGMA table_info(table_name)

# Foreign keys
PRAGMA foreign_key_list(table_name)
```

### PostgreSQL

```python
# Listar tabelas
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public'

# Colunas
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_name = 'nome_tabela'
```

### Formato para Prompt

```sql
CREATE TABLE clientes (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    email TEXT,
    cidade TEXT
);

CREATE TABLE vendas (
    id INTEGER PRIMARY KEY,
    cliente_id INTEGER REFERENCES clientes(id),
    data DATE,
    total DECIMAL(10,2)
);
```

---

## 4. Text-to-SQL

### Prompt Base

```python
PROMPT = """Você é um especialista em SQL.

Schema do banco:
{schema}

Regras:
1. Gere APENAS a query SQL
2. Use apenas SELECT
3. Use JOINs apropriados
4. Limite resultados com LIMIT quando apropriado
5. Use aliases para clareza

Exemplos:
Pergunta: Quantos clientes?
SQL: SELECT COUNT(*) as total FROM clientes

Pergunta: Vendas por mês
SQL: SELECT strftime('%Y-%m', data) as mes, SUM(total) as total
     FROM vendas GROUP BY mes ORDER BY mes

Pergunta: {question}
SQL:"""
```

### Few-Shot Examples

Melhora significativamente a qualidade:

```python
examples = [
    {
        "question": "Quantos clientes temos?",
        "sql": "SELECT COUNT(*) as total FROM clientes"
    },
    {
        "question": "Qual o produto mais vendido?",
        "sql": """
            SELECT p.nome, SUM(vi.quantidade) as total
            FROM produtos p
            JOIN vendas_itens vi ON p.id = vi.produto_id
            GROUP BY p.id
            ORDER BY total DESC
            LIMIT 1
        """
    }
]
```

---

## 5. Segurança

### Keywords Bloqueadas

```python
BLOCKED = [
    "DROP", "DELETE", "UPDATE", "INSERT",
    "TRUNCATE", "ALTER", "CREATE", "GRANT",
    "REVOKE", "EXEC", "EXECUTE",
    "--", ";--", "/*", "*/", "@@"
]
```

### Validações

| Verificação | Motivo |
|-------------|--------|
| Apenas SELECT | Previne modificações |
| Sem múltiplos statements | Previne injeção |
| Sem comentários SQL | Previne bypass |
| Limite de resultado | Previne DoS |

### Exemplo de Validator

```python
class SQLValidator:
    def validate(self, sql: str) -> tuple[bool, str]:
        sql_upper = sql.upper().strip()
        
        # Deve começar com SELECT
        if not sql_upper.startswith("SELECT"):
            return False, "Apenas SELECT permitido"
        
        # Checa keywords bloqueadas
        for kw in BLOCKED:
            if kw in sql_upper:
                return False, f"Keyword bloqueada: {kw}"
        
        # Checa múltiplos statements
        statements = [s.strip() for s in sql.split(";") if s.strip()]
        if len(statements) > 1:
            return False, "Múltiplos statements não permitidos"
        
        return True, "OK"
```

---

## 6. Prompt Engineering

### Dicas para Melhor SQL

| Dica | Benefício |
|------|-----------|
| Incluir schema completo | LLM conhece estrutura |
| Adicionar exemplos | Few-shot melhora |
| Especificar dialeto | PostgreSQL vs MySQL |
| Incluir relações | JOINs corretos |

### Tratamento de Ambiguidade

```python
PROMPT_CLARIFICATION = """
A pergunta "{question}" é ambígua.

Possíveis interpretações:
{interpretations}

Qual você quer?
"""
```

---

## 7. Bancos Suportados

### SQLite (Padrão)

```python
import sqlite3
conn = sqlite3.connect("database.db")
```

### PostgreSQL

```python
import psycopg2
conn = psycopg2.connect(
    host="localhost",
    database="mydb",
    user="user",
    password="pass"
)
```

### MySQL

```python
import mysql.connector
conn = mysql.connector.connect(
    host="localhost",
    database="mydb",
    user="user",
    password="pass"
)
```

---

## 8. Boas Práticas

### Performance

| Prática | Benefício |
|---------|-----------|
| Cache de schema | Menos queries |
| Limite padrão | Evita overload |
| Timeout | Previne queries longas |

### Qualidade

| Prática | Benefício |
|---------|-----------|
| Validar antes de executar | Segurança |
| Logar todas as queries | Auditoria |
| Retry com prompt melhorado | Resiliência |

---

## 9. Troubleshooting

### SQL Incorreto

**Problema:** LLM gera SQL inválido

**Solução:**
1. Melhorar schema no prompt
2. Adicionar mais exemplos
3. Usar modelo maior

### Performance Ruim

**Problema:** Queries lentas

**Solução:**
1. Adicionar LIMIT
2. Criar índices
3. Otimizar schema

### Resultados Errados

**Problema:** Dados incorretos

**Solução:**
1. Verificar JOINs
2. Validar filtros
3. Testar query manualmente

---

**Autor:** Alexsander Valente  
**Website:** [alexsander.app.br](https://alexsander.app.br)
