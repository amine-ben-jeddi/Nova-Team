import os
# Dossier contenant les images
IMAGE_FOLDER = os.path.join("assets", "images")
# Configuration des 10 niveaux
LEVELS = {
    1: {"name": "Level 1", "difficulty": "Easy", "grid": 3},
    2: {"name": "Level 2", "difficulty": "Easy", "grid": 3},
    3: {"name": "Level 3", "difficulty": "Easy", "grid": 3},
    4: {"name": "Level 4", "difficulty": "Easy", "grid": 3},
    5: {"name": "Level 5", "difficulty": "Medium", "grid": 4},
    6: {"name": "Level 6", "difficulty": "Medium", "grid": 4},
    7: {"name": "Level 7", "difficulty": "Medium", "grid": 4},
    8: {"name": "Level 8", "difficulty": "Medium", "grid": 4},
    9: {"name": "Level 9", "difficulty": "Hard", "grid": 5},
    10: {"name": "Level 10", "difficulty": "Expert", "grid": 6},
}
def get_level(level_number):
    """Retourne les informations d'un niveau."""
    if level_number not in LEVELS:
        return None
    level = LEVELS[level_number].copy()
    image_name = f"level_{level_number}.jpg"
    level["image"] = os.path.join(IMAGE_FOLDER, image_name)
    level["pieces"] = level["grid"] ** 2
    return level
def get_all_levels():
    """Retourne tous les niveaux."""
    return [get_level(i) for i in LEVELS]
def check_image(level_number):
    """Vérifie si l'image du niveau existe."""
    level = get_level(level_number)
    if level is None:
        return False
    return os.path.exists(level["image"])