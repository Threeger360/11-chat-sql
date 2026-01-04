"""
💬 Chat with SQL - Interface Streamlit

Execute com: streamlit run app.py
"""

import streamlit as st
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

# Configuração da página
st.set_page_config(
    page_title="Chat with SQL",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS customizado
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #3b82f6;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #60a5fa;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sql-box {
        background-color: #1e293b;
        padding: 1rem;
        border-radius: 0.5rem;
        font-family: monospace;
    }
</style>
""", unsafe_allow_html=True)


def check_setup() -> tuple[bool, str]:
    """Verifica setup."""
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key or not api_key.startswith("sk-"):
        return False, "OPENAI_API_KEY não configurada"
    
    db_path = Path("data/sample.db")
    if not db_path.exists():
        return False, "Banco de dados não encontrado. Execute: python init_db.py"
    
    return True, "Configuração OK"


def init_session_state():
    """Inicializa variáveis de sessão."""
    if "chat_sql" not in st.session_state:
        st.session_state.chat_sql = None
    if "history" not in st.session_state:
        st.session_state.history = []


def get_chat_sql():
    """Retorna instância do ChatSQL."""
    if st.session_state.chat_sql is None:
        try:
            from src.graph import ChatSQL
            st.session_state.chat_sql = ChatSQL()
        except Exception as e:
            st.error(f"Erro ao inicializar: {e}")
            return None
    return st.session_state.chat_sql


def render_sidebar():
    """Renderiza barra lateral."""
    with st.sidebar:
        st.markdown("## ⚙️ Configurações")
        
        # Status
        setup_ok, setup_msg = check_setup()
        if setup_ok:
            st.success(f"✅ {setup_msg}")
        else:
            st.error(f"❌ {setup_msg}")
            if "banco" in setup_msg.lower():
                if st.button("🗄️ Criar Banco de Exemplo"):
                    import subprocess
                    subprocess.run(["python", "init_db.py"])
                    st.rerun()
        
        st.markdown("---")
        
        # Schema
        st.markdown("### 📊 Tabelas Disponíveis")
        
        chat = get_chat_sql()
        if chat:
            try:
                schema = chat.get_schema()
                for table in schema.tables:
                    with st.expander(f"📋 {table.name}"):
                        for col in table.columns:
                            pk = "🔑" if col.primary_key else ""
                            st.write(f"{pk} {col.name} ({col.type})")
            except Exception as e:
                st.warning(f"Erro ao carregar schema: {e}")
        
        st.markdown("---")
        
        # Exemplos
        st.markdown("### 💡 Exemplos de Perguntas")
        
        examples = [
            "Quantos clientes temos?",
            "Qual o produto mais vendido?",
            "Vendas por mês",
            "Top 5 clientes por valor",
            "Produtos com estoque baixo",
        ]
        
        for ex in examples:
            if st.button(ex, key=f"ex_{ex}"):
                st.session_state.example_query = ex
                st.rerun()


def render_main():
    """Renderiza área principal."""
    # Header
    st.markdown('<p class="main-header">💬 Chat with SQL</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Converse com Seu Banco de Dados</p>', unsafe_allow_html=True)
    
    # Input
    default_query = st.session_state.get("example_query", "")
    if default_query:
        del st.session_state.example_query
    
    query = st.text_input(
        "Faça sua pergunta:",
        value=default_query,
        placeholder="Ex: Quantos clientes compraram no último mês?",
        label_visibility="collapsed"
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        submit = st.button("🔍 Consultar", type="primary", use_container_width=True)
    
    if submit and query:
        chat = get_chat_sql()
        if chat:
            with st.spinner("🔄 Processando..."):
                result = chat.query(query)
            
            st.markdown("---")
            
            # SQL Gerado
            with st.expander("🔍 SQL Gerado", expanded=True):
                st.code(result.sql, language="sql")
                
                if result.is_valid:
                    st.success("✅ Query validada")
                else:
                    st.error(f"❌ {result.validation_error}")
            
            # Resultados
            if result.data:
                with st.expander(f"📊 Resultados ({result.row_count} registros)", expanded=True):
                    st.dataframe(result.data, use_container_width=True)
            
            # Resposta
            st.markdown("---")
            st.markdown("### 💬 Resposta")
            st.write(result.answer)
            
            # Histórico
            st.session_state.history.append({
                "question": query,
                "sql": result.sql,
                "answer": result.answer[:100]
            })
    
    # Histórico
    if st.session_state.history:
        st.markdown("---")
        with st.expander("📜 Histórico de Consultas"):
            for i, item in enumerate(reversed(st.session_state.history[-5:])):
                st.markdown(f"**{item['question']}**")
                st.caption(item['sql'][:80] + "...")


def main():
    """Função principal."""
    init_session_state()
    render_sidebar()
    render_main()


if __name__ == "__main__":
    main()
