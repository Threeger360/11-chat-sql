# %% [markdown]
# # 💬 Chat with SQL - Fundamentos
# 
# ## Text-to-SQL: Perguntas em Linguagem Natural

# %%
import os
from dotenv import load_dotenv
load_dotenv()

print("✅ Setup OK" if os.getenv("OPENAI_API_KEY", "").startswith("sk-") else "❌ Configure API")

# %%
print("""
ARQUITETURA TEXT-TO-SQL:

1. SCHEMA INSPECTOR
   - Extrai estrutura do banco
   - Formata para o prompt

2. TEXT-TO-SQL
   - LLM gera query SQL
   - Few-shot examples ajudam

3. SQL VALIDATOR
   - Bloqueia operações perigosas
   - Apenas SELECT permitido

4. EXECUTOR
   - Roda query no banco
   - Retorna resultados

5. ANSWER GENERATOR
   - Gera resposta natural
""")

# %%
print("""
SEGURANÇA:

BLOQUEADO:
- DROP, DELETE, UPDATE, INSERT
- TRUNCATE, ALTER, CREATE
- Comentários SQL (--, /*)
- Múltiplos statements (;)

PERMITIDO:
- SELECT apenas
- JOINs, agregações, filtros
""")
