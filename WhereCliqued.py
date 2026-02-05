import google.generativeai as genai
import PIL.Image
import pyautogui
import time
import os

# --- ÉTAPE 1 : CONFIGURATION ---
# Remplace ceci par ta clé API
genai.configure(api_key="COULE_TA_CLE_ICI")

# Utilisation du modèle flash pour la rapidité
model = genai.GenerativeModel('gemini-2.0-flash-exp')

def faire_capture_ecran():
    """
    Capture tout l'écran principal.
    Retourne le chemin du fichier temporaire.
    """
    nom_fichier = "screen_temp.png"
    # Capture tout l'écran
    screenshot = pyautogui.screenshot()
    screenshot.save(nom_fichier)
    return nom_fichier

def analyser_image_avec_ia():
    """
    Capture l'écran, l'envoie à l'IA et retourne une liste de 8 coordonnées (x,y).
    """
    chemin_capture = faire_capture_ecran()
    
    try:
        # --- ÉTAPE 2 : OUVERTURE DE L'IMAGE ---
        img = PIL.Image.open(chemin_capture)

        # --- ÉTAPE 3 : PRÉPARATION DE LA CONSIGNE ---
        mon_prompt = """
        Analyse cette capture d'écran complète de League of Legends.
        1. Regarde la mini-map en bas à droite. Repère la position du joueur (souvent un carré blanc/bleu ou centré) et les points jaunes (camps de la jungle).
        2. SI le joueur est approximativement sur un point jaune : Trouve un monstre sur l'écran principal et renvoie ses coordonnées pour l'attaquer.
        3. SI le joueur n'est PAS sur un point jaune : Renvoie les coordonnées sur la mini-map ou sur l'écran principal pour se déplacer vers le point jaune le plus proche.
        
        Génère EXACTEMENT 8 paires de coordonnées (x,y) correspondant à 8 clics successifs que le joueur devrait faire dans les prochaines secondes.
        Si l'écran est un écran de fin ou si tu es perdu, renvoie "-1, -1" répété 8 fois.
        
        Format de réponse attendu (liste brute uniquement) :
        x1, y1
        x2, y2
        ...
        x8, y8
        """

        # --- ÉTAPE 4 : L'ENVOI ---
        reponse = model.generate_content([mon_prompt, img])
        texte_reponse = reponse.text.strip()
        
        lignes = texte_reponse.split('\n')
        liste_coords = []
        
        for ligne in lignes:
            # Nettoyage simple pour trouver "x, y"
            parts = ligne.split(',')
            if len(parts) >= 2:
                try:
                    x = int(parts[0].strip().replace('[', '').replace('(', ''))
                    y = int(parts[1].strip().replace(']', '').replace(')', ''))
                    liste_coords.append((x, y))
                except ValueError:
                    continue
        
        # Si on n'a pas 8 coordonnées, on comble ou on coupe
        if len(liste_coords) == 0:
            return []
            
        return liste_coords[:8] # On prend max 8

    except Exception as e:
        print(f"Erreur IA : {e}")
        return []
    finally:
        # Nettoyage du fichier temp
        if os.path.exists(chemin_capture):
            os.remove(chemin_capture)

# Test rapide (à commenter si importé)
# if __name__ == "__main__":
#    coords = analyser_image_avec_ia()
#    print(coords)