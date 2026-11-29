import os
import socket
import sys
import pygame  # pyright: ignore[reportMissingImports]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from GameManager import play_ui_click
from competition import GestionnaireCompetition
from puzzle import lancer_jeu_puzzle
from seveur import demarrer_serveur_arriere_plan

pygame.init()
pygame.display.set_caption("PIXEL PUZZLE ARENA")
WIDTH, HEIGHT = 1100, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()


def _trouver_fond_menu():
    candidats = [
        os.path.join(BASE_DIR, "assets", "images", "nova_menu.jpeg"),
        os.path.join(BASE_DIR, "assets", "images", "nova_menu.jpg"),
        os.path.abspath(os.path.join(BASE_DIR, "..", "public", "assets", "aistudio", "nova_menu_d202ea9c.jpeg")),
    ]
    for path in candidats:
        if os.path.exists(path):
            return path
    return candidats[0]


BG_PATH = _trouver_fond_menu()


def creer_fond_secours():
    surf = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = int(8 + t * 14)
        g = int(14 + t * 26)
        b = int(42 + t * 55)
        pygame.draw.line(surf, (r, g, b), (0, y), (WIDTH, y))
    return surf


if os.path.exists(BG_PATH):
    try:
        background = pygame.image.load(BG_PATH).convert()
        background = pygame.transform.smoothscale(background, (WIDTH, HEIGHT))
    except pygame.error:
        background = creer_fond_secours()
else:
    background = creer_fond_secours()

FONT = pygame.font.SysFont("arial", 21, bold=True)
BTN_BIG = pygame.font.SysFont("arial", 25, bold=True)
SMALL = pygame.font.SysFont("arial", 16, bold=True)
TINY = pygame.font.SysFont("arial", 14, bold=True)
BIG = pygame.font.SysFont("arial", 38, bold=True)

WHITE = (255, 255, 255)
CYAN = (55, 210, 255)
BLUE = (35, 105, 230)
GREEN = (60, 220, 140)
GOLD = (255, 205, 65)
RED = (235, 85, 85)
DARK = (8, 15, 48)

THEME_COLORS = [
    (55, 210, 255),   # Cyan
    (115, 130, 255),  # Indigo
    (205, 110, 255),  # Violet/Magenta
    (65, 225, 200),   # Turquoise
    (255, 175, 75),   # Or / Summer
]

LANGUAGES = ["Français", "English", "Espagnol", "Italien", "العربية"]
DIFFICULTY_LIST = ["Facile", "Moyen", "Difficile"]

TEXTS = {
    "Français": {
        "play_hint": "SOLO",
        "create_btn": "CRÉER UNE SALLE",
        "join_btn": "REJOINDRE UNE SALLE",
        "settings_title": "PARAMÈTRES",
        "mode": "Mode :",
        "light": "Clair",
        "dark": "Sombre",
        "music": "Musique",
        "sound": "Effets sonores",
        "vibration": "Vibration",
        "language": "Langue",
        "theme": "Thème",
        "summer": "Mode Été",
        "settings_tip": "Cliquez pour modifier",
        "diff_label": "Difficulté",
        "levels_title": "NIVEAUX & DIFFICULTÉ (16 PIÈCES)",
        "levels_hint": "Cliquez sur un niveau pour jouer en solo (ÉCHAP pour revenir)",
        "stats_title": "CLASSEMENT & SCORES",
        "stats_empty": "Aucun score enregistré pour le moment.",
        "stats_back": "Cliquez ou appuyez sur ÉCHAP pour revenir",
        "create_title": "CRÉER UNE SALLE",
        "join_title": "REJOINDRE UNE SALLE",
        "lobby_title": "SALLE MULTIJOUEUR",
        "start_match": "LANCER LA PARTIE (NIV. 1)",
        "leave_room": "QUITTER LA SALLE",
        "wait_host": "En attente que l'hôte lance la partie...",
        "back": "RETOUR",
    },
    "English": {
        "play_hint": "SOLO",
        "create_btn": "CREATE A ROOM",
        "join_btn": "JOIN A ROOM",
        "settings_title": "SETTINGS",
        "mode": "Mode:",
        "light": "Light",
        "dark": "Dark",
        "music": "Music",
        "sound": "Sound FX",
        "vibration": "Vibration",
        "language": "Language",
        "theme": "Theme",
        "summer": "Summer Mode",
        "settings_tip": "Click any setting",
        "diff_label": "Difficulty",
        "levels_title": "LEVELS & DIFFICULTY (16 PIECES)",
        "levels_hint": "Click a level to play solo (ESC to return)",
        "stats_title": "LEADERBOARD & SCORES",
        "stats_empty": "No score recorded yet.",
        "stats_back": "Click or press ESC to return",
        "create_title": "CREATE A ROOM",
        "join_title": "JOIN A ROOM",
        "lobby_title": "MULTIPLAYER ROOM",
        "start_match": "START GAME (LVL 1)",
        "leave_room": "LEAVE ROOM",
        "wait_host": "Waiting for host to launch...",
        "back": "BACK",
    },
    "Espagnol": {
        "play_hint": "SOLO",
        "create_btn": "CREAR UNA SALA",
        "join_btn": "UNIRSE A SALA",
        "settings_title": "AJUSTES",
        "mode": "Modo:",
        "light": "Claro",
        "dark": "Oscuro",
        "music": "Música",
        "sound": "Sonido",
        "vibration": "Vibración",
        "language": "Idioma",
        "theme": "Tema",
        "summer": "Modo Verano",
        "settings_tip": "Haz clic para cambiar",
        "diff_label": "Dificultad",
        "levels_title": "NIVELES Y DIFICULTAD (16 PIEZAS)",
        "levels_hint": "Haz clic en un nivel para jugar solo (ESC para volver)",
        "stats_title": "CLASIFICACIÓN",
        "stats_empty": "Aún no hay puntuaciones.",
        "stats_back": "Haz clic o pulsa ESC para volver",
        "create_title": "CREAR UNA SALA",
        "join_title": "UNIRSE A UNA SALA",
        "lobby_title": "SALA MULTIJUGADOR",
        "start_match": "INICIAR PARTIDA (NIV. 1)",
        "leave_room": "SALIR",
        "wait_host": "Esperando al anfitrión...",
        "back": "VOLVER",
    },
    "Italien": {
        "play_hint": "SOLO",
        "create_btn": "CREA STANZA",
        "join_btn": "UNISCITI",
        "settings_title": "IMPOSTAZIONI",
        "mode": "Modalità:",
        "light": "Chiaro",
        "dark": "Scuro",
        "music": "Musica",
        "sound": "Effetti",
        "vibration": "Vibrazione",
        "language": "Lingua",
        "theme": "Tema",
        "summer": "Estate",
        "settings_tip": "Clicca per modificare",
        "diff_label": "Difficoltà",
        "levels_title": "LIVELLI E DIFFICOLTÀ (16 PEZZI)",
        "levels_hint": "Clicca un livello per giocare da solo (ESC per tornare)",
        "stats_title": "CLASSIFICA",
        "stats_empty": "Nessun punteggio registrato.",
        "stats_back": "Clicca o premi ESC per tornare",
        "create_title": "CREA UNA STANZA",
        "join_title": "UNISCITI A STANZA",
        "lobby_title": "STANZA MULTIGIOCATORE",
        "start_match": "AVVIA PARTITA (LIV. 1)",
        "leave_room": "ESCI",
        "wait_host": "In attesa dell'host...",
        "back": "INDIETRO",
    },
    "العربية": {
        "play_hint": "SOLO",
        "create_btn": "CRÉER UNE SALLE",
        "join_btn": "REJOINDRE UNE SALLE",
        "settings_title": "SETTINGS",
        "mode": "Mode:",
        "light": "Light",
        "dark": "Dark",
        "music": "Music",
        "sound": "Sound FX",
        "vibration": "Vibration",
        "language": "Language",
        "theme": "Theme",
        "summer": "Summer Mode",
        "settings_tip": "Click to change",
        "diff_label": "Niveau",
        "levels_title": "NIVEAUX & DIFFICULTÉ (16 PIÈCES)",
        "levels_hint": "Cliquez sur un niveau pour jouer solo (ÉCHAP)",
        "stats_title": "CLASSEMENT & SCORES",
        "stats_empty": "Aucun score enregistré.",
        "stats_back": "Cliquez ou ÉCHAP pour revenir",
        "create_title": "CRÉER UNE SALLE",
        "join_title": "REJOINDRE UNE SALLE",
        "lobby_title": "SALLE MULTIJOUEUR",
        "start_match": "LANCER LA PARTIE (NIV. 1)",
        "leave_room": "QUITTER",
        "wait_host": "En attente de l'hôte...",
        "back": "RETOUR",
    },
}


def obtenir_ip_locale():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


competition_client = GestionnaireCompetition(temps_limite_minutes=7, pseudo="")

# États du menu et saisies
player_name = ""
room_code_input = ""
server_ip_input = "127.0.0.1"
active_input = None  # None, "host_name", "join_code", "join_name", "server_ip"
selected_solo_level = 1
selected_difficulty = "Moyen"
attente_reponse_salle = False
local_ip_display = obtenir_ip_locale()

# Paramètres interactifs (alignés avec nova_menu.jpeg : panneau visible par défaut)
settings_open = True
light_mode = False
music_on = True
sound_on = True
vibration_on = False
summer_mode = True
theme_index = 0
language_index = 0
current_page = "menu"  # menu, create_room, join_room, lobby, levels, stats
message = ""
message_until = 0

# Zones cliquables du menu principal (1100 x 700)
# PLAY (Solo) + 2 boutons multijoueurs de MÊME DESIGN et MÊME TAILLE (350 x 115)
PLAY = pygame.Rect(405, 315, 350, 115)
CREATE_ROOM_MAIN_BTN = pygame.Rect(195, 560, 350, 115)
JOIN_ROOM_MAIN_BTN = pygame.Rect(565, 560, 350, 115)

# Boutons du bas de nova_menu.jpeg (alignés sur les 4 icônes)
LEVELS = pygame.Rect(346, 462, 106, 84)
SETTINGS_BUTTON = pygame.Rect(468, 462, 106, 84)
STATS = pygame.Rect(588, 462, 106, 84)
QUIT = pygame.Rect(706, 462, 106, 84)

# Sélecteur rapide de difficulté sur le menu (sous Best Time en haut à gauche)
DIFF_MENU_BTN = pygame.Rect(28, 102, 232, 34)

# Contrôles page Créer une salle
CREATE_CARD = pygame.Rect(230, 115, 640, 470)
HOST_NAME_BOX = pygame.Rect(300, 215, 500, 46)
HOST_IP_BOX = pygame.Rect(300, 298, 500, 44)
HOST_DIFF_RECTS = {
    "Facile": pygame.Rect(300, 376, 155, 40),
    "Moyen": pygame.Rect(472, 376, 155, 40),
    "Difficile": pygame.Rect(645, 376, 155, 40),
}
HOST_SUBMIT_BTN = pygame.Rect(300, 442, 320, 52)
HOST_BACK_BTN = pygame.Rect(640, 442, 160, 52)

# Contrôles page Rejoindre une salle
JOIN_CARD = pygame.Rect(240, 105, 620, 490)
JOIN_CODE_BOX = pygame.Rect(310, 200, 480, 48)
JOIN_NAME_BOX = pygame.Rect(310, 290, 480, 48)
JOIN_IP_BOX = pygame.Rect(310, 380, 480, 44)
JOIN_SUBMIT_BTN = pygame.Rect(310, 455, 300, 52)
JOIN_BACK_BTN = pygame.Rect(630, 455, 160, 52)

# Contrôles Lobby (salle d'attente)
LOBBY_CARD = pygame.Rect(200, 82, 700, 536)
LOBBY_START_BTN = pygame.Rect(255, 530, 330, 56)
LOBBY_LEAVE_BTN = pygame.Rect(615, 530, 230, 56)

# Contrôles Settings (alignés avec le panneau droit de nova_menu.jpeg)
PANEL = pygame.Rect(845, 95, 240, 382)
CLOSE = pygame.Rect(1042, 106, 36, 34)
LIGHT = pygame.Rect(920, 160, 70, 34)
DARK_BTN = pygame.Rect(995, 160, 76, 34)
MUSIC = pygame.Rect(1020, 206, 50, 26)
SOUND = pygame.Rect(1020, 248, 50, 26)
VIBRATION = pygame.Rect(1020, 290, 50, 26)
LANGUAGE = pygame.Rect(948, 328, 125, 34)
THEME_CENTERS = [(962 + i * 24, 380) for i in range(len(THEME_COLORS))]
SUMMER = pygame.Rect(860, 402, 212, 54)


def tr(key):
    lang = LANGUAGES[language_index]
    return TEXTS.get(lang, TEXTS["Français"]).get(key, TEXTS["Français"].get(key, key))


def accent_color():
    return THEME_COLORS[theme_index]


def draw_text(text, font, color, center):
    image = font.render(str(text), True, color)
    screen.blit(image, image.get_rect(center=center))


def draw_play_style_button(surface, rect, text, hovered=False):
    """Dessine un bouton avec exactement le même design et la même taille que le bouton PLAY."""
    accent = accent_color()
    glow_rect = rect.inflate(10, 10)
    glow_surf = pygame.Surface(glow_rect.size, pygame.SRCALPHA)
    glow_alpha = 125 if hovered else 70
    pygame.draw.rect(glow_surf, (*accent, glow_alpha), glow_surf.get_rect(), border_radius=44)
    surface.blit(glow_surf, glow_rect.topleft)

    btn_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
    top_col = (48, 136, 245) if hovered else (24, 92, 210)
    bot_col = (24, 54, 145) if hovered else (12, 34, 105)
    pygame.draw.rect(btn_surf, bot_col, btn_surf.get_rect(), border_radius=40)

    moitie_haute = pygame.Rect(4, 4, rect.width - 8, rect.height // 2 - 2)
    pygame.draw.rect(btn_surf, top_col, moitie_haute, border_radius=34)

    reflet = pygame.Rect(18, 8, rect.width - 36, 18)
    reflet_surf = pygame.Surface(reflet.size, pygame.SRCALPHA)
    pygame.draw.rect(reflet_surf, (255, 255, 255, 58 if hovered else 38), reflet_surf.get_rect(), border_radius=12)
    btn_surf.blit(reflet_surf, reflet.topleft)

    surface.blit(btn_surf, rect.topleft)

    border_col = WHITE if hovered else accent
    pygame.draw.rect(surface, border_col, rect, 3, border_radius=40)
    draw_text(text, BTN_BIG, WHITE, rect.center)


def draw_input_field(rect, label, value, placeholder, is_active, uppercase=False):
    lbl = SMALL.render(label, True, accent_color())
    screen.blit(lbl, (rect.x, rect.y - 23))

    pygame.draw.rect(screen, (14, 26, 68), rect, border_radius=12)
    pygame.draw.rect(screen, accent_color() if is_active else (95, 145, 225), rect, 2, border_radius=12)

    shown = value.upper() if uppercase else value
    if is_active and (pygame.time.get_ticks() // 450) % 2 == 0:
        shown = shown + "|"
    color = WHITE if value or is_active else (150, 175, 215)
    txt = FONT.render(shown if shown else placeholder, True, color)
    screen.blit(txt, (rect.x + 14, rect.centery - txt.get_height() // 2))


def draw_toggle(rect, enabled):
    color = accent_color() if enabled else (95, 105, 135)
    pygame.draw.rect(screen, color, rect, border_radius=14)
    knob_x = rect.right - 13 if enabled else rect.left + 13
    pygame.draw.circle(screen, WHITE, (knob_x, rect.centery), 10)


def show_message(text):
    global message, message_until
    message = text
    message_until = pygame.time.get_ticks() + 3200


def apply_audio_settings():
    if pygame.mixer.get_init():
        try:
            pygame.mixer.music.set_volume(0.4 if music_on else 0.0)
        except pygame.error:
            pass


def lancer_puzzle_avec_etat(niveau_depart=1, difficulte=None, mode_solo=False):
    global screen, clock, current_page
    if mode_solo and competition_client.est_en_salle():
        competition_client.quitter_salle()

    diff_active = difficulte or selected_difficulty
    pseudo_valide = competition_client.definir_pseudo(player_name or competition_client.pseudo or "Joueur 1")
    resultat = lancer_jeu_puzzle(
        niveau_initial=niveau_depart,
        pseudo=pseudo_valide,
        competition=competition_client,
        fenetre=screen,
        music_on=music_on,
        sound_on=sound_on,
        difficulty=diff_active,
        language=LANGUAGES[language_index],
        light_mode=light_mode,
        theme_color=accent_color(),
        vibration_on=vibration_on,
    )
    if resultat == "QUITTE":
        competition_client.fermer_connexion()
        pygame.quit()
        sys.exit()

    if competition_client.est_en_salle():
        competition_client.quitter_salle()

    current_page = "menu"
    pygame.display.set_caption("PIXEL PUZZLE ARENA")
    clock = pygame.time.Clock()
    apply_audio_settings()


def draw_settings():
    if not settings_open:
        # Masque proprement le panneau dessiné sur nova_menu.jpeg lorsqu'on ferme Settings
        cover = pygame.Surface(PANEL.size, pygame.SRCALPHA)
        cover.fill((12, 22, 68, 225))
        screen.blit(cover, PANEL.topleft)
        pygame.draw.rect(screen, (65, 115, 200), PANEL, 2, border_radius=22)
        draw_text("NOVA ARENA", FONT, accent_color(), (PANEL.centerx, PANEL.y + 70))
        draw_text(f"{tr('diff_label')} : {selected_difficulty}", SMALL, GOLD, (PANEL.centerx, PANEL.y + 135))
        draw_text("16 pièces (4×4)", SMALL, WHITE, (PANEL.centerx, PANEL.y + 175))
        draw_text(LANGUAGES[language_index], SMALL, accent_color(), (PANEL.centerx, PANEL.y + 215))
        draw_text("Cliquez sur SETTINGS", TINY, (175, 205, 245), (PANEL.centerx, PANEL.y + 290))
        draw_text("pour rouvrir les options", TINY, (175, 205, 245), (PANEL.centerx, PANEL.y + 312))
        return

    panel_bg = (22, 42, 102, 238) if light_mode else (10, 22, 68, 235)
    panel_surf = pygame.Surface(PANEL.size, pygame.SRCALPHA)
    pygame.draw.rect(panel_surf, panel_bg, panel_surf.get_rect(), border_radius=22)
    screen.blit(panel_surf, PANEL.topleft)
    pygame.draw.rect(screen, accent_color(), PANEL, 2, border_radius=22)

    draw_text(tr("settings_title"), FONT, WHITE, (PANEL.centerx - 12, 122))
    draw_text("×", FONT, WHITE, CLOSE.center)

    # Mode Light / Dark
    draw_text(tr("mode"), TINY, WHITE, (882, 177))
    pygame.draw.rect(screen, accent_color() if light_mode else (28, 42, 88), LIGHT, border_radius=14)
    pygame.draw.rect(screen, BLUE if not light_mode else (28, 42, 88), DARK_BTN, border_radius=14)
    draw_text(tr("light"), TINY, DARK if light_mode else WHITE, LIGHT.center)
    draw_text(tr("dark"), TINY, WHITE, DARK_BTN.center)

    # Toggles Music, Sound FX, Vibration
    lbl_music = TINY.render(tr("music"), True, WHITE)
    screen.blit(lbl_music, (862, 210))
    draw_toggle(MUSIC, music_on)

    lbl_sound = TINY.render(tr("sound"), True, WHITE)
    screen.blit(lbl_sound, (862, 252))
    draw_toggle(SOUND, sound_on)

    lbl_vib = TINY.render(tr("vibration"), True, WHITE)
    screen.blit(lbl_vib, (862, 294))
    draw_toggle(VIBRATION, vibration_on)

    # Language clickable
    lbl_lang = TINY.render(tr("language"), True, WHITE)
    screen.blit(lbl_lang, (862, 336))
    pygame.draw.rect(screen, (25, 55, 130), LANGUAGE, border_radius=12)
    pygame.draw.rect(screen, accent_color(), LANGUAGE, 1, border_radius=12)
    draw_text(LANGUAGES[language_index], TINY, WHITE, LANGUAGE.center)

    # Theme dots
    lbl_theme = TINY.render(tr("theme"), True, WHITE)
    screen.blit(lbl_theme, (862, 371))
    for idx, (cx, cy) in enumerate(THEME_CENTERS):
        col = THEME_COLORS[idx]
        pygame.draw.circle(screen, col, (cx, cy), 9)
        if idx == theme_index:
            pygame.draw.circle(screen, WHITE, (cx, cy), 11, 2)

    # Summer Mode banner + toggle
    sum_bg = (195, 125, 45) if summer_mode else (24, 38, 82)
    pygame.draw.rect(screen, sum_bg, SUMMER, border_radius=14)
    pygame.draw.rect(screen, GOLD if summer_mode else (80, 115, 185), SUMMER, 2, border_radius=14)
    lbl_sum = SMALL.render(tr("summer"), True, WHITE)
    screen.blit(lbl_sum, (SUMMER.x + 14, SUMMER.centery - lbl_sum.get_height() // 2))
    draw_toggle(pygame.Rect(SUMMER.right - 58, SUMMER.centery - 13, 48, 26), summer_mode)

    draw_text(tr("settings_tip"), TINY, (170, 210, 255), (PANEL.centerx, 466))


def draw_menu_hud_overlays(mouse_pos):
    # Info joueur + meilleur score en haut à gauche + sélecteur de difficulté cliquable
    meilleur = competition_client.obtenir_meilleur_score_local()
    if meilleur:
        info_card = pygame.Rect(24, 18, 250, 74)
        pygame.draw.rect(screen, (10, 22, 64), info_card, border_radius=14)
        pygame.draw.rect(screen, accent_color(), info_card, 1, border_radius=14)
        nom_top = SMALL.render(player_name or meilleur["pseudo"], True, WHITE)
        sc_top = TINY.render(f"Best: {meilleur['score']} pts ({meilleur['temps']:.1f}s)", True, GOLD)
        screen.blit(nom_top, (info_card.x + 14, info_card.y + 12))
        screen.blit(sc_top, (info_card.x + 14, info_card.y + 42))

    # Bouton difficulté directement cliquable sur le menu (Facile / Moyen / Difficile)
    hover_diff = DIFF_MENU_BTN.collidepoint(mouse_pos)
    pygame.draw.rect(screen, (20, 48, 118) if hover_diff else (12, 28, 80), DIFF_MENU_BTN, border_radius=14)
    pygame.draw.rect(screen, GOLD if hover_diff else accent_color(), DIFF_MENU_BTN, 2, border_radius=14)
    draw_text(f"{tr('diff_label')} : {selected_difficulty}  (16 pcs)", TINY, WHITE, DIFF_MENU_BTN.center)

    # Surlignage PLAY & label Solo discret
    if PLAY.collidepoint(mouse_pos):
        pygame.draw.rect(screen, accent_color(), PLAY, 3, border_radius=40)

    # Surlignage discret sur les 4 boutons du bas de nova_menu.jpeg
    for rect in (LEVELS, SETTINGS_BUTTON, STATS, QUIT):
        if rect.collidepoint(mouse_pos):
            pygame.draw.rect(screen, accent_color(), rect, 2, border_radius=20)

    # Deux boutons multijoueurs avec le MÊME design et la MÊME taille que PLAY (350 x 115)
    draw_play_style_button(
        screen,
        CREATE_ROOM_MAIN_BTN,
        tr("create_btn"),
        hovered=CREATE_ROOM_MAIN_BTN.collidepoint(mouse_pos),
    )
    draw_play_style_button(
        screen,
        JOIN_ROOM_MAIN_BTN,
        tr("join_btn"),
        hovered=JOIN_ROOM_MAIN_BTN.collidepoint(mouse_pos),
    )


def draw_create_room_page(mouse_pos):
    pygame.draw.rect(screen, (10, 20, 58), CREATE_CARD, border_radius=22)
    pygame.draw.rect(screen, accent_color(), CREATE_CARD, 2, border_radius=22)

    draw_text(tr("create_title"), BIG, GOLD, (WIDTH // 2, 155))
    draw_input_field(
        HOST_NAME_BOX,
        "Votre nom (Hôte — vous jouez aussi !) :",
        player_name,
        "Saisissez votre nom...",
        active_input == "host_name",
    )
    draw_input_field(
        HOST_IP_BOX,
        "Adresse IP du serveur (127.0.0.1 en local) :",
        server_ip_input,
        "127.0.0.1",
        active_input == "server_ip",
    )

    lbl_d = SMALL.render("Difficulté de la salle (16 pièces / 4×4) :", True, accent_color())
    screen.blit(lbl_d, (300, 353))
    for diff_key, rect in HOST_DIFF_RECTS.items():
        sel = selected_difficulty == diff_key
        hov = rect.collidepoint(mouse_pos)
        pygame.draw.rect(screen, BLUE if (sel or hov) else (22, 42, 102), rect, border_radius=12)
        pygame.draw.rect(screen, GOLD if sel else accent_color(), rect, 2, border_radius=12)
        draw_text(diff_key, SMALL, WHITE, rect.center)

    hover_sub = HOST_SUBMIT_BTN.collidepoint(mouse_pos)
    pygame.draw.rect(screen, (45, 145, 240) if hover_sub else BLUE, HOST_SUBMIT_BTN, border_radius=14)
    pygame.draw.rect(screen, accent_color(), HOST_SUBMIT_BTN, 2, border_radius=14)
    draw_text(tr("create_btn"), FONT, WHITE, HOST_SUBMIT_BTN.center)

    hover_back = HOST_BACK_BTN.collidepoint(mouse_pos)
    pygame.draw.rect(screen, (70, 85, 125) if hover_back else (45, 58, 92), HOST_BACK_BTN, border_radius=14)
    draw_text(tr("back"), FONT, WHITE, HOST_BACK_BTN.center)

    if competition_client.erreur_reseau:
        draw_text(competition_client.erreur_reseau[:68], SMALL, RED, (WIDTH // 2, 535))
    else:
        draw_text(f"Le code s'affichera aussitôt. Votre IP locale : {local_ip_display}", SMALL, (180, 220, 255), (WIDTH // 2, 535))


def draw_join_room_page(mouse_pos):
    pygame.draw.rect(screen, (10, 20, 58), JOIN_CARD, border_radius=22)
    pygame.draw.rect(screen, accent_color(), JOIN_CARD, 2, border_radius=22)

    draw_text(tr("join_title"), BIG, GOLD, (WIDTH // 2, 148))
    draw_input_field(
        JOIN_CODE_BOX,
        "Code de la salle (donné par l'hôte) :",
        room_code_input,
        "Ex: A1B2C",
        active_input == "join_code",
        uppercase=True,
    )
    draw_input_field(
        JOIN_NAME_BOX,
        "Votre nom de joueur :",
        player_name,
        "Saisissez votre nom...",
        active_input == "join_name",
    )
    draw_input_field(
        JOIN_IP_BOX,
        "Adresse IP du serveur (127.0.0.1 sur le même PC) :",
        server_ip_input,
        "127.0.0.1",
        active_input == "server_ip",
    )

    hover_sub = JOIN_SUBMIT_BTN.collidepoint(mouse_pos)
    pygame.draw.rect(screen, (45, 185, 130) if hover_sub else (32, 150, 105), JOIN_SUBMIT_BTN, border_radius=14)
    pygame.draw.rect(screen, accent_color(), JOIN_SUBMIT_BTN, 2, border_radius=14)
    draw_text("REJOINDRE", FONT, WHITE, JOIN_SUBMIT_BTN.center)

    hover_back = JOIN_BACK_BTN.collidepoint(mouse_pos)
    pygame.draw.rect(screen, (70, 85, 125) if hover_back else (45, 58, 92), JOIN_BACK_BTN, border_radius=14)
    draw_text(tr("back"), FONT, WHITE, JOIN_BACK_BTN.center)

    if competition_client.erreur_reseau:
        draw_text(competition_client.erreur_reseau[:68], SMALL, RED, (WIDTH // 2, 548))
    else:
        draw_text("Entrez le code reçu par l'hôte et votre nom pour entrer dans la salle.", SMALL, (180, 220, 255), (WIDTH // 2, 548))


def draw_lobby_page(mouse_pos):
    pygame.draw.rect(screen, (10, 20, 58), LOBBY_CARD, border_radius=22)
    pygame.draw.rect(screen, accent_color(), LOBBY_CARD, 2, border_radius=22)

    draw_text(tr("lobby_title"), BIG, WHITE, (WIDTH // 2, 122))

    code = competition_client.code_salle or "..."
    code_box = pygame.Rect(WIDTH // 2 - 220, 154, 440, 58)
    pygame.draw.rect(screen, (18, 40, 105), code_box, border_radius=14)
    pygame.draw.rect(screen, GOLD, code_box, 2, border_radius=14)
    draw_text(f"CODE DE LA SALLE : {code}", BIG, GOLD, code_box.center)

    sous_info = f"Difficulté : {competition_client.difficulte_salle} (16 pièces)  |  IP Hôte : {local_ip_display}"
    draw_text(sous_info, SMALL, accent_color(), (WIDTH // 2, 232))

    # Liste en direct des joueurs entrés dans la salle
    liste_box = pygame.Rect(255, 252, 590, 225)
    pygame.draw.rect(screen, (16, 28, 72), liste_box, border_radius=14)
    pygame.draw.rect(screen, (70, 130, 220), liste_box, 1, border_radius=14)

    joueurs = competition_client.obtenir_joueurs_salle()
    titre_j = SMALL.render(f"JOUEURS DANS LA SALLE ({len(joueurs)}) :", True, accent_color())
    screen.blit(titre_j, (liste_box.x + 18, liste_box.y + 12))

    for idx, j in enumerate(joueurs[:6], start=1):
        y = liste_box.y + 44 + (idx - 1) * 29
        nom = j.get("pseudo", "Joueur")
        role = " (Hôte)" if j.get("est_hote") else ""
        moi = " [Vous]" if nom.lower() == (player_name or "").strip().lower() else ""
        couleur = GOLD if j.get("est_hote") else (GREEN if moi else WHITE)
        rendu = FONT.render(f"{idx}. {nom}{role}{moi}", True, couleur)
        screen.blit(rendu, (liste_box.x + 24, y))

    if competition_client.est_hote:
        hover_start = LOBBY_START_BTN.collidepoint(mouse_pos)
        pygame.draw.rect(screen, (235, 175, 45) if hover_start else (210, 145, 25), LOBBY_START_BTN, border_radius=16)
        pygame.draw.rect(screen, GOLD, LOBBY_START_BTN, 2, border_radius=16)
        draw_text(tr("start_match"), SMALL, DARK, LOBBY_START_BTN.center)
    else:
        draw_text(tr("wait_host"), SMALL, accent_color(), (420, 558))

    hover_leave = LOBBY_LEAVE_BTN.collidepoint(mouse_pos)
    pygame.draw.rect(screen, (170, 55, 75) if hover_leave else (130, 42, 60), LOBBY_LEAVE_BTN, border_radius=16)
    draw_text(tr("leave_room"), SMALL, WHITE, LOBBY_LEAVE_BTN.center)

    if competition_client.message_reseau:
        draw_text(competition_client.message_reseau[:75], SMALL, (180, 220, 255), (WIDTH // 2, 498))


def draw_levels_page(mouse_pos):
    carte = pygame.Rect(190, 95, 720, 500)
    pygame.draw.rect(screen, (10, 20, 58), carte, border_radius=22)
    pygame.draw.rect(screen, accent_color(), carte, 2, border_radius=22)
    draw_text(tr("levels_title"), BIG, GOLD, (WIDTH // 2, 142))

    # Choix Facile / Moyen / Difficile
    for idx, diff_key in enumerate(DIFFICULTY_LIST):
        btn_d = pygame.Rect(275 + idx * 190, 185, 170, 42)
        sel = selected_difficulty == diff_key
        hov = btn_d.collidepoint(mouse_pos)
        pygame.draw.rect(screen, BLUE if (sel or hov) else (22, 42, 102), btn_d, border_radius=12)
        pygame.draw.rect(screen, GOLD if sel else accent_color(), btn_d, 2, border_radius=12)
        draw_text(diff_key.upper(), SMALL, WHITE, btn_d.center)

    for i in range(1, 11):
        col = (i - 1) % 5
        row = (i - 1) // 5
        btn = pygame.Rect(245 + col * 124, 258 + row * 105, 110, 82)
        hovered = btn.collidepoint(mouse_pos)
        is_sel = i == selected_solo_level
        pygame.draw.rect(screen, BLUE if (is_sel or hovered) else (24, 46, 110), btn, border_radius=14)
        pygame.draw.rect(screen, GOLD if is_sel else accent_color(), btn, 2, border_radius=14)
        draw_text(f"NIV. {i}", SMALL, WHITE, (btn.centerx, btn.centery - 10))
        draw_text("16 pcs", TINY, GOLD if is_sel else (185, 220, 255), (btn.centerx, btn.centery + 15))

    draw_text(tr("levels_hint"), SMALL, (180, 220, 255), (WIDTH // 2, 510))
    back_rect = pygame.Rect(WIDTH // 2 - 90, 535, 180, 42)
    pygame.draw.rect(screen, (60, 75, 120), back_rect, border_radius=12)
    draw_text(tr("back"), SMALL, WHITE, back_rect.center)


def draw_stats_page():
    carte = pygame.Rect(190, 120, 720, 460)
    pygame.draw.rect(screen, (10, 20, 58), carte, border_radius=22)
    pygame.draw.rect(screen, accent_color(), carte, 2, border_radius=22)
    draw_text(tr("stats_title"), BIG, GOLD, (WIDTH // 2, 168))

    classement = competition_client.obtenir_classement()
    if classement:
        for idx, entry in enumerate(classement[:8], start=1):
            ligne = (
                f"{idx}. {entry['pseudo']}  —  {entry['score']} pts  |  "
                f"Niv. {entry.get('niveau', 1)}  |  {entry['temps']:.1f}s"
            )
            draw_text(ligne, FONT, GOLD if idx == 1 else WHITE, (WIDTH // 2, 212 + idx * 36))
    else:
        draw_text(tr("stats_empty"), FONT, (180, 220, 255), (WIDTH // 2, 330))

    draw_text(tr("stats_back"), SMALL, accent_color(), (WIDTH // 2, 540))


def draw_page(mouse_pos):
    if current_page == "menu":
        return

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((3, 8, 35, 215))
    screen.blit(overlay, (0, 0))

    if current_page == "create_room":
        draw_create_room_page(mouse_pos)
    elif current_page == "join_room":
        draw_join_room_page(mouse_pos)
    elif current_page == "lobby":
        draw_lobby_page(mouse_pos)
    elif current_page == "levels":
        draw_levels_page(mouse_pos)
    elif current_page == "stats":
        draw_stats_page()


def _assurer_serveur_local(ip_cible):
    ip = (ip_cible or "127.0.0.1").strip().lower()
    if ip in ("127.0.0.1", "localhost", "0.0.0.0", local_ip_display.lower()):
        demarrer_serveur_arriere_plan("0.0.0.0", 5000)


def soumettre_creer_salle():
    global attente_reponse_salle, current_page
    nom = player_name.strip()
    if not nom:
        show_message("Veuillez d'abord saisir votre nom !")
        return
    _assurer_serveur_local(server_ip_input)
    competition_client.definir_pseudo(nom)
    ok = competition_client.connecter_serveur(server_ip_input, 5000)
    if not ok:
        show_message("Impossible de joindre le serveur.")
        return
    if competition_client.creer_salle(nom, difficulte=selected_difficulty):
        attente_reponse_salle = True
        show_message("Création de la salle en cours...")


def soumettre_rejoindre_salle():
    global attente_reponse_salle
    code = room_code_input.strip().upper()
    nom = player_name.strip()
    if not code:
        show_message("Veuillez saisir le code de la salle !")
        return
    if not nom:
        show_message("Veuillez saisir votre nom de joueur !")
        return
    _assurer_serveur_local(server_ip_input)
    competition_client.definir_pseudo(nom)
    ok = competition_client.connecter_serveur(server_ip_input, 5000)
    if not ok:
        show_message("Impossible de joindre le serveur.")
        return
    if competition_client.rejoindre_salle(code, nom):
        attente_reponse_salle = True
        show_message(f"Connexion à la salle {code}...")


running = True
while running:
    mouse_pos = pygame.mouse.get_pos()

    # Transition automatique vers le lobby dès réception du code de salle
    if attente_reponse_salle:
        if competition_client.code_salle:
            attente_reponse_salle = False
            active_input = None
            current_page = "lobby"
            show_message(f"Code de la salle : {competition_client.code_salle}")
        elif competition_client.erreur_reseau:
            attente_reponse_salle = False
            show_message(competition_client.erreur_reseau)

    # Notification en direct dans le lobby lorsqu'un joueur entre ou sort
    evt_lobby = competition_client.consommer_evenement_lobby()
    if evt_lobby and current_page == "lobby":
        show_message(evt_lobby)

    # Départ synchronisé depuis le serveur : tous les joueurs démarrent au niveau 1
    depart_info = competition_client.consommer_depart()
    if depart_info is not None:
        niveau_depart, difficulte_depart = depart_info
        attente_reponse_salle = False
        active_input = None
        lancer_puzzle_avec_etat(niveau_depart, difficulte=difficulte_depart, mode_solo=False)
        continue

    screen.blit(background, (0, 0))

    if light_mode:
        tint = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        tint.fill((120, 175, 255, 42))
        screen.blit(tint, (0, 0))
    if summer_mode:
        warm = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        warm.fill((255, 195, 95, 16))
        screen.blit(warm, (0, 0))

    if current_page == "menu":
        draw_menu_hud_overlays(mouse_pos)
        draw_settings()
    else:
        draw_page(mouse_pos)

    if message and pygame.time.get_ticks() < message_until:
        pygame.draw.rect(screen, (10, 25, 75), (275, 18, 550, 42), border_radius=15)
        pygame.draw.rect(screen, accent_color(), (275, 18, 550, 42), 2, border_radius=15)
        draw_text(message[:60], SMALL, WHITE, (550, 39))

    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            competition_client.fermer_connexion()
            running = False

        elif event.type == pygame.KEYDOWN:
            if active_input in ("host_name", "join_name"):
                if event.key == pygame.K_RETURN:
                    if current_page == "create_room":
                        soumettre_creer_salle()
                    elif current_page == "join_room":
                        soumettre_rejoindre_salle()
                elif event.key == pygame.K_ESCAPE:
                    active_input = None
                elif event.key == pygame.K_TAB and current_page == "join_room":
                    active_input = "server_ip"
                elif event.key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]
                elif event.unicode and event.unicode.isprintable() and len(player_name) < 20:
                    player_name += event.unicode
                continue

            if active_input == "join_code":
                if event.key in (pygame.K_RETURN, pygame.K_TAB):
                    active_input = "join_name"
                elif event.key == pygame.K_ESCAPE:
                    active_input = None
                elif event.key == pygame.K_BACKSPACE:
                    room_code_input = room_code_input[:-1]
                elif event.unicode and event.unicode.isalnum() and len(room_code_input) < 8:
                    room_code_input += event.unicode.upper()
                continue

            if active_input == "server_ip":
                if event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                    active_input = None
                elif event.key == pygame.K_BACKSPACE:
                    server_ip_input = server_ip_input[:-1]
                elif event.unicode and (event.unicode.isalnum() or event.unicode in ".-:") and len(server_ip_input) < 32:
                    server_ip_input += event.unicode
                continue

            if event.key == pygame.K_ESCAPE:
                if current_page == "lobby":
                    competition_client.quitter_salle()
                    current_page = "menu"
                elif current_page != "menu":
                    current_page = "menu"
                else:
                    settings_open = not settings_open

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos

            if current_page == "create_room":
                if HOST_NAME_BOX.collidepoint(pos):
                    active_input = "host_name"
                elif HOST_IP_BOX.collidepoint(pos):
                    active_input = "server_ip"
                elif HOST_SUBMIT_BTN.collidepoint(pos):
                    play_ui_click(sound_on)
                    active_input = None
                    soumettre_creer_salle()
                elif HOST_BACK_BTN.collidepoint(pos):
                    play_ui_click(sound_on)
                    active_input = None
                    current_page = "menu"
                else:
                    clicked_diff = False
                    for diff_key, rect in HOST_DIFF_RECTS.items():
                        if rect.collidepoint(pos):
                            play_ui_click(sound_on)
                            selected_difficulty = diff_key
                            clicked_diff = True
                            break
                    if not clicked_diff:
                        active_input = None
                continue

            if current_page == "join_room":
                if JOIN_CODE_BOX.collidepoint(pos):
                    active_input = "join_code"
                elif JOIN_NAME_BOX.collidepoint(pos):
                    active_input = "join_name"
                elif JOIN_IP_BOX.collidepoint(pos):
                    active_input = "server_ip"
                elif JOIN_SUBMIT_BTN.collidepoint(pos):
                    play_ui_click(sound_on)
                    active_input = None
                    soumettre_rejoindre_salle()
                elif JOIN_BACK_BTN.collidepoint(pos):
                    play_ui_click(sound_on)
                    active_input = None
                    current_page = "menu"
                else:
                    active_input = None
                continue

            if current_page == "lobby":
                if competition_client.est_hote and LOBBY_START_BTN.collidepoint(pos):
                    play_ui_click(sound_on)
                    competition_client.lancer_partie_reseau()
                elif LOBBY_LEAVE_BTN.collidepoint(pos):
                    play_ui_click(sound_on)
                    competition_client.quitter_salle()
                    current_page = "menu"
                continue

            if current_page == "levels":
                handled = False
                for idx, diff_key in enumerate(DIFFICULTY_LIST):
                    btn_d = pygame.Rect(275 + idx * 190, 185, 170, 42)
                    if btn_d.collidepoint(pos):
                        play_ui_click(sound_on)
                        selected_difficulty = diff_key
                        show_message(f"{tr('diff_label')} : {selected_difficulty}")
                        handled = True
                        break
                if handled:
                    continue

                back_rect = pygame.Rect(WIDTH // 2 - 90, 535, 180, 42)
                if back_rect.collidepoint(pos):
                    play_ui_click(sound_on)
                    current_page = "menu"
                    continue

                clicked_level = None
                for i in range(1, 11):
                    col = (i - 1) % 5
                    row = (i - 1) // 5
                    btn = pygame.Rect(245 + col * 124, 258 + row * 105, 110, 82)
                    if btn.collidepoint(pos):
                        clicked_level = i
                        break
                if clicked_level is not None:
                    play_ui_click(sound_on)
                    selected_solo_level = clicked_level
                    lancer_puzzle_avec_etat(selected_solo_level, mode_solo=True)
                elif not pygame.Rect(190, 95, 720, 500).collidepoint(pos):
                    current_page = "menu"
                continue

            if current_page == "stats":
                play_ui_click(sound_on)
                current_page = "menu"
                continue

            # Menu principal
            if PLAY.collidepoint(pos):
                play_ui_click(sound_on)
                lancer_puzzle_avec_etat(selected_solo_level, mode_solo=True)
            elif CREATE_ROOM_MAIN_BTN.collidepoint(pos):
                play_ui_click(sound_on)
                competition_client.erreur_reseau = ""
                current_page = "create_room"
                active_input = "host_name"
            elif JOIN_ROOM_MAIN_BTN.collidepoint(pos):
                play_ui_click(sound_on)
                competition_client.erreur_reseau = ""
                current_page = "join_room"
                active_input = "join_code"
            elif DIFF_MENU_BTN.collidepoint(pos):
                play_ui_click(sound_on)
                idx = DIFFICULTY_LIST.index(selected_difficulty)
                selected_difficulty = DIFFICULTY_LIST[(idx + 1) % len(DIFFICULTY_LIST)]
                show_message(f"{tr('diff_label')} : {selected_difficulty} (16 pièces)")
            elif LEVELS.collidepoint(pos):
                play_ui_click(sound_on)
                current_page = "levels"
            elif SETTINGS_BUTTON.collidepoint(pos):
                play_ui_click(sound_on)
                settings_open = not settings_open
            elif STATS.collidepoint(pos):
                play_ui_click(sound_on)
                current_page = "stats"
            elif QUIT.collidepoint(pos):
                play_ui_click(sound_on)
                competition_client.fermer_connexion()
                running = False
            elif settings_open:
                if CLOSE.collidepoint(pos):
                    play_ui_click(sound_on)
                    settings_open = False
                elif LIGHT.collidepoint(pos):
                    play_ui_click(sound_on)
                    light_mode = True
                elif DARK_BTN.collidepoint(pos):
                    play_ui_click(sound_on)
                    light_mode = False
                elif MUSIC.collidepoint(pos):
                    music_on = not music_on
                    apply_audio_settings()
                    play_ui_click(sound_on)
                    show_message(f"{tr('music')}: {'ON' if music_on else 'OFF'}")
                elif SOUND.collidepoint(pos):
                    sound_on = not sound_on
                    play_ui_click(sound_on)
                    show_message(f"{tr('sound')}: {'ON' if sound_on else 'OFF'}")
                elif VIBRATION.collidepoint(pos):
                    vibration_on = not vibration_on
                    play_ui_click(sound_on)
                    show_message(f"{tr('vibration')}: {'ON' if vibration_on else 'OFF'}")
                elif LANGUAGE.collidepoint(pos):
                    language_index = (language_index + 1) % len(LANGUAGES)
                    play_ui_click(sound_on)
                    show_message(f"{tr('language')}: {LANGUAGES[language_index]}")
                elif SUMMER.collidepoint(pos):
                    summer_mode = not summer_mode
                    play_ui_click(sound_on)
                    show_message(f"{tr('summer')}: {'ON' if summer_mode else 'OFF'}")
                else:
                    for idx, (cx, cy) in enumerate(THEME_CENTERS):
                        if (pos[0] - cx) ** 2 + (pos[1] - cy) ** 2 <= 14 ** 2:
                            theme_index = idx
                            play_ui_click(sound_on)
                            show_message(f"{tr('theme')} #{idx + 1}")
                            break

    clock.tick(60)

pygame.quit()
sys.exit()
