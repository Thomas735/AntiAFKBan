import pyautogui

def attakAuto(x, y):
    """
    Effectue un clic droit aux coordonnées données pour attaquer ou se déplacer.
    """
    try:
        # Déplace la souris (durée 0 pour instantané, ou petite valeur pour plus humain)
        pyautogui.moveTo(x, y)
        # Clic droit (standard pour LoL)
        pyautogui.click(button='right')
    except Exception as e:
        print(f"Erreur clic : {e}")