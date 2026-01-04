# Chat with SQL - Makefile

.PHONY: install setup init-db app test clean help

install:
	pip install -r requirements.txt

setup:
	python verify_setup.py

init-db:
	python init_db.py

app:
	streamlit run app.py

test:
	pytest tests/ -v

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache/ .cache/ 2>/dev/null || true

help:
	@echo "make install  - Instalar dependências"
	@echo "make init-db  - Criar banco de exemplo"
	@echo "make app      - Executar Streamlit"
	@echo "make test     - Executar testes"
