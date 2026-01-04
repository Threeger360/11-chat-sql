"""
sql_validator.py
Valida queries SQL para segurança.
"""

import re
import logging
from typing import Tuple

logger = logging.getLogger(__name__)


# Keywords que indicam operações perigosas
BLOCKED_KEYWORDS = [
    "DROP", "DELETE", "UPDATE", "INSERT",
    "TRUNCATE", "ALTER", "CREATE", "REPLACE",
    "GRANT", "REVOKE", "EXEC", "EXECUTE",
    "MERGE", "CALL", "PREPARE"
]

# Padrões de SQL injection
INJECTION_PATTERNS = [
    r"--",           # Comentário SQL
    r";--",          # Statement + comentário
    r"/\*",          # Comentário bloco início
    r"\*/",          # Comentário bloco fim
    r"@@",           # Variáveis de sistema
    r"xp_",          # Extended procedures
    r"sp_",          # System procedures
    r"0x[0-9a-f]+",  # Hex encoding
]


class SQLValidator:
    """Valida queries SQL antes de executar."""
    
    def __init__(self):
        self.blocked_keywords = BLOCKED_KEYWORDS
        self.injection_patterns = [re.compile(p, re.I) for p in INJECTION_PATTERNS]
    
    def validate(self, sql: str) -> Tuple[bool, str]:
        """
        Valida uma query SQL.
        
        Args:
            sql: Query SQL para validar
            
        Returns:
            Tupla (is_valid, message)
        """
        if not sql or not sql.strip():
            return False, "Query vazia"
        
        sql_upper = sql.upper().strip()
        
        # 1. Deve começar com SELECT
        if not sql_upper.startswith("SELECT"):
            return False, "Apenas queries SELECT são permitidas"
        
        # 2. Checa keywords bloqueadas
        for keyword in self.blocked_keywords:
            # Busca keyword como palavra completa
            pattern = r'\b' + keyword + r'\b'
            if re.search(pattern, sql_upper):
                return False, f"Operação não permitida: {keyword}"
        
        # 3. Checa padrões de injection
        for pattern in self.injection_patterns:
            if pattern.search(sql):
                return False, "Padrão de SQL injection detectado"
        
        # 4. Checa múltiplos statements
        statements = [s.strip() for s in sql.split(";") if s.strip()]
        if len(statements) > 1:
            return False, "Múltiplos statements não são permitidos"
        
        # 5. Checa subqueries com operações perigosas
        if self._has_dangerous_subquery(sql_upper):
            return False, "Subquery com operação não permitida"
        
        logger.info("Query validada com sucesso")
        return True, "OK"
    
    def _has_dangerous_subquery(self, sql: str) -> bool:
        """Verifica se há subqueries com operações perigosas."""
        # Remove a parte principal do SELECT
        # Procura por operações em subqueries
        parens_content = re.findall(r'\(([^)]+)\)', sql)
        
        for content in parens_content:
            for keyword in ["INSERT", "UPDATE", "DELETE", "DROP"]:
                if keyword in content:
                    return True
        
        return False
    
    def sanitize(self, sql: str) -> str:
        """
        Tenta sanitizar uma query (use com cuidado).
        
        Args:
            sql: Query para sanitizar
            
        Returns:
            Query sanitizada
        """
        # Remove comentários
        sql = re.sub(r'--.*$', '', sql, flags=re.MULTILINE)
        sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)
        
        # Remove múltiplos espaços
        sql = re.sub(r'\s+', ' ', sql)
        
        return sql.strip()
