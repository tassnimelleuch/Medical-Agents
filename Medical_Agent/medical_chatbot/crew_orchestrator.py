# crew_orchestrator.py - Orchestrateur CrewAI pour les 2 chatbots
from groq import Groq
from config import GROQ_API_KEY, LLM_MODEL

class MedicalCrewOrchestrator:
    """Orchestrateur simplifié pour les 2 chatbots"""
    
    def __init__(self, medical_rag_chatbot):
        self.rag_chatbot = medical_rag_chatbot
        self.groq_client = Groq(api_key=GROQ_API_KEY)
        self.model = LLM_MODEL
    
    def get_clinical_advice(self, question, data_response):
        """Génère des conseils cliniques basés sur la réponse des données"""
        
        prompt = f"""
        QUESTION ORIGINALE: {question}
        
        RÉPONSE DES DONNÉES MÉDICALES:
        {data_response}
        
        TON RÔLE: Médecin conseiller - Explique les maladies et donne des recommandations
        
        TÂCHE: Fournir des conseils cliniques pratiques basés sur les données ci-dessus
        
        STRUCTURE TA RÉPONSE:
        
        🩺 **EXPLICATION DES MALADIES**
        - Pour chaque diagnostic mentionné, explique en termes simples
        - Signification clinique et implications
        
        📋 **RECOMMANDATIONS D'ACTION**
        - Pour les médecins: examens complémentaires, traitements
        - Pour les patients: modifications mode de vie, surveillance
        - Urgence/priorité des actions
        
        🏥 **PLAN DE SUIVI**
        - Fréquence des consultations
        - Examens de contrôle nécessaires
        - Signes d'alerte à surveiller
        
        💡 **CONSEILS PRATIQUES**
        - Gestion au quotidien
        - Ressources utiles
        - Questions à poser au médecin
        
        Réponds en français de manière claire et professionnelle (MAX 400 mots):
        """
        
        try:
            response = self.groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.2,
                max_tokens=600
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Erreur lors de la génération des conseils: {str(e)}"
    
    def process_with_two_chatbots(self, question):
        """Processus complet avec les 2 chatbots"""
        
        print(f"\n🤖 CHATBOT 1 (RAG): Traitement en cours...")
        
        # Étape 1: Chatbot RAG
        data_response = self.rag_chatbot.ask(question)
        
        print(f"✅ CHATBOT 1 terminé")
        print(f"🤖 CHATBOT 2 (Conseiller): Génération des conseils...")
        
        # Étape 2: Chatbot Conseiller
        clinical_advice = self.get_clinical_advice(question, data_response)
        
        print(f"✅ CHATBOT 2 terminé")
        
        # Combiner les réponses
        combined_response = f"""
🎯 **QUESTION** : {question}

{'═' * 50}
📊 **ANALYSE DES DONNÉES MÉDICALES** (Chatbot 1)
{'═' * 50}

{data_response}

{'═' * 50}
🩺 **CONSEILS CLINIQUES ET RECOMMANDATIONS** (Chatbot 2)  
{'═' * 50}

{clinical_advice}

{'═' * 50}
💡 **SYNTHÈSE** : Ces deux analyses combinées fournissent à la fois les données objectives et leur interprétation pratique pour une prise de décision éclairée.
        """
        
        return combined_response