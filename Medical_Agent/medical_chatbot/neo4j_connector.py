# neo4j_connector.py - Gestion des connexions Neo4j
from neo4j import GraphDatabase
import streamlit as st
from config import NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD

class Neo4jConnector:
    """Gère les connexions et requêtes Neo4j"""
    
    def __init__(self, uri=NEO4J_URI, username=NEO4J_USERNAME, password=NEO4J_PASSWORD):
        self.driver = GraphDatabase.driver(uri, auth=(username, password))
    
    def verify_connection(self):
        """Vérifie la connexion et les données"""
        try:
            with self.driver.session() as session:
                # Test de connexion
                result = session.run("RETURN 1 as test")
                test = result.single()["test"]
                print(f"✅ Connexion Neo4j OK: {test}")
                
                # Vérifier si la base a des données
                result = session.run("MATCH (p:Patient) RETURN count(p) as count")
                count = result.single()["count"]
                
                return count > 0, count
                
        except Exception as e:
            print(f"❌ Erreur vérification Neo4j: {e}")
            return False, 0
    
    def execute_query(self, cypher_query):
        """Exécuter une requête Cypher"""
        try:
            with self.driver.session() as session:
                result = session.run(cypher_query)
                records = []
                for record in result:
                    records.append(dict(record))
                return records
        except Exception as e:
            print(f"⚠️ Erreur Cypher: {e}")
            return None
    
    def get_statistics(self):
        """Obtenir des statistiques de la base"""
        stats = {}
        try:
            with self.driver.session() as session:
                # Patients
                result = session.run("MATCH (p:Patient) RETURN count(p) as count")
                stats["patients_total"] = result.single()["count"]
                
                # Patients par genre
                result = session.run("MATCH (p:Patient) RETURN p.gender, count(p) as count")
                gender_stats = []
                for record in result:
                    gender_stats.append(f"{record['p.gender']}: {record['count']}")
                stats["gender_distribution"] = ", ".join(gender_stats)
                
                # Diagnostics
                result = session.run("MATCH (d:Diagnosis) RETURN count(d) as count")
                stats["diagnoses_total"] = result.single()["count"]
                
                # Événements lab
                result = session.run("MATCH (e:LabEvent) RETURN count(e) as count")
                stats["labevents_total"] = result.single()["count"]
                
                # Top diagnostics
                result = session.run("""
                MATCH (d:Diagnosis)<-[:HAS_DIAGNOSIS]-(p:Patient)
                WHERE d.short_title IS NOT NULL
                RETURN d.short_title, count(p) as patients
                ORDER BY patients DESC
                LIMIT 5
                """)
                top_diag = []
                for record in result:
                    top_diag.append(f"{record['d.short_title']} ({record['patients']} patients)")
                stats["top_diagnoses"] = "; ".join(top_diag)
                
        except Exception as e:
            print(f"Erreur stats: {e}")
            stats["error"] = str(e)
        
        return stats
    
    def close(self):
        """Fermer la connexion"""
        self.driver.close()
        print("🔌 Connexion Neo4j fermée")