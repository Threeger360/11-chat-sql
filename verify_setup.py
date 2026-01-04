#!/usr/bin/env python3
"""Verifica setup do Chat with SQL."""

import sys
import os
from pathlib import Path

def main():
    print("="*50)
    print("  Chat with SQL - Verificação")
    print("="*50)
    
    # Python
    v = sys.version_info
    print(f"\n✅ Python {v.major}.{v.minor}.{v.micro}")
    
    # Pacotes
    packages = ["langchain", "langchain_openai", "langgraph", "streamlit"]
    for pkg in packages:
        try:
            __import__(pkg.replace("-", "_"))
            print(f"✅ {pkg}")
        except ImportError:
            print(f"❌ {pkg} - pip install {pkg}")
    
    # API Key
    from dotenv import load_dotenv
    load_dotenv()
    if os.getenv("OPENAI_API_KEY", "").startswith("sk-"):
        print("✅ OPENAI_API_KEY")
    else:
        print("❌ OPENAI_API_KEY não configurada")
    
    # Banco
    if Path("data/sample.db").exists():
        print("✅ Banco de dados")
    else:
        print("⚠️  Banco não existe. Execute: python init_db.py")
    
    print("\n" + "="*50)

if __name__ == "__main__":
    main()
