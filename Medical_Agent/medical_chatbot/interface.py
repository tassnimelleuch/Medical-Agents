# interface.py - Interface Streamlit et composants UI
import streamlit as st
import pandas as pd
import plotly.express as px
from medical_rag import MedicalRAGChatbot
from crew_orchestrator import MedicalCrewOrchestrator
from config import APP_TITLE, APP_ICON, APP_LAYOUT, GROQ_API_KEY, LLM_MODEL

class MedicalChatbotApp:
    """Interface Streamlit pour le chatbot médical"""
    def __init__(self):
        st.set_page_config(
            page_title=APP_TITLE,
            page_icon=APP_ICON,
            layout=APP_LAYOUT
        )
        
        # Initialiser le système RAG
        self.rag_system = None
        self.initialize_rag_system()
        
        # Initialiser l'orchestrateur CrewAI si RAG est disponible
        self.crew_orchestrator = None
        if self.rag_system:
            self.crew_orchestrator = MedicalCrewOrchestrator(self.rag_system)
        
        # Initialiser l'état de session
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        if "example_question" not in st.session_state:
            st.session_state.example_question = None
        
        if "show_import_instructions" not in st.session_state:
            st.session_state.show_import_instructions = False
        
        if "chat_mode" not in st.session_state:
            st.session_state.chat_mode = "single"  # "single" ou "crew"
    
    def initialize_rag_system(self):
        """Initialise le système RAG avec gestion d'erreurs"""
        try:
            self.rag_system = MedicalRAGChatbot()
            st.success("✅ Système RAG connecté avec succès")
        except Exception as e:
            st.error(f"❌ Erreur d'initialisation: {e}")
            self.rag_system = None
            
            # Afficher les instructions d'importation
            with st.expander("ℹ️ Comment importer les données?", expanded=True):
                st.markdown("""
                ### Base de données vide détectée!
                
                **Pour importer vos données CSV dans Neo4j:**
                
                1. **Assurez-vous que Neo4j est démarré**
                   ```bash
                   # Si vous utilisez Docker
                   docker run -d \
                     --name neo4j \
                     -p 7474:7474 -p 7687:7687 \
                     -e NEO4J_AUTH=neo4j/root1234 \
                     neo4j:latest
                   ```
                
                2. **Exécutez le script d'importation**
                   ```bash
                   python import_neo4j.py
                   ```
                
                3. **Vérifiez dans Neo4j Browser**
                   - Allez sur: http://localhost:7474
                   - Connectez-vous: neo4j / root1234
                   - Exécutez: `MATCH (p:Patient) RETURN p LIMIT 5`
                
                4. **Rafraîchissez cette page**
                """)
    
    def display_sidebar(self):
        """Afficher la sidebar"""
        with st.sidebar:
            st.title("🏥 Configuration")
            
            # Informations système
            st.subheader("ℹ️ Informations système")
            st.write(f"**Modèle LLM:** {LLM_MODEL}")
            st.write(f"**Base de données:** Neo4j")
            st.write(f"**Architecture:** Graph RAG")
            
            # Afficher les statistiques si disponible
            if self.rag_system:
                try:
                    stats = self.rag_system.get_statistics()
                    st.divider()
                    st.subheader("📊 Statistiques")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Patients", stats.get("patients_total", "N/A"))
                    with col2:
                        st.metric("Diagnostics", stats.get("diagnoses_total", "N/A"))
                    
                    if "gender_distribution" in stats:
                        st.write(f"**Genre:** {stats['gender_distribution']}")
                    
                    if "top_diagnoses" in stats:
                        with st.expander("🏥 Top diagnostics"):
                            st.write(stats["top_diagnoses"])
                    
                except Exception as e:
                    st.warning(f"Impossible de charger les statistiques: {e}")
            
            st.divider()
            
            # Sélecteur de mode chatbot
            st.subheader("🤖 Mode Chatbot")
            
            mode = st.radio(
                "Choisissez le mode:",
                ["💬 Chatbot Simple", "👥 Équipe Médicale (2 chatbots)"],
                index=0 if st.session_state.chat_mode == "single" else 1,
                key="mode_selector"
            )
            
            # Mettre à jour le mode
            new_mode = "single" if mode == "💬 Chatbot Simple" else "crew"
            if new_mode != st.session_state.chat_mode:
                st.session_state.chat_mode = new_mode
            
            # Afficher info mode équipe
            if st.session_state.chat_mode == "crew":
                st.info("""
                **Mode Équipe Médicale:**
                • 🤖 **Chatbot 1**: Analyse des données MIMIC-III
                • 🩺 **Chatbot 2**: Conseils cliniques et recommandations
                • ✅ Synthèse automatique des deux analyses
                """)
            
            st.divider()
            
            # Exemples de questions
            st.subheader("💡 Exemples de questions")
            
            if self.rag_system:
                examples = self.rag_system.get_sample_queries()
            else:
                examples = [
                    "Combien de patients dans la base?",
                    "Patients féminins vs masculins?",
                    "Top diagnostics les plus fréquents",
                    "Analyse des tests de laboratoire",
                    "Statistiques médicales"
                ]
            
            for example in examples[:8]:
                if st.button(f"» {example}", key=f"ex_{hash(example)}", use_container_width=True):
                    st.session_state.example_question = example
                    st.rerun()
            
            st.divider()
            
            # Actions rapides
            st.subheader("⚡ Actions rapides")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🗑️ Effacer", help="Effacer l'historique", use_container_width=True):
                    st.session_state.messages = []
                    st.rerun()
            
            with col2:
                if st.button("🔄 Rafraîchir", help="Rafraîchir la page", use_container_width=True):
                    st.rerun()
            
            # Instructions d'importation
            st.divider()
            if st.button("📥 Instructions d'importation", use_container_width=True):
                st.session_state.show_import_instructions = True
                st.rerun()
            
            st.divider()
            
            # À propos
            st.subheader("📌 À propos")
            st.caption("""
            **Projet IA Santé Numérique**
            - Graph RAG avec Neo4j
            - LLM Groq pour la génération
            - Base de données MIMIC-III
            - Interface Streamlit
            
            **Données:**
            • Patients, diagnostics, tests lab
            • Données réelles anonymisées
            • Pour usage démonstration uniquement
            """)
    
    def _get_spinner_text(self):
        """Retourne le texte du spinner selon le mode"""
        if st.session_state.chat_mode == "single":
            return "🔍 Recherche dans la base médicale..."
        else:
            return "👥 Consultation de l'équipe médicale..."
    
    def display_chat_interface(self):
        """Afficher l'interface de chat"""
        st.title("🤖 Chatbot Médical - Santé Numérique")
        
        # Afficher l'indicateur de mode
        if st.session_state.chat_mode == "single":
            st.caption("💬 Mode Chatbot Simple | Powered by Groq LLM + Neo4j Graph RAG")
        else:
            st.caption("👥 Mode Équipe Médicale | 2 chatbots spécialisés | Powered by CrewAI")
        
        # Afficher les instructions d'importation si demandé
        if st.session_state.get("show_import_instructions", False):
            with st.expander("📥 Instructions d'importation des données", expanded=True):
                st.markdown("""
                ### Pour importer vos données CSV dans Neo4j:
                
                1. **Démarrer Neo4j**
                   ```bash
                   # Avec Docker (recommandé)
                   docker run -d \\
                     --name neo4j \\
                     -p 7474:7474 -p 7687:7687 \\
                     -e NEO4J_AUTH=neo4j/root1234 \\
                     neo4j:latest
                   
                   # Ou avec Neo4j Desktop
                   ```
                
                2. **Exécuter l'importation**
                   ```bash
                   python import_neo4j.py
                   ```
                
                3. **Vérifier l'importation**
                   - Ouvrir: http://localhost:7474
                   - Login: neo4j / root1234
                   - Tester: `MATCH (p:Patient) RETURN p LIMIT 5`
                
                4. **Redémarrer ce chatbot**
                   ```bash
                   streamlit run app.py
                   ```
                """)
                if st.button("Masquer les instructions"):
                    st.session_state.show_import_instructions = False
                    st.rerun()
        
        # Vérifier si le système est prêt
        if not self.rag_system:
            st.error("""
            ❌ Système RAG non initialisé. 
            
            **Causes possibles:**
            1. Neo4j n'est pas démarré
            2. La base de données est vide
            3. Problème de connexion
            
            Vérifiez la sidebar pour les instructions d'importation.
            """)
            return
        
        # Gérer les exemples de questions
        if st.session_state.example_question:
            prompt = st.session_state.example_question
            st.session_state.example_question = None
        else:
            prompt = None
        
        # Afficher l'historique des messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Zone de saisie
        if prompt or (user_input := st.chat_input("Posez votre question médicale...")):
            if not prompt:
                prompt = user_input
            
            # Ajouter le message utilisateur
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            # Afficher le message utilisateur
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Obtenir et afficher la réponse
            with st.chat_message("assistant"):
                with st.spinner(self._get_spinner_text()):
                    try:
                        if st.session_state.chat_mode == "single":
                            # Mode simple: juste le chatbot RAG
                            answer = self.rag_system.ask(prompt)
                        else:
                            # Mode crew: les 2 chatbots
                            answer = self.crew_orchestrator.process_with_two_chatbots(prompt)
                    except Exception as e:
                        answer = f"❌ Erreur: {str(e)}\n\nVérifiez que Neo4j est démarré et contient des données."
                
                # Afficher la réponse
                st.markdown(answer)
                
                # Bouton pour copier
                col1, col2 = st.columns([1, 4])
                with col1:
                    if st.button("📋 Copier", key=f"copy_{len(st.session_state.messages)}"):
                        st.write("✅ Réponse copiée!")
                
                # Indicateur du mode utilisé
                if st.session_state.chat_mode == "crew":
                    with col2:
                        st.caption("👥 Réponse générée par l'équipe médicale (2 chatbots)")
            
            # Ajouter la réponse à l'historique
            st.session_state.messages.append({"role": "assistant", "content": answer})
            
            # Forcer le rafraîchissement pour afficher le nouveau message
            st.rerun()
    
    def display_analytics_dashboard(self):
        """Afficher le tableau de bord analytique"""
        st.header("📈 Tableau de bord médical")
        
        if not self.rag_system:
            st.warning("⚠️ Système non disponible pour les analyses")
            return
        
        # Métriques principales
        st.subheader("📊 Métriques clés")
        
        try:
            stats = self.rag_system.get_statistics()
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("👥 Patients", stats.get("patients_total", "N/A"))
            
            with col2:
                st.metric("🏥 Diagnostics", stats.get("diagnoses_total", "N/A"))
            
            with col3:
                st.metric("🔬 Tests lab", stats.get("labevents_total", "N/A"))
            
            with col4:
                gender_text = stats.get("gender_distribution", "N/A")
                st.metric("⚥ Distribution", gender_text.split(":")[0] if ":" in gender_text else gender_text)
        
        except Exception as e:
            st.error(f"Erreur lors du chargement des métriques: {e}")
        
        st.divider()
        
        # Visualisations
        st.subheader("📈 Visualisations interactives")
        
        col_viz1, col_viz2 = st.columns(2)
        
        with col_viz1:
            if st.button("📊 Distribution par genre", use_container_width=True):
                try:
                    results = self.rag_system.connector.execute_query(
                        "MATCH (p:Patient) RETURN p.gender, count(*) as count"
                    )
                    if results:
                        df = pd.DataFrame(results)
                        fig = px.pie(df, values='count', names='gender',
                                    title="Distribution des patients par genre",
                                    color_discrete_sequence=px.colors.qualitative.Set2)
                        st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Erreur: {e}")
        
        with col_viz2:
            if st.button("🏥 Top diagnostics", use_container_width=True):
                try:
                    query = """
                    MATCH (d:Diagnosis)<-[:HAS_DIAGNOSIS]-(p:Patient)
                    WHERE d.short_title IS NOT NULL
                    RETURN d.short_title, count(p) as patients
                    ORDER BY patients DESC
                    LIMIT 10
                    """
                    results = self.rag_system.connector.execute_query(query)
                    if results:
                        df = pd.DataFrame(results)
                        fig = px.bar(df, x='patients', y='short_title',
                                    title="Top 10 Diagnostics",
                                    orientation='h',
                                    color='patients',
                                    color_continuous_scale='viridis')
                        fig.update_layout(yaxis={'categoryorder':'total ascending'})
                        st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Erreur: {e}")
        
        # Données brutes
        st.divider()
        st.subheader("📄 Exploration des données")
        
        tab1, tab2, tab3 = st.tabs(["👥 Patients", "🏥 Diagnostics", "🔬 Laboratoire"])
        
        with tab1:
            if st.button("Afficher 10 patients", key="btn_patients"):
                try:
                    results = self.rag_system.connector.execute_query("""
                    MATCH (p:Patient)
                    OPTIONAL MATCH (p)-[:HAS_DIAGNOSIS]->(d:Diagnosis)
                    RETURN p.subject_id, p.gender, p.dob, 
                           count(d) as nb_diagnostics
                    ORDER BY p.subject_id
                    LIMIT 10
                    """)
                    if results:
                        df = pd.DataFrame(results)
                        st.dataframe(df, use_container_width=True)
                except Exception as e:
                    st.error(f"Erreur: {e}")
        
        with tab2:
            if st.button("Afficher 10 diagnostics", key="btn_diag"):
                try:
                    results = self.rag_system.connector.execute_query("""
                    MATCH (d:Diagnosis)<-[:HAS_DIAGNOSIS]-(p:Patient)
                    WHERE d.short_title IS NOT NULL
                    RETURN d.icd9_code, d.short_title, count(p) as patient_count
                    ORDER BY patient_count DESC
                    LIMIT 10
                    """)
                    if results:
                        df = pd.DataFrame(results)
                        st.dataframe(df, use_container_width=True)
                except Exception as e:
                    st.error(f"Erreur: {e}")
        
        with tab3:
            if st.button("Afficher 10 tests lab", key="btn_lab"):
                try:
                    results = self.rag_system.connector.execute_query("""
                    MATCH (e:LabEvent)-[:MEASURES]->(l:LabItem)
                    WHERE e.valuenum IS NOT NULL
                    RETURN l.label, e.valuenum, e.value, e.charttime
                    LIMIT 10
                    """)
                    if results:
                        df = pd.DataFrame(results)
                        st.dataframe(df, use_container_width=True)
                except Exception as e:
                    st.error(f"Erreur: {e}")
        
        # Rapports générés
        st.divider()
        st.subheader("📋 Rapports générés")
        
        col_report1, col_report2 = st.columns(2)
        
        with col_report1:
            if st.button("📄 Rapport statistique", use_container_width=True):
                with st.spinner("Génération du rapport..."):
                    try:
                        report_prompt = """
                        Donne-moi un rapport complet des statistiques médicales incluant:
                        1. Nombre total de patients
                        2. Distribution par genre
                        3. Diagnostics les plus fréquents
                        4. Analyses des données disponibles
                        5. Insights cliniques généraux
                        """
                        report = self.rag_system.ask(report_prompt)
                        st.markdown(report)
                    except Exception as e:
                        st.error(f"Erreur: {e}")
        
        with col_report2:
            if st.button("🔍 Analyse des données", use_container_width=True):
                with st.spinner("Analyse en cours..."):
                    try:
                        analysis_prompt = """
                        Analyse les données médicales disponibles et donne:
                        1. Une vue d'ensemble des données
                        2. Les tendances principales
                        3. Les corrélations potentielles
                        4. Les limitations des données
                        5. Suggestions pour des analyses futures
                        """
                        analysis = self.rag_system.ask(analysis_prompt)
                        st.markdown(analysis)
                    except Exception as e:
                        st.error(f"Erreur: {e}")
    
    def display_about_tab(self):
        """Afficher l'onglet À propos"""
        st.header("À propos du projet")
        st.markdown("""
        ## 🏥 Chatbot Médical - Santé Numérique
        
        **Description:**
        Ce projet combine l'intelligence artificielle et les graphes de connaissances pour créer 
        un assistant médical intelligent capable d'analyser des données médicales complexes.
        
        **Architecture:**
        - **Graph RAG**: Combinaison de Neo4j (graphes) et de LLMs
        - **LLM**: Groq (llama-3.1-8b-instant) pour la génération
        - **Base de données**: Neo4j avec données MIMIC-III
        - **Interface**: Streamlit pour l'interaction utilisateur
        
        **Fonctionnalités:**
        1. 💬 **Chat intelligent**: Questions-réponses médicales
        2. 👥 **Équipe IA**: 2 chatbots spécialisés (CrewAI)
        3. 🔍 **Recherche contextuelle**: Basée sur les données réelles
        4. 📊 **Analytique**: Visualisations et statistiques
        5. 🏥 **Expertise médicale**: Réponses professionnelles
        
        **Modes disponibles:**
        - **💬 Chatbot Simple**: Analyse des données MIMIC-III
        - **👥 Équipe Médicale**: 2 chatbots (données + conseils)
        
        **Technologies utilisées:**
        - Python 3.9+
        - Streamlit pour l'interface
        - Neo4j pour la base de données graphe
        - Groq API pour les LLMs
        - Plotly pour les visualisations
        
        **Base de données MIMIC-III:**
        Données réelles anonymisées incluant:
        - Patients hospitalisés
        - Diagnostics (codes ICD-9)
        - Résultats de laboratoire
        - Données démographiques
        
        **Avertissement:**
        Ce projet est une démonstration technique. 
        Les informations fournies ne constituent pas un avis médical.
        """)
        
        # Information de configuration
        from config import NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD, LLM_MODEL
        with st.expander("🔧 Configuration technique", expanded=False):
            st.code(f"""
            # Variables d'environnement (.env)
            NEO4J_URI = {NEO4J_URI}
            NEO4J_USERNAME = {NEO4J_USERNAME}
            NEO4J_PASSWORD = {'***' if NEO4J_PASSWORD else 'Non configuré'}
            GROQ_API_KEY = {'Configuré' if GROQ_API_KEY else 'Non configuré'}
            LLM_MODEL = {LLM_MODEL}
            """)
        
        # Instructions d'utilisation
        with st.expander("📖 Guide d'utilisation complet", expanded=False):
            st.markdown("""
            ### Comment utiliser le chatbot:
            
            1. **Importation des données** (première utilisation)
               ```bash
               # Assurez-vous que Neo4j est démarré
               python import_neo4j.py
               ```
            
            2. **Choisissez le mode** dans la sidebar
               - 💬 **Chatbot Simple**: Pour l'analyse directe des données
               - 👥 **Équipe Médicale**: Pour données + conseils cliniques
            
            3. **Posez des questions** dans l'onglet Chat
               - Utilisez les exemples dans la sidebar
               - Ou tapez vos propres questions
            
            4. **Explorez les données** dans l'onglet Analytics
               - Visualisations interactives
               - Exploration des données brutes
               - Génération de rapports
            
            ### Exemples de questions:
            - "Combien de patients féminins?"
            - "Quels sont les diagnostics les plus fréquents?"
            - "Donne les informations du patient 10006"
            - "Analyse des tests de laboratoire"
            - "Y a-t-il des patients avec diabète?"
            
            ### Mode Équipe Médicale (2 chatbots):
            1. 🤖 **Chatbot 1**: Analyse les données MIMIC-III
            2. 🩺 **Chatbot 2**: Donne conseils cliniques et recommandations
            3. ✅ **Synthèse**: Combine automatiquement les deux analyses
            
            ### Dépannage:
            - **Base vide**: Exécutez `python import_neo4j.py`
            - **Neo4j non démarré**: Lancez Neo4j (Docker ou Desktop)
            - **Erreurs Cypher**: Le système essaie de générer des requêtes valides
            - **Erreur tokens**: Le système limite automatiquement les réponses
            """)
    
    def run(self):
        """Exécuter l'application"""
        self.display_sidebar()
        
        # Onglets principaux
        tab_chat, tab_analytics, tab_about = st.tabs(["💬 Chat médical", "📊 Analytics", "ℹ️ À propos"])
        
        with tab_chat:
            self.display_chat_interface()
        
        with tab_analytics:
            self.display_analytics_dashboard()
        
        with tab_about:
            self.display_about_tab()