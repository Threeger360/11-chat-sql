"""test_chat_sql.py - Testes do Chat with SQL."""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestSQLValidator:
    def test_valid_select(self):
        from src.sql_validator import SQLValidator
        validator = SQLValidator()
        ok, msg = validator.validate("SELECT * FROM clientes")
        assert ok == True
    
    def test_block_drop(self):
        from src.sql_validator import SQLValidator
        validator = SQLValidator()
        ok, msg = validator.validate("DROP TABLE clientes")
        assert ok == False
        assert "DROP" in msg
    
    def test_block_delete(self):
        from src.sql_validator import SQLValidator
        validator = SQLValidator()
        ok, msg = validator.validate("DELETE FROM clientes")
        assert ok == False
    
    def test_block_multiple_statements(self):
        from src.sql_validator import SQLValidator
        validator = SQLValidator()
        ok, msg = validator.validate("SELECT 1; DROP TABLE x")
        assert ok == False


class TestModules:
    def test_imports(self):
        from src.config import settings
        from src.models import QueryResult
        from src.database import Database
        from src.schema_inspector import SchemaInspector
        from src.text_to_sql import TextToSQL
        from src.sql_validator import SQLValidator
        from src.answer_generator import AnswerGenerator
        from src.graph import ChatSQL
        assert True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
