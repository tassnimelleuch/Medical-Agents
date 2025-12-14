# app.py - Application principale Streamlit
import streamlit as st
import plotly.express as px
import pandas as pd
from groq import Groq
from neo4j import GraphDatabase
from interface import MedicalChatbotApp
from config import GROQ_API_KEY, LLM_MODEL

def main():
    """Point d'entrée principal de l'application"""
    # Vérifier les dépendances
    try:
        # Tester les imports
        import plotly
        from groq import Groq
        from neo4j import GraphDatabase
        
        print("=" * 60)
        print("🚀 DÉMARRAGE DU CHATBOT MÉDICAL AVEC CREWAI")
        print("=" * 60)
        
        # Vérifier la clé Groq
        if not GROQ_API_KEY:
            print("❌ GROQ_API_KEY manquante dans .env")
            st.error("❌ GROQ_API_KEY manquante dans le fichier .env")
        else:
            # Tester la connexion Groq
            try:
                client = Groq(api_key=GROQ_API_KEY)
                test = client.chat.completions.create(
                    messages=[{"role": "user", "content": "Test"}],
                    model=LLM_MODEL,
                    max_tokens=5
                )
                print(f"✅ Connexion Groq OK (Modèle: {LLM_MODEL})")
            except Exception as e:
                print(f"❌ Erreur connexion Groq: {e}")
                st.warning(f"Problème avec Groq API: {e}")
        
        # Lancer l'application
        app = MedicalChatbotApp()
        app.run()
        
    except ImportError as e:
        print(f"❌ Dépendances manquantes: {e}")
        print("\n📦 Installez avec:")
        print("pip install streamlit plotly pandas groq neo4j python-dotenv langchain-core")
        st.error(f"""
        ❌ Dépendances manquantes: {e}
        
        Installez les dépendances:
        ```bash
        pip install streamlit plotly pandas groq neo4j python-dotenv langchain-core
        ```
        """)
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        print("\n🔧 Vérifiez votre configuration dans le fichier .env")
        st.error(f"""
        ❌ Erreur critique: {e}
        
        Vérifiez:
        1. Que Neo4j est démarré
        2. Vos identifiants dans .env
        3. Que les fichiers CSV sont dans le dossier data/
        """)

if __name__ == "__main__":
    main()