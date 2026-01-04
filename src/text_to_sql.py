"""
text_to_sql.py
Converte perguntas em linguagem natural para SQL.
"""

import logging

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from src.config import settings

logger = logging.getLogger(__name__)


TEXT_TO_SQL_PROMPT = """Você é um especialista em SQL.

Schema do banco de dados:
{schema}

Regras IMPORTANTES:
1. Gere APENAS a query SQL, sem explicações ou markdown
2. Use SOMENTE SELECT (nunca INSERT, UPDATE, DELETE, DROP)
3. Use JOINs apropriados quando necessário
4. Use aliases para clareza (ex: c.nome, p.preco)
5. Para datas, use funções SQLite (date, strftime)
6. Limite resultados grandes com LIMIT 100
7. Use agregações (COUNT, SUM, AVG) quando apropriado

Exemplos:
---
Pergunta: Quantos clientes temos?
SQL: SELECT COUNT(*) as total_clientes FROM clientes

Pergunta: Qual o produto mais vendido?
SQL: SELECT p.nome, SUM(vi.quantidade) as total_vendido
FROM produtos p
JOIN vendas_itens vi ON p.id = vi.produto_id
GROUP BY p.id
ORDER BY total_vendido DESC
LIMIT 1

Pergunta: Vendas do mês de janeiro
SQL: SELECT v.id, v.data, v.total, c.nome as cliente
FROM vendas v
JOIN clientes c ON v.cliente_id = c.id
WHERE strftime('%m', v.data) = '01'
ORDER BY v.data DESC
---

Pergunta do usuário: {question}

SQL:"""


class TextToSQL:
    """Converte texto para SQL usando LLM."""
    
    def __init__(self, model: str = None):
        self.model = model or settings.default_model
        self.llm = ChatOpenAI(
            model=self.model,
            temperature=settings.temperature,
            api_key=settings.openai_api_key
        )
        self.prompt = ChatPromptTemplate.from_template(TEXT_TO_SQL_PROMPT)
        self.chain = self.prompt | self.llm | StrOutputParser()
    
    def generate(self, question: str, schema: str) -> str:
        """
        Gera SQL a partir de uma pergunta.
        
        Args:
            question: Pergunta em linguagem natural
            schema: Schema do banco em formato DDL
            
        Returns:
            Query SQL gerada
        """
        try:
            sql = self.chain.invoke({
                "question": question,
                "schema": schema
            })
            
            # Limpa a resposta
            sql = self._clean_sql(sql)
            
            logger.info(f"SQL gerado: {sql[:100]}...")
            return sql
            
        except Exception as e:
            logger.error(f"Erro ao gerar SQL: {e}")
            raise
    
    def _clean_sql(self, sql: str) -> str:
        """Limpa o SQL gerado."""
        sql = sql.strip()
        
        # Remove markdown code blocks
        if sql.startswith("```"):
            lines = sql.split("\n")
            sql = "\n".join(lines[1:-1])
        
        # Remove prefixo "sql" se houver
        if sql.lower().startswith("sql"):
            sql = sql[3:].strip()
        
        # Remove ponto e vírgula final duplicado
        sql = sql.rstrip(";") + ";"
        
        return sql.strip()
