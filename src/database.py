"""
database.py
Conexão e execução de queries.
"""

import sqlite3
import logging
from typing import List, Optional
from contextlib import contextmanager

from src.config import settings

logger = logging.getLogger(__name__)


class Database:
    """Gerencia conexão com o banco de dados."""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.database_path
        self.db_type = settings.database_type
    
    @contextmanager
    def get_connection(self):
        """Context manager para conexão."""
        conn = None
        try:
            if self.db_type == "sqlite":
                conn = sqlite3.connect(self.db_path)
                conn.row_factory = sqlite3.Row
            yield conn
        finally:
            if conn:
                conn.close()
    
    def execute(self, sql: str, params: tuple = None) -> List[dict]:
        """
        Executa uma query SELECT.
        
        Args:
            sql: Query SQL
            params: Parâmetros opcionais
            
        Returns:
            Lista de dicionários com resultados
        """
        with self.get_connection() as conn:
            try:
                cursor = conn.cursor()
                
                if params:
                    cursor.execute(sql, params)
                else:
                    cursor.execute(sql)
                
                # Converte para lista de dicts
                results = []
                for row in cursor.fetchmany(settings.max_results):
                    results.append(dict(row))
                
                logger.info(f"Query executada: {len(results)} resultados")
                return results
                
            except Exception as e:
                logger.error(f"Erro ao executar query: {e}")
                raise
    
    def execute_raw(self, sql: str) -> None:
        """Executa SQL sem retorno (para setup)."""
        with self.get_connection() as conn:
            conn.executescript(sql)
            conn.commit()
    
    def test_connection(self) -> bool:
        """Testa conexão com o banco."""
        try:
            with self.get_connection() as conn:
                conn.execute("SELECT 1")
            return True
        except Exception as e:
            logger.error(f"Erro de conexão: {e}")
            return False
