"""
graph.py
Orquestração do Chat with SQL com LangGraph.
"""

from typing import TypedDict, Optional, List
from langgraph.graph import StateGraph, END, START
import logging

from src.config import settings
from src.models import QueryResult, SchemaInfo
from src.database import Database
from src.schema_inspector import SchemaInspector
from src.text_to_sql import TextToSQL
from src.sql_validator import SQLValidator
from src.answer_generator import AnswerGenerator

logger = logging.getLogger(__name__)


class GraphState(TypedDict):
    """Estado do grafo."""
    question: str
    schema_string: str
    sql: str
    is_valid: bool
    validation_error: str
    data: List[dict]
    row_count: int
    answer: str
    error: Optional[str]


class ChatSQL:
    """Chat com banco de dados SQL."""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.database_path
        
        self.database = Database(self.db_path)
        self.inspector = SchemaInspector(self.db_path)
        self.text_to_sql = TextToSQL()
        self.validator = SQLValidator()
        self.answer_generator = AnswerGenerator()
        
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Constrói o grafo de estados."""
        workflow = StateGraph(GraphState)
        
        # Nós
        workflow.add_node("get_schema", self._schema_node)
        workflow.add_node("generate_sql", self._sql_node)
        workflow.add_node("validate_sql", self._validate_node)
        workflow.add_node("execute_sql", self._execute_node)
        workflow.add_node("generate_answer", self._answer_node)
        workflow.add_node("handle_error", self._error_node)
        
        # Fluxo
        workflow.add_edge(START, "get_schema")
        workflow.add_edge("get_schema", "generate_sql")
        workflow.add_edge("generate_sql", "validate_sql")
        
        # Validação condicional
        workflow.add_conditional_edges(
            "validate_sql",
            lambda s: "execute_sql" if s["is_valid"] else "handle_error",
            {
                "execute_sql": "execute_sql",
                "handle_error": "handle_error"
            }
        )
        
        workflow.add_edge("execute_sql", "generate_answer")
        workflow.add_edge("generate_answer", END)
        workflow.add_edge("handle_error", END)
        
        return workflow.compile()
    
    def _schema_node(self, state: GraphState) -> dict:
        """Obtém schema do banco."""
        try:
            schema = self.inspector.get_schema()
            return {"schema_string": schema.schema_string}
        except Exception as e:
            return {"error": f"Erro ao obter schema: {e}"}
    
    def _sql_node(self, state: GraphState) -> dict:
        """Gera SQL a partir da pergunta."""
        try:
            sql = self.text_to_sql.generate(
                state["question"],
                state["schema_string"]
            )
            return {"sql": sql}
        except Exception as e:
            return {"error": f"Erro ao gerar SQL: {e}"}
    
    def _validate_node(self, state: GraphState) -> dict:
        """Valida o SQL gerado."""
        is_valid, message = self.validator.validate(state["sql"])
        return {
            "is_valid": is_valid,
            "validation_error": "" if is_valid else message
        }
    
    def _execute_node(self, state: GraphState) -> dict:
        """Executa a query no banco."""
        try:
            # Remove ponto e vírgula final para execução
            sql = state["sql"].rstrip(";")
            data = self.database.execute(sql)
            return {
                "data": data,
                "row_count": len(data)
            }
        except Exception as e:
            return {
                "data": [],
                "error": f"Erro ao executar query: {e}"
            }
    
    def _answer_node(self, state: GraphState) -> dict:
        """Gera resposta em linguagem natural."""
        answer = self.answer_generator.generate(
            state["question"],
            state["sql"],
            state["data"]
        )
        return {"answer": answer}
    
    def _error_node(self, state: GraphState) -> dict:
        """Trata erros."""
        error = state.get("validation_error") or state.get("error", "Erro desconhecido")
        return {"answer": f"Não foi possível processar: {error}"}
    
    def query(self, question: str) -> QueryResult:
        """
        Processa uma pergunta.
        
        Args:
            question: Pergunta em linguagem natural
            
        Returns:
            QueryResult com SQL, dados e resposta
        """
        initial_state: GraphState = {
            "question": question,
            "schema_string": "",
            "sql": "",
            "is_valid": False,
            "validation_error": "",
            "data": [],
            "row_count": 0,
            "answer": "",
            "error": None
        }
        
        result = self.graph.invoke(initial_state)
        
        return QueryResult(
            question=question,
            sql=result.get("sql", ""),
            is_valid=result.get("is_valid", False),
            validation_error=result.get("validation_error", ""),
            data=result.get("data", []),
            row_count=result.get("row_count", 0),
            answer=result.get("answer", ""),
            schema_used=result.get("schema_string", "")[:500]
        )
    
    def get_schema(self) -> SchemaInfo:
        """Retorna schema do banco."""
        return self.inspector.get_schema()
    
    def test_connection(self) -> bool:
        """Testa conexão com o banco."""
        return self.database.test_connection()


def create_chat_sql(db_path: str = None) -> ChatSQL:
    """Factory function."""
    return ChatSQL(db_path)
