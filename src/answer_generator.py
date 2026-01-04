"""
answer_generator.py
Gera respostas em linguagem natural a partir dos resultados.
"""

import json
import logging

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from src.config import settings

logger = logging.getLogger(__name__)


ANSWER_PROMPT = """Você é um assistente que responde perguntas sobre dados.

O usuário fez a seguinte pergunta:
{question}

A query SQL executada foi:
{sql}

Os resultados obtidos foram:
{results}

Instruções:
1. Responda em português de forma clara e direta
2. Use os dados para formular a resposta
3. Se houver números, formate-os adequadamente (R$ para valores, % para percentuais)
4. Se não houver resultados, diga que não foram encontrados dados
5. Seja conciso mas completo

Resposta:"""


NO_DATA_PROMPT = """O usuário perguntou: "{question}"

A consulta foi executada mas não retornou resultados.

Gere uma resposta educada informando que não foram encontrados dados para esta consulta.

Resposta:"""


class AnswerGenerator:
    """Gera respostas em linguagem natural."""
    
    def __init__(self, model: str = None):
        self.model = model or settings.default_model
        self.llm = ChatOpenAI(
            model=self.model,
            temperature=0.3,  # Um pouco de criatividade na resposta
            api_key=settings.openai_api_key
        )
        
        self.prompt = ChatPromptTemplate.from_template(ANSWER_PROMPT)
        self.no_data_prompt = ChatPromptTemplate.from_template(NO_DATA_PROMPT)
        self.parser = StrOutputParser()
    
    def generate(self, question: str, sql: str, results: list) -> str:
        """
        Gera resposta natural a partir dos resultados.
        
        Args:
            question: Pergunta original
            sql: Query SQL executada
            results: Lista de dicts com resultados
            
        Returns:
            Resposta em linguagem natural
        """
        if not results:
            return self._generate_no_data(question)
        
        try:
            # Formata resultados para o prompt
            results_str = self._format_results(results)
            
            chain = self.prompt | self.llm | self.parser
            answer = chain.invoke({
                "question": question,
                "sql": sql,
                "results": results_str
            })
            
            return answer.strip()
            
        except Exception as e:
            logger.error(f"Erro ao gerar resposta: {e}")
            return self._generate_fallback(results)
    
    def _generate_no_data(self, question: str) -> str:
        """Gera resposta quando não há dados."""
        try:
            chain = self.no_data_prompt | self.llm | self.parser
            return chain.invoke({"question": question})
        except Exception:
            return "Não foram encontrados dados para esta consulta."
    
    def _format_results(self, results: list) -> str:
        """Formata resultados para o prompt."""
        if len(results) <= 10:
            return json.dumps(results, ensure_ascii=False, indent=2)
        else:
            # Para muitos resultados, mostra resumo
            sample = results[:5]
            return (
                f"Total de {len(results)} resultados.\n"
                f"Primeiros 5:\n{json.dumps(sample, ensure_ascii=False, indent=2)}"
            )
    
    def _generate_fallback(self, results: list) -> str:
        """Resposta de fallback."""
        if not results:
            return "Não foram encontrados dados."
        
        count = len(results)
        if count == 1:
            return f"Encontrado 1 resultado: {results[0]}"
        else:
            return f"Encontrados {count} resultados."
