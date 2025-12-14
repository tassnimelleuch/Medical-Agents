# utils.py - Fonctions utilitaires
import re
import pandas as pd

def clean_cypher_query(query):
    """Nettoie une requête Cypher"""
    query = query.strip()
    if "```" in query:
        match = re.search(r'```(?:cypher)?\s*(.*?)\s*```', query, re.DOTALL)
        if match:
            query = match.group(1).strip()
    return query

def fix_common_cypher_errors(query):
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

def format_results_for_display(results, max_results=5):
    """Formate les résultats pour l'affichage"""
    if not results:
        return "Aucune donnée trouvée."
    
    df = pd.DataFrame(results)
    return df.head(max_results)