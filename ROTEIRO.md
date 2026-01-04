# 🎬 ROTEIRO: Chat with SQL

## Converse com Seu Banco de Dados | Text-to-SQL

> **Duração Total:** ~50 minutos  
> **Formato:** Tutorial prático completo  
> **Plataforma:** YouTube

---

## 📋 Informações do Vídeo

**Título:**
```
Chat with SQL: Converse com Seu Banco de Dados! | Text-to-SQL com IA
```

**Título Alternativo:**
```
Pergunte em Português, Receba SQL: Chat com Banco de Dados | LangChain
```

**Descrição:**
```
Aprenda a criar um sistema de perguntas em linguagem natural sobre bancos SQL!

Neste tutorial você vai construir:
✅ Schema Inspector - extrai estrutura do banco
✅ Text-to-SQL - converte perguntas em SQL
✅ SQL Validator - segurança contra injeção
✅ Answer Generator - responde naturalmente

🔗 Código do projeto: [link do GitHub]

⏱️ Timestamps:
00:00 - O problema do SQL
04:00 - Arquitetura Text-to-SQL
10:00 - Schema Inspector
16:00 - Text-to-SQL com LLM
24:00 - Validação de segurança
30:00 - Execução e resposta
38:00 - Interface Streamlit
46:00 - Demo completo
50:00 - Próximos passos

#IA #SQL #LangChain #Python #TextToSQL
```

---

## 🎬 ROTEIRO COMPLETO

---

### [00:00 - 04:00] O PROBLEMA DO SQL

**[TELA: Você falando para câmera]**

```
FALA:

E aí, pessoal! Beleza?

Quantas vezes você precisou de uma informação
do banco de dados e teve que:

1. Lembrar a estrutura das tabelas
2. Escrever o SQL correto
3. Debugar quando deu errado

E se você pudesse simplesmente PERGUNTAR:

"Quantos clientes compraram no mês passado?"

E o sistema gerasse o SQL automaticamente?

Isso é Text-to-SQL!

Hoje vamos construir um CHAT com banco de dados.
Você pergunta em português, ele responde com dados REAIS.

Bora?
```

---

### [04:00 - 10:00] ARQUITETURA

**[TELA: Slides]**

```
FALA:

[SLIDE: Fluxo Text-to-SQL]

O fluxo é:

1. SCHEMA INSPECTOR
   - Extrai estrutura do banco
   - Tabelas, colunas, tipos
   - Relacionamentos

2. TEXT-TO-SQL
   - Recebe pergunta + schema
   - LLM gera query SQL
   - Prompt otimizado

3. SQL VALIDATOR
   - Verifica segurança
   - Bloqueia DELETE, DROP
   - Só SELECT permitido

4. EXECUTOR
   - Executa no banco
   - Retorna resultados

5. ANSWER GENERATOR
   - Pega resultados
   - Gera resposta natural

[SLIDE: Exemplo]

Pergunta: "Qual o produto mais vendido?"

Schema: tabelas produtos, vendas_itens

SQL gerado:
SELECT p.nome, SUM(vi.quantidade)
FROM produtos p
JOIN vendas_itens vi ON ...
GROUP BY p.id
ORDER BY SUM(vi.quantidade) DESC
LIMIT 1

Resposta: "O produto mais vendido é X com Y unidades"
```

---

### [10:00 - 16:00] SCHEMA INSPECTOR

**[TELA: VS Code]**

```
FALA:

Primeiro, precisamos extrair o schema do banco.

[CRIAR: src/schema_inspector.py]

---
class SchemaInspector:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
    
    def get_tables(self) -> list:
        cursor = self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
        return [row[0] for row in cursor]
    
    def get_columns(self, table: str) -> list:
        cursor = self.conn.execute(f"PRAGMA table_info({table})")
        return [
            {"name": row[1], "type": row[2]}
            for row in cursor
        ]
    
    def get_schema_string(self) -> str:
        """Formato para o prompt."""
        schema = []
        for table in self.get_tables():
            cols = self.get_columns(table)
            cols_str = ", ".join([f"{c['name']} {c['type']}" for c in cols])
            schema.append(f"CREATE TABLE {table} ({cols_str})")
        return "\n".join(schema)
---

[TESTAR]

---
inspector = SchemaInspector("data/sample.db")
print(inspector.get_schema_string())
---

Agora o LLM sabe a estrutura!
```

---

### [16:00 - 24:00] TEXT-TO-SQL

**[TELA: VS Code]**

```
FALA:

Agora o coração: converter texto para SQL.

[CRIAR: src/text_to_sql.py]

---
PROMPT = """Você é um especialista em SQL.

Schema do banco:
{schema}

Regras:
1. Gere APENAS a query SQL, sem explicações
2. Use apenas SELECT (nunca INSERT, UPDATE, DELETE)
3. Use JOINs quando necessário
4. Limite resultados grandes com LIMIT

Pergunta: {question}

SQL:"""


class TextToSQL:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        self.prompt = ChatPromptTemplate.from_template(PROMPT)
    
    def generate(self, question: str, schema: str) -> str:
        chain = self.prompt | self.llm | StrOutputParser()
        sql = chain.invoke({
            "question": question,
            "schema": schema
        })
        return sql.strip()
---

[TESTAR]

---
converter = TextToSQL()
schema = inspector.get_schema_string()

sql = converter.generate(
    "Quantos clientes temos?",
    schema
)
print(sql)
# SELECT COUNT(*) FROM clientes
---

SQL gerado automaticamente!
```

---

### [24:00 - 30:00] VALIDAÇÃO DE SEGURANÇA

**[TELA: VS Code]**

```
FALA:

CRÍTICO: Nunca execute SQL sem validar!

[CRIAR: src/sql_validator.py]

---
BLOCKED_KEYWORDS = [
    "DROP", "DELETE", "UPDATE", "INSERT",
    "TRUNCATE", "ALTER", "CREATE", "EXEC",
    "--", ";--", "/*", "*/"
]

class SQLValidator:
    def validate(self, sql: str) -> tuple[bool, str]:
        sql_upper = sql.upper()
        
        # Bloqueia keywords perigosas
        for keyword in BLOCKED_KEYWORDS:
            if keyword in sql_upper:
                return False, f"Operação bloqueada: {keyword}"
        
        # Deve começar com SELECT
        if not sql_upper.strip().startswith("SELECT"):
            return False, "Apenas SELECT é permitido"
        
        # Bloqueia múltiplos statements
        if sql.count(";") > 1:
            return False, "Múltiplos statements não permitidos"
        
        return True, "OK"
---

[TESTAR]

---
validator = SQLValidator()

print(validator.validate("SELECT * FROM clientes"))
# (True, "OK")

print(validator.validate("DROP TABLE clientes"))
# (False, "Operação bloqueada: DROP")

print(validator.validate("SELECT * FROM clientes; DELETE FROM clientes"))
# (False, "Múltiplos statements não permitidos")
---

NUNCA pule a validação!
```

---

### [30:00 - 38:00] EXECUÇÃO E RESPOSTA

**[TELA: VS Code]**

```
FALA:

[CRIAR: src/database.py]

---
class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
    
    def execute(self, sql: str) -> list[dict]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(sql)
        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results
---

[CRIAR: src/answer_generator.py]

---
PROMPT = """Gere uma resposta natural para a pergunta.

Pergunta: {question}
Dados: {results}

Resposta (em português, clara e direta):"""


class AnswerGenerator:
    def generate(self, question: str, results: list) -> str:
        chain = self.prompt | self.llm | StrOutputParser()
        return chain.invoke({
            "question": question,
            "results": json.dumps(results, ensure_ascii=False)
        })
---

[TESTAR PIPELINE COMPLETO]

---
# 1. Schema
schema = inspector.get_schema_string()

# 2. Text-to-SQL
sql = converter.generate("Quantos clientes?", schema)

# 3. Validar
ok, msg = validator.validate(sql)

# 4. Executar
if ok:
    results = db.execute(sql)
    
    # 5. Resposta
    answer = generator.generate("Quantos clientes?", results)
    print(answer)
---

Pipeline completo!
```

---

### [38:00 - 46:00] INTERFACE STREAMLIT

**[TELA: VS Code + Browser]**

```
FALA:

Interface intuitiva.

[CRIAR: app.py]

---
# Mostra SQL gerado
with st.expander("🔍 SQL Gerado"):
    st.code(result.sql, language="sql")

# Mostra validação
if result.is_valid:
    st.success("✅ Query validada")
else:
    st.error(f"❌ {result.validation_error}")

# Mostra resultados
with st.expander("📊 Resultados"):
    st.dataframe(result.data)

# Resposta final
st.markdown("### 💬 Resposta")
st.write(result.answer)
---

[EXECUTAR]

---
streamlit run app.py
---

[DEMONSTRAR]

1. "Quantos clientes temos?"
   → SELECT COUNT(*) FROM clientes
   → "Temos 50 clientes cadastrados"

2. "Qual o produto mais vendido?"
   → Query com JOIN
   → "O produto X foi o mais vendido..."

3. "Vendas do mês de janeiro"
   → Query com filtro de data
   → Tabela + resposta
```

---

### [46:00 - 50:00] DEMO + PRÓXIMOS PASSOS

**[TELA: Browser + Câmera]**

```
FALA:

Demo final com várias perguntas!

[TESTAR]

1. Agregações: "Total de vendas"
2. Filtros: "Clientes de São Paulo"
3. JOINs: "Produtos comprados por João"
4. Ranking: "Top 5 vendedores"

Tudo funcionando!

[CÂMERA]

Recapitulando:

1. Schema Inspector - extrai estrutura
2. Text-to-SQL - LLM gera query
3. SQL Validator - segurança!
4. Database - executa
5. Answer Generator - resposta natural

CASOS DE USO:

- Dashboards conversacionais
- Análise de dados para não-técnicos
- Assistentes de BI
- Chatbots empresariais

Código no GitHub, link na descrição.

Próximo vídeo: Sistema RAG Enterprise completo!

Curtiu? Like, inscreve, comenta!

Valeu!
```

---

## 📋 CHECKLIST DE GRAVAÇÃO

### Pré-Gravação
- [ ] Banco populado com dados
- [ ] Queries de teste prontas
- [ ] Interface funcionando

### Durante
- [ ] Mostrar SQL gerado
- [ ] Demonstrar validação
- [ ] Vários tipos de perguntas

### Pós-Gravação
- [ ] Timestamps
- [ ] Thumbnail

---

**Autor:** Alexsander Valente
