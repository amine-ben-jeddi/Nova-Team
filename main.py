import glob
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Dossier contenant les images
IMAGE_FOLDER = os.path.join(BASE_DIR, "assets", "images")

# Niveaux de difficulté sélectionnables (tous en 16 pièces = 4x4)
DIFFICULTIES = {
    "Facile": {"key": "Facile", "time_mult": 1.35, "tolerance": 40, "score_mult": 1.0},
    "Moyen": {"key": "Moyen", "time_mult": 1.00, "tolerance": 30, "score_mult": 1.25},
    "Difficile": {"key": "Difficile", "time_mult": 0.72, "tolerance": 22, "score_mult": 1.5},
}

# Configuration des 10 niveaux — TOUS en grille 4x4 = 16 pièces
LEVELS = {
    1: {"name": "Niveau 1", "difficulty": "Facile", "grid": 4},
    2: {"name": "Niveau 2", "difficulty": "Facile", "grid": 4},
    3: {"name": "Niveau 3", "difficulty": "Facile", "grid": 4},
    4: {"name": "Niveau 4", "difficulty": "Moyen", "grid": 4},
    5: {"name": "Niveau 5", "difficulty": "Moyen", "grid": 4},
    6: {"name": "Niveau 6", "difficulty": "Moyen", "grid": 4},
    7: {"name": "Niveau 7", "difficulty": "Moyen", "grid": 4},
    8: {"name": "Niveau 8", "difficulty": "Difficile", "grid": 4},
    9: {"name": "Niveau 9", "difficulty": "Difficile", "grid": 4},
    10: {"name": "Niveau 10", "difficulty": "Difficile", "grid": 4},
}


def resolve_level_image(level_number):
    """Trouve l'image existante pour le niveau (niveauX.jpg, level_X.jpg, etc.)."""
    candidates = [
        os.path.join(IMAGE_FOLDER, f"niveau{level_number}.jpg"),
        os.path.join(IMAGE_FOLDER, f"niveau{level_number}.jpeg"),
        os.path.join(IMAGE_FOLDER, f"niveau{level_number}.png"),
        os.path.join(IMAGE_FOLDER, f"level_{level_number}.jpg"),
        os.path.join(IMAGE_FOLDER, f"level_{level_number}.jpeg"),
        os.path.join(IMAGE_FOLDER, f"level_{level_number}.png"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path

    # Secours si les images sont encore dans public/assets/aistudio/
    alt_dir = os.path.abspath(os.path.join(BASE_DIR, "..", "public", "assets", "aistudio"))
    matches = sorted(glob.glob(os.path.join(alt_dir, f"niveau{level_number}_*.*")))
    if matches:
        return matches[0]

    return candidates[0]


def get_difficulty_config(difficulty="Moyen"):
    return DIFFICULTIES.get(difficulty, DIFFICULTIES["Moyen"]).copy()


def get_level(level_number, difficulty=None):
    """Retourne les informations d'un niveau (toujours 16 pièces : 4x4)."""
    if level_number not in LEVELS:
        return None
    level = LEVELS[level_number].copy()
    level["number"] = level_number
    level["grid"] = 4
    level["pieces"] = 16
    if difficulty in DIFFICULTIES:
        level["difficulty"] = difficulty
    level["image"] = resolve_level_image(level_number)
    return level


def get_all_levels(difficulty=None):
    """Retourne tous les niveaux."""
    return [get_level(i, difficulty=difficulty) for i in LEVELS]


def check_image(level_number):
    """Vérifie si l'image du niveau existe."""
    level = get_level(level_number)
    if level is None:
        return False
    return os.path.exists(level["image"])
