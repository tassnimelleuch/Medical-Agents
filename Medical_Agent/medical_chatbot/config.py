# config.py - Configuration du projet
import os
from dotenv import load_dotenv

load_dotenv()

# Configuration Neo4j
NEO4J_URI = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "root1234")

# Configuration Groq
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")

# Configuration de l'application
APP_TITLE = "Chatbot Médical - Santé Numérique"
APP_ICON = "🏥"
APP_LAYOUT = "wide"