import time
import subprocess
import sys

def launch():
    while True:
        print(f"\n🚀 --- Lancement du cycle de transformation : {time.ctime()} ---")
        
        try:
            # 1. Passage Bronze -> Silver
            print("⏳ Nettoyage des données (Bronze to Silver)...")
            subprocess.run([sys.executable, "transformation/bronze_to_silver.py"], check=True)
            
            # 2. Passage Silver -> Gold
            print("⏳ Agrégation des statistiques (Silver to Gold)...")
            subprocess.run([sys.executable, "transformation/silver_to_gold.py"], check=True)
            
            print("✅ Succès ! Dashboard mis à jour dans PostgreSQL.")
        
        except subprocess.CalledProcessError as e:
            print(f"❌ Erreur lors de l'exécution : {e}")
        
        print("😴 Prochaine mise à jour dans 5 minutes (Appuyez sur Ctrl+C pour arrêter)...")
        time.sleep(300)

if __name__ == "__main__":
    launch()