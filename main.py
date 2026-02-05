import random
import time
import threading
import queue
from WhereCliqued import analyser_image_avec_ia
from AttakAuto import attakAuto

# --- VARIABLES PARTAGÉES ---
action_queue = queue.Queue() # File d'attente pour les actions (x, y)
analyse_en_cours = False
gameIsRunning = True

# --- PARAMÈTRES GAUSSIENS (TEMPS) ---
MU_CLICK = 0.3   # Moyenne de 0.3s entre les clics
SIGMA_CLICK = 0.1 # Ecart-type de 0.1s

# --- LA TÂCHE DE FOND (Le Stratège) ---
def tache_analyse_arriere_plan():
    global analyse_en_cours, gameIsRunning
    
    analyse_en_cours = True
    print("[FOND] Analyse IA lancée...")
    
    # Appel à l'IA (Capture + Analyse)
    # Cela peut prendre quelques secondes (ex: 2-4s)
    nouvelles_coords = analyser_image_avec_ia()
    
    if nouvelles_coords:
        print(f"[FOND] Reçu {len(nouvelles_coords)} nouvelles actions.")
        for coord in nouvelles_coords:
            # On remplit la file d'attente
            action_queue.put(coord)
            
            # Vérification de fin de partie (code -1, -1)
            if coord == (-1, -1):
                print("[FOND] Fin de partie détectée.")
                gameIsRunning = False
                break
    else:
        print("[FOND] Pas de résultat ou erreur.")

    analyse_en_cours = False

# --- BOUCLE PRINCIPALE (L'Exécutant) ---
print("Démarrage du bot AFK Lol...")

# Premier amorçage
t = threading.Thread(target=tache_analyse_arriere_plan)
t.start()

while gameIsRunning:
    
    # 1. GESTION DU REMPLISSAGE (Si la queue est presque vide, on relance l'IA)
    # On anticipe : si il reste moins de 2 actions, on lance déjà la suite
    if not analyse_en_cours and action_queue.qsize() < 2:
        t = threading.Thread(target=tache_analyse_arriere_plan)
        t.start()
        
    # 2. EXECUTION DES ACTIONS
    if not action_queue.empty():
        # On récupère la prochaine action
        x, y = action_queue.get()
        
        if x != -1:
            print(f"[MAIN] Action -> Clic Droit en ({x}, {y})")
            attakAuto(x, y)
        else:
            # Sécurité double si le flag de fin n'a pas encore stoppé la boucle
            break 
            
        # 3. TEMPS D'ATTENTE HUMAIN (GAUSSIEN)
        # On calcule combien de temps attendre avant la PROCHAINE action
        wait_time = random.gauss(MU_CLICK, SIGMA_CLICK)
        if wait_time < 0.1: wait_time = 0.1 # Minimum syndical pour pas crash ou spam trop vite
        
        # print(f"[MAIN] Pause de {wait_time:.2f}s")
        time.sleep(wait_time)
        
    else:
        # Si plus d'action et que l'IA calcule encore, on attend un peu
        time.sleep(0.1)

print("Fin du script.")