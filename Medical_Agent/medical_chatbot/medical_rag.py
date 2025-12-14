# medical_rag.py - Système RAG médical
import re
from neo4j_connector import Neo4jConnector
from groq_llm import GroqLLM
from config import GROQ_API_KEY, LLM_MODEL

class MedicalRAGChatbot:
    """Système RAG médical complet"""
    def __init__(self):
        print("🚀 Initialisation du Chatbot Médical RAG...")
        
        # LLM pour génération
        self.llm = GroqLLM(api_key=GROQ_API_KEY, model=LLM_MODEL)
        
        # LLM pour génération Cypher
        self.cypher_llm = GroqLLM(api_key=GROQ_API_KEY, model=LLM_MODEL)
        
        # Connexion Neo4j
        try:
            self.connector = Neo4jConnector()
            
            # Vérifier la connexion et les données
            self.verify_connection()
            
        except Exception as e:
            print(f"❌ Erreur connexion Neo4j: {e}")
            raise
        
        print(f"✅ Système RAG initialisé (Modèle: {LLM_MODEL})")
    
    def verify_connection(self):
        """Vérifie la connexion et les données"""
        is_connected, patient_count = self.connector.verify_connection()
        
        if not is_connected:
            print("❌ Problème de connexion Neo4j")
            raise ConnectionError("Neo4j non connecté")
        
        if patient_count == 0:
            print("⚠️ ATTENTION: La base Neo4j est vide!")
        else:
            print(f"✅ Base contient {patient_count} patients")
    
    def generate_cypher(self, question):
        """Générer une requête Cypher"""
        prompt = f"""
        Tu es un expert Neo4j médical pour la base MIMIC-III.
        
        SCHÉMA EXACT:
        - Patient a: subject_id (NUMÉRIQUE, ex: 10006), gender, dob
        - Diagnosis a: icd9_code, short_title, long_title
        - Relations: (Patient)-[:HAS_DIAGNOSIS]->(Diagnosis)
        
        TRÈS IMPORTANT:
        1. Utilise TOUJOURS 'subject_id' pas 'patient_id'
        2. Pour chercher patient 10006: {{subject_id: 10006}}
        3. Le champ est subject_id dans la base MIMIC-III
        
        QUESTION: {question}
        
        EXEMPLES CORRECTS:
        1. "Donne les diagnostics du patient 10006" → 
           MATCH (p:Patient {{subject_id: 10006}})-[:HAS_DIAGNOSIS]->(d:Diagnosis) 
           RETURN d.icd9_code, d.short_title
           
        2. "Informations patient 10006" →
           MATCH (p:Patient {{subject_id: 10006}}) 
           RETURN p.subject_id, p.gender, p.dob
           
        3. "Tests lab patient 10006" →
           MATCH (p:Patient {{subject_id: 10006}})-[:HAS_LAB_EVENT]->(e:LabEvent)-[:MEASURES]->(l:LabItem)
           RETURN l.label, e.valuenum, e.charttime
           
        Retourne UNIQUEMENT la requête Cypher:
        """
        
        response = self.cypher_llm.invoke(prompt)
        
        # Nettoyer
        response = response.strip()
        if "```" in response:
            match = re.search(r'```(?:cypher)?\s*(.*?)\s*```', response, re.DOTALL)
            if match:
                response = match.group(1).strip()
        
        # CORRECTION AUTOMATIQUE
        response = response.replace("patient_id", "subject_id")
        response = response.replace("'10006'", "10006")
        
        return response
    
    def fix_common_cypher_errors(self, query):
        """Corrige les erreurs courantes dans Cypher"""
        corrections = [
            (r'patient_id\s*:', 'subject_id:'),
            (r'p\.patient_id', 'p.subject_id'),
            (r'Patient\s*{\s*patient_id', 'Patient {subject_id'),
            (r'"10006"', '10006'),
            (r"'10006'", '10006'),
            (r'icd9\s*=', 'icd9_code ='),
        ]
        
        for pattern, replacement in corrections:
            query = re.sub(pattern, replacement, query, flags=re.IGNORECASE)
        
        return query
    
    def execute_query(self, cypher_query):
        """Exécuter une requête Cypher avec correction"""
        # Appliquer corrections avant exécution
        cypher_query = self.fix_common_cypher_errors(cypher_query)
        
        print(f"🔧 Requête Cypher (corrigée): {cypher_query}")
        return self.connector.execute_query(cypher_query)
    
    def format_context_for_llm(self, results):
        """Formater les résultats pour le prompt LLM"""
        if not results:
            return "Aucune donnée trouvée dans la base."
        
        # Optimisation: limiter à 5 résultats pour éviter erreur tokens
        max_results = min(5, len(results))
        
        output = f"📊 DONNÉES TROUVÉES ({max_results} premiers):\n"
        for i, row in enumerate(results[:max_results], 1):
            output += f"\nEnregistrement {i}:\n"
            # Limiter à 3 champs par ligne
            fields = list(row.items())[:3]
            for key, value in fields:
                if value is not None:
                    str_val = str(value)
                    if len(str_val) > 50:
                        str_val = str_val[:50] + "..."
                    output += f"  • {key}: {str_val}\n"
        
        if len(results) > max_results:
            output += f"\n... et {len(results) - max_results} autres enregistrements\n"
        
        return output
    
    def generate_medical_response(self, question, context):
        """Générer une réponse médicale avec LLM"""
        prompt = f"""
        RÔLE: Assistant médical expert
        TÂCHE: Analyser des données médicales et répondre à une question
        
        CONTEXTE DE LA BASE DE DONNÉES:
        {context}
        
        QUESTION DE L'UTILISATEUR:
        {question}
        
        INSTRUCTIONS:
        1. Analyse les données ci-dessus de manière professionnelle
        2. Donne une réponse utile et précise
        3. Interprète les valeurs médicales quand c'est pertinent
        4. Si les données sont insuffisantes, explique pourquoi
        5. Réponds en français avec un style médical
        6. Sois concis pour éviter les erreurs de tokens
        
        FORMAT DE RÉPONSE:
        - Analyse des données trouvées
        - Interprétation médicale
        - Recommandations si applicable
        - Limitations de l'analyse
        
        RÉPONSE MÉDICALE (MAX 300 mots):
        """
        
        return self.llm.invoke(prompt)
    
    def ask(self, question):
        """Pipeline RAG complet"""
        print(f"\n👤 QUESTION: {question}")
        
        # Étape 1: Génération Cypher
        cypher = self.generate_cypher(question)
        print(f"📝 Requête Cypher: {cypher[:100]}...")
        
        # Étape 2: Récupération
        results = self.execute_query(cypher)
        
        if results is None:
            return "❌ Erreur lors de la récupération des données. La requête Cypher peut être incorrecte."
        
        # Étape 3: Génération
        context = self.format_context_for_llm(results)
        
        if not results:
            # Si pas de résultats, le LLM peut quand même répondre
            response = self.llm.invoke(
                f"Question médicale: {question}\n\n"
                "Je n'ai pas trouvé de données spécifiques dans ma base médicale MIMIC-III. "
                "En tant qu'assistant médical, donne une réponse générale et professionnelle (max 200 mots)."
            )
        else:
            # Générer une réponse basée sur les données
            response = self.generate_medical_response(question, context)
        
        # Ajouter les métadonnées
        response += f"\n\n📊 Source: {len(results)} enregistrements trouvés dans la base MIMIC-III"
        
        return response
    
    def get_statistics(self):
        """Obtenir des statistiques de la base"""
        return self.connector.get_statistics()
    
    def get_sample_queries(self):
        """Retourne des exemples de questions basées sur les données disponibles"""
        queries = [
            "Combien de patients dans la base?",
            "Distribution des patients par genre",
            "Top 5 diagnostics les plus fréquents",
            "Donne les diagnostics du patient 10006",
            "Analyse des tests de laboratoire du patient 10017",
            "Patients avec des valeurs de créatinine élevées",
            "Statistiques des tests sanguins",
            "Quels patients ont des problèmes cardiaques?",
            "Répartition des diagnostics par âge",
            "Donne-moi un résumé de la base de données"
        ]
        return queries
    
    def close(self):
        """Fermer les connexions"""
        self.connector.close()