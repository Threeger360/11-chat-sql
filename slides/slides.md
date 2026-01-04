---
marp: true
theme: default
paginate: true
backgroundColor: #0f172a
color: #e2e8f0
---

<!-- _class: lead -->

# 💬 Chat with SQL

## Converse com Seu Banco de Dados

**Text-to-SQL com IA**

---

# 📋 O Problema

## SQL exige conhecimento técnico

- Estrutura das tabelas
- Sintaxe correta
- JOINs complexos

---

# 💡 A Solução

## Pergunte em português!

```
"Quantos clientes compraram no mês?"
         ↓
SELECT COUNT(DISTINCT cliente_id)
FROM vendas WHERE ...
         ↓
"42 clientes compraram no mês"
```

---

# 🏗️ Arquitetura

```
Pergunta
    ↓
Schema Inspector → Extrai estrutura
    ↓
Text-to-SQL → LLM gera query
    ↓
SQL Validator → Segurança!
    ↓
Executor → Roda no banco
    ↓
Answer Generator → Resposta natural
```

---

# 🔒 Segurança

| Operação | Status |
|----------|--------|
| SELECT | ✅ Permitido |
| INSERT | ❌ Bloqueado |
| UPDATE | ❌ Bloqueado |
| DELETE | ❌ Bloqueado |
| DROP | ❌ Bloqueado |

---

# 💡 Exemplos

- "Quantos clientes temos?"
- "Qual o produto mais vendido?"
- "Vendas por mês"
- "Top 5 clientes"
- "Estoque baixo"

---

<!-- _class: lead -->

# Obrigado! 🙏

**Alexsander Valente**
