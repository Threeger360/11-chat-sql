"""
models.py
Schemas Pydantic para o Chat with SQL.
"""

from typing import List, Optional, Any
from pydantic import BaseModel, Field


class ColumnInfo(BaseModel):
    """Informação de uma coluna."""
    name: str
    type: str
    nullable: bool = True
    primary_key: bool = False


class TableInfo(BaseModel):
    """Informação de uma tabela."""
    name: str
    columns: List[ColumnInfo] = Field(default_factory=list)


class SchemaInfo(BaseModel):
    """Schema completo do banco."""
    tables: List[TableInfo] = Field(default_factory=list)
    schema_string: str = ""


class SQLQuery(BaseModel):
    """Query SQL gerada."""
    sql: str
    is_valid: bool = False
    validation_error: str = ""


class QueryResult(BaseModel):
    """Resultado completo de uma query."""
    
    # Input
    question: str
    
    # SQL
    sql: str = ""
    is_valid: bool = False
    validation_error: str = ""
    
    # Execution
    data: List[dict] = Field(default_factory=list)
    row_count: int = 0
    execution_error: str = ""
    
    # Answer
    answer: str = ""
    
    # Metadata
    schema_used: str = ""


class ChatState(BaseModel):
    """Estado do grafo."""
    question: str
    schema_info: Optional[SchemaInfo] = None
    sql: str = ""
    is_valid: bool = False
    validation_error: str = ""
    data: List[dict] = Field(default_factory=list)
    answer: str = ""
    error: Optional[str] = None
    
    class Config:
        arbitrary_types_allowed = True
