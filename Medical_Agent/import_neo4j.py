# import_neo4j.py
import pandas as pd
from neo4j import GraphDatabase
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

class Neo4jImporter:
    def __init__(self):
        """Initialise la connexion à Neo4j"""
        self.driver = GraphDatabase.driver(
            os.getenv("NEO4J_URI", "neo4j://localhost:7687"),
            auth=(
                os.getenv("NEO4J_USERNAME", "neo4j"),
                os.getenv("NEO4J_PASSWORD", "root1234")
            )
        )
        print(f"✅ Connecté à Neo4j: {os.getenv('NEO4J_URI')}")
    
    def clear_database(self):
        """Efface toutes les données existantes"""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
        print("🗑️ Base de données vidée")
    
    def import_patients(self, csv_path="data/PATIENTS.csv"):
        """Importe les patients"""
        print(f"📥 Chargement de {csv_path}...")
        df = pd.read_csv(csv_path)
        
        # Nettoyage et conversion
        df['dob'] = pd.to_datetime(df['dob'], errors='coerce')
        
        with self.driver.session() as session:
            for idx, row in df.iterrows():
                session.run("""
                CREATE (p:Patient {
                    patient_id: $subject_id,
                    subject_id: $subject_id,
                    gender: $gender,
                    dob: $dob,
                    dod: $dod,
                    dod_hosp: $dod_hosp,
                    dod_ssn: $dod_ssn,
                    expire_flag: $expire_flag
                })
                """, {
                    "subject_id": int(row['subject_id']),
                    "gender": str(row['gender']),
                    "dob": str(row['dob']) if pd.notna(row['dob']) else None,
                    "dod": str(row['dod']) if 'dod' in row and pd.notna(row['dod']) else None,
                    "dod_hosp": str(row['dod_hosp']) if 'dod_hosp' in row and pd.notna(row['dod_hosp']) else None,
                    "dod_ssn": str(row['dod_ssn']) if 'dod_ssn' in row and pd.notna(row['dod_ssn']) else None,
                    "expire_flag": int(row['expire_flag']) if 'expire_flag' in row and pd.notna(row['expire_flag']) else None
                })
                
                if idx % 100 == 0:
                    print(f"  Patient {idx}/{len(df)} importé")
        
        print(f"✅ {len(df)} patients importés")
    
    def import_diagnoses(self, csv_path="data/DIAGNOSES_ICD.csv"):
        """Importe les diagnostics"""
        print(f"📥 Chargement de {csv_path}...")
        df = pd.read_csv(csv_path)
        
        # Charger les descriptions des diagnostics
        d_icd_path = "data/D_ICD_DIAGNOSES.csv"
        if os.path.exists(d_icd_path):
            d_icd = pd.read_csv(d_icd_path)
            # Fusionner pour obtenir les titres
            df = pd.merge(df, d_icd, on='icd9_code', how='left')
        else:
            print("⚠️ Fichier D_ICD_DIAGNOSES.csv non trouvé")
            df['short_title'] = 'Diagnostic ' + df['icd9_code'].astype(str)
            df['long_title'] = 'Diagnostic ' + df['icd9_code'].astype(str)
        
        with self.driver.session() as session:
            for idx, row in df.iterrows():
                # Créer le diagnostic s'il n'existe pas
                session.run("""
                MERGE (d:Diagnosis {
                    icd9_code: $icd9_code
                })
                ON CREATE SET 
                    d.short_title = $short_title,
                    d.long_title = $long_title,
                    d.seq_num = $seq_num
                """, {
                    "icd9_code": str(row['icd9_code']),
                    "short_title": str(row.get('short_title', f"Diagnostic {row['icd9_code']}")),
                    "long_title": str(row.get('long_title', f"Diagnostic {row['icd9_code']}")),
                    "seq_num": int(row['seq_num']) if 'seq_num' in row and pd.notna(row['seq_num']) else 1
                })
                
                # Créer la relation avec le patient
                session.run("""
                MATCH (p:Patient {subject_id: $subject_id})
                MATCH (d:Diagnosis {icd9_code: $icd9_code})
                MERGE (p)-[r:HAS_DIAGNOSIS]->(d)
                SET r.seq_num = $seq_num
                """, {
                    "subject_id": int(row['subject_id']),
                    "icd9_code": str(row['icd9_code']),
                    "seq_num": int(row['seq_num']) if 'seq_num' in row and pd.notna(row['seq_num']) else 1
                })
                
                if idx % 100 == 0:
                    print(f"  Diagnostic {idx}/{len(df)} importé")
        
        print(f"✅ {len(df)} diagnostics importés")
    
    def import_lab_events(self, csv_path="data/LABEVENTS.csv", limit=2000):
        """Importe les événements de laboratoire"""
        print(f"📥 Chargement de {csv_path}...")
        df = pd.read_csv(csv_path, nrows=limit)  # Limiter pour la démo
        
        # Charger D_LABITEMS si disponible
        d_labitems_path = "data/D_LABITEMS.csv"
        if os.path.exists(d_labitems_path):
            d_labitems = pd.read_csv(d_labitems_path)
            itemid_to_label = dict(zip(d_labitems['itemid'], d_labitems['label']))
            itemid_to_fluid = dict(zip(d_labitems['itemid'], d_labitems.get('fluid', '')))
            itemid_to_category = dict(zip(d_labitems['itemid'], d_labitems.get('category', '')))
        else:
            print("⚠️ Fichier D_LABITEMS.csv non trouvé")
            itemid_to_label = {}
            itemid_to_fluid = {}
            itemid_to_category = {}
        
        with self.driver.session() as session:
            for idx, row in df.iterrows():
                itemid = int(row['itemid'])
                
                # Créer l'item de lab
                session.run("""
                MERGE (l:LabItem {
                    itemid: $itemid
                })
                ON CREATE SET 
                    l.label = $label,
                    l.fluid = $fluid,
                    l.category = $category,
                    l.loinc_code = $loinc_code
                """, {
                    "itemid": itemid,
                    "label": itemid_to_label.get(itemid, f"Test {itemid}"),
                    "fluid": itemid_to_fluid.get(itemid, "Unknown"),
                    "category": itemid_to_category.get(itemid, "Unknown"),
                    "loinc_code": str(row.get('loinc_code', '')) if 'loinc_code' in row else None
                })
                
                # Créer l'événement de lab
                session.run("""
                CREATE (e:LabEvent {
                    labevent_id: $labevent_id,
                    itemid: $itemid,
                    charttime: $charttime,
                    value: $value,
                    valuenum: $valuenum,
                    valueuom: $valueuom,
                    flag: $flag
                })
                """, {
                    "labevent_id": int(row.get('labevent_id', idx)),
                    "itemid": itemid,
                    "charttime": str(row['charttime']) if pd.notna(row.get('charttime')) else None,
                    "value": str(row['value']) if pd.notna(row.get('value')) else None,
                    "valuenum": float(row['valuenum']) if pd.notna(row.get('valuenum')) else None,
                    "valueuom": str(row.get('valueuom', '')) if pd.notna(row.get('valueuom', '')) else None,
                    "flag": str(row.get('flag', '')) if pd.notna(row.get('flag', '')) else None
                })
                
                # Créer les relations
                session.run("""
                MATCH (p:Patient {subject_id: $subject_id})
                MATCH (e:LabEvent {labevent_id: $labevent_id})
                MATCH (l:LabItem {itemid: $itemid})
                MERGE (p)-[:HAS_LAB_EVENT]->(e)
                MERGE (e)-[:MEASURES]->(l)
                """, {
                    "subject_id": int(row['subject_id']),
                    "labevent_id": int(row.get('labevent_id', idx)),
                    "itemid": itemid
                })
                
                if idx % 500 == 0:
                    print(f"  Événement lab {idx}/{len(df)} importé")
        
        print(f"✅ {len(df)} événements lab importés")
    
    def create_indexes(self):
        """Crée les index pour optimiser les requêtes"""
        with self.driver.session() as session:
            indexes = [
                "CREATE INDEX patient_id IF NOT EXISTS FOR (p:Patient) ON (p.patient_id)",
                "CREATE INDEX patient_subject_id IF NOT EXISTS FOR (p:Patient) ON (p.subject_id)",
                "CREATE INDEX diagnosis_icd9 IF NOT EXISTS FOR (d:Diagnosis) ON (d.icd9_code)",
                "CREATE INDEX labitem_itemid IF NOT EXISTS FOR (l:LabItem) ON (l.itemid)",
                "CREATE INDEX gender IF NOT EXISTS FOR (p:Patient) ON (p.gender)"
            ]
            
            for idx_query in indexes:
                try:
                    session.run(idx_query)
                    print(f"✅ Index créé: {idx_query[:50]}...")
                except Exception as e:
                    print(f"⚠️ Erreur création index: {e}")
    
    def run_full_import(self):
        """Exécute l'importation complète"""
        print("🚀 DÉBUT DE L'IMPORTATION NEO4J")
        print("=" * 50)
        
        try:
            # 1. Vider la base
            self.clear_database()
            
            # 2. Importer les données
            self.import_patients()
            self.import_diagnoses()
            self.import_lab_events()
            
            # 3. Créer les index
            self.create_indexes()
            
            # 4. Vérification finale
            self.verify_import()
            
        except Exception as e:
            print(f"❌ Erreur lors de l'importation: {e}")
            raise
    
    def verify_import(self):
        """Vérifie que l'importation s'est bien passée"""
        print("\n📊 VÉRIFICATION DE L'IMPORTATION")
        print("-" * 30)
        
        with self.driver.session() as session:
            queries = [
                ("Patients", "MATCH (p:Patient) RETURN count(p) as count"),
                ("Diagnostics", "MATCH (d:Diagnosis) RETURN count(d) as count"),
                ("LabItems", "MATCH (l:LabItem) RETURN count(l) as count"),
                ("LabEvents", "MATCH (e:LabEvent) RETURN count(e) as count"),
                ("Relations HAS_DIAGNOSIS", "MATCH (p:Patient)-[:HAS_DIAGNOSIS]->(d:Diagnosis) RETURN count(*) as count"),
                ("Relations HAS_LAB_EVENT", "MATCH (p:Patient)-[:HAS_LAB_EVENT]->(e:LabEvent) RETURN count(*) as count")
            ]
            
            for name, query in queries:
                try:
                    result = session.run(query)
                    count = result.single()["count"]
                    print(f"  {name}: {count}")
                except Exception as e:
                    print(f"  {name}: ERREUR - {e}")
    
    def close(self):
        """Ferme la connexion"""
        self.driver.close()
        print("🔌 Connexion Neo4j fermée")

def main():
    """Fonction principale"""
    print("=" * 50)
    print("IMPORTATION DES DONNÉES MÉDICALES DANS NEO4J")
    print("=" * 50)
    
    # Vérifier l'existence des fichiers
    required_files = [
        "data/PATIENTS.csv",
        "data/DIAGNOSES_ICD.csv",
        "data/D_ICD_DIAGNOSES.csv",
        "data/LABEVENTS.csv"
    ]
    
    for file in required_files:
        if not os.path.exists(file):
            print(f"❌ Fichier manquant: {file}")
            return
    
    # Lancer l'importation
    importer = Neo4jImporter()
    
    try:
        importer.run_full_import()
        print("\n" + "=" * 50)
        print("✅ IMPORTATION RÉUSSIE!")
        print("=" * 50)
        print("\n📋 PROCHAINES ÉTAPES:")
        print("1. Ouvrez Neo4j Browser: http://localhost:7474")
        print("2. Connectez-vous avec neo4j/root1234")
        print("3. Exécutez: MATCH (p:Patient) RETURN p LIMIT 5")
        print("4. Lancez le chatbot: streamlit run chatbot.py")
        
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
    
    finally:
        importer.close()

if __name__ == "__main__":
    main()