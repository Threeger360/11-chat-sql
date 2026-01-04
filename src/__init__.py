"""
💬 Chat with SQL

Converse com bancos de dados em linguagem natural.
"""

__version__ = "1.0.0"

from src.config import settings
from src.models import QueryResult, SQLQuery
from src.database import Database
from src.schema_inspector import SchemaInspector
from src.text_to_sql import TextToSQL
from src.sql_validator import SQLValidator
from src.answer_generator import AnswerGenerator
from src.graph import ChatSQL, create_chat_sql

__all__ = [
    "settings",
    "QueryResult",
    "SQLQuery",
    "Database",
    "SchemaInspector",
    "TextToSQL",
    "SQLValidator",
    "AnswerGenerator",
    "ChatSQL",
    "create_chat_sql",
]
