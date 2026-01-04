"""
schema_inspector.py
Extrai e formata schema do banco de dados.
"""

import sqlite3
import logging
from typing import List

from src.config import settings
from src.models import TableInfo, ColumnInfo, SchemaInfo

logger = logging.getLogger(__name__)


class SchemaInspector:
    """Inspeciona e extrai schema do banco."""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.database_path
        self._schema_cache: SchemaInfo = None
    
    def get_tables(self) -> List[str]:
        """Retorna lista de tabelas."""
        conn = sqlite3.connect(self.db_path)
        try:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
            return [row[0] for row in cursor.fetchall()]
        finally:
            conn.close()
    
    def get_columns(self, table: str) -> List[ColumnInfo]:
        """Retorna colunas de uma tabela."""
        conn = sqlite3.connect(self.db_path)
        try:
            cursor = conn.execute(f"PRAGMA table_info({table})")
            columns = []
            for row in cursor.fetchall():
                columns.append(ColumnInfo(
                    name=row[1],
                    type=row[2] or "TEXT",
                    nullable=not row[3],
                    primary_key=bool(row[5])
                ))
            return columns
        finally:
            conn.close()
    
    def get_foreign_keys(self, table: str) -> List[dict]:
        """Retorna foreign keys de uma tabela."""
        conn = sqlite3.connect(self.db_path)
        try:
            cursor = conn.execute(f"PRAGMA foreign_key_list({table})")
            fks = []
            for row in cursor.fetchall():
                fks.append({
                    "from_column": row[3],
                    "to_table": row[2],
                    "to_column": row[4]
                })
            return fks
        finally:
            conn.close()
    
    def get_schema(self) -> SchemaInfo:
        """Retorna schema completo."""
        if self._schema_cache:
            return self._schema_cache
        
        tables = []
        for table_name in self.get_tables():
            columns = self.get_columns(table_name)
            tables.append(TableInfo(name=table_name, columns=columns))
        
        schema_string = self._format_schema_string(tables)
        
        self._schema_cache = SchemaInfo(
            tables=tables,
            schema_string=schema_string
        )
        
        return self._schema_cache
    
    def _format_schema_string(self, tables: List[TableInfo]) -> str:
        """Formata schema como DDL para o prompt."""
        ddl_parts = []
        
        for table in tables:
            cols_str = []
            for col in table.columns:
                col_def = f"  {col.name} {col.type}"
                if col.primary_key:
                    col_def += " PRIMARY KEY"
                if not col.nullable:
                    col_def += " NOT NULL"
                cols_str.append(col_def)
            
            ddl = f"CREATE TABLE {table.name} (\n"
            ddl += ",\n".join(cols_str)
            ddl += "\n);"
            ddl_parts.append(ddl)
        
        return "\n\n".join(ddl_parts)
    
    def get_sample_data(self, table: str, limit: int = 3) -> List[dict]:
        """Retorna amostra de dados de uma tabela."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            cursor = conn.execute(f"SELECT * FROM {table} LIMIT {limit}")
            return [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
    
    def invalidate_cache(self):
        """Invalida cache do schema."""
        self._schema_cache = None
