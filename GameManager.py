import array
import math
import os
import pygame  # type: ignore[import-not-found]
from game import get_difficulty_config

if not pygame.get_init():
    pygame.init()
try:
    if not pygame.mixer.get_init():
        pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
except pygame.error:
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _trouver_dossier_sons():
    candidats = [
        os.path.join(BASE_DIR, "assets", "sounds"),
        os.path.join(BASE_DIR, "sounds"),
    ]
    for path in candidats:
        if os.path.isdir(path):
            return path
    return candidats[0]


def _trouver_fichier_son(filename):
    dossiers = [
        os.path.join(BASE_DIR, "assets", "sounds"),
        os.path.join(BASE_DIR, "sounds"),
    ]
    for dossier in dossiers:
        chemin = os.path.join(dossier, filename)
        if os.path.exists(chemin):
            return chemin
    return os.path.join(SOUND_FOLDER, filename)


SOUND_FOLDER = _trouver_dossier_sons()

WIDTH = 1100
HEIGHT = 700

# Couleurs NOVA
NAVY = (12, 15, 48)
BLUE = (40, 100, 190)
PURPLE = (120, 75, 190)
WHITE = (255, 255, 255)
CYAN = (55, 210, 255)
GOLD = (255, 205, 65)
PINK = (255, 100, 160)
RED = (231, 76, 60)
GREEN = (60, 220, 140)

# Temps de base accordé pour chaque niveau (secondes)
LEVEL_TIMES = {
    1: 180,
    2: 170,
    3: 160,
    4: 150,
    5: 140,
    6: 130,
    7: 120,
    8: 110,
    9: 100,
    10: 90,
}

HUD_TEXTS = {
    "Français": {
        "player": "JOUEUR",
        "level": "NIVEAU",
        "score": "SCORE",
        "room": "SALLE",
        "win_title": "NIVEAU {lvl} RÉUSSI !",
        "win_msg": "Bravo ! Cliquez sur SUIVANT ou appuyez sur ESPACE.",
        "win_sub": "C : Classement  |  ÉCHAP : Menu",
        "next_btn": "NIVEAU SUIVANT",
        "gameover_title": "GAME OVER",
        "gameover_msg": "Vous avez perdu tous vos cœurs !",
        "gameover_sub": "Affichage du classement des joueurs...",
        "done_title": "VOUS ÊTES UN MAÎTRE NOVA !",
        "done_msg": "Vous avez terminé les 10 niveaux !",
        "done_sub": "Affichage du classement final...",
    },
    "English": {
        "player": "PLAYER",
        "level": "LEVEL",
        "score": "SCORE",
        "room": "ROOM",
        "win_title": "LEVEL {lvl} CLEARED!",
        "win_msg": "Great job! Click NEXT or press SPACE.",
        "win_sub": "C: Leaderboard  |  ESC: Menu",
        "next_btn": "NEXT LEVEL",
        "gameover_title": "GAME OVER",
        "gameover_msg": "You lost all your hearts!",
        "gameover_sub": "Opening player leaderboard...",
        "done_title": "YOU ARE A NOVA MASTER!",
        "done_msg": "You completed all 10 levels!",
        "done_sub": "Opening final leaderboard...",
    },
    "Espagnol": {
        "player": "JUGADOR",
        "level": "NIVEL",
        "score": "PUNTOS",
        "room": "SALA",
        "win_title": "¡NIVEL {lvl} COMPLETADO!",
        "win_msg": "¡Bien hecho! Pulsa SIGUIENTE o ESPACIO.",
        "win_sub": "C: Clasificación  |  ESC: Menú",
        "next_btn": "SIGUIENTE NIVEL",
        "gameover_title": "FIN DEL JUEGO",
        "gameover_msg": "¡Has perdido todos tus corazones!",
        "gameover_sub": "Mostrando clasificación...",
        "done_title": "¡ERES UN MAESTRO NOVA!",
        "done_msg": "¡Completaste los 10 niveles!",
        "done_sub": "Mostrando clasificación final...",
    },
    "Italien": {
        "player": "GIOCATORE",
        "level": "LIVELLO",
        "score": "PUNTEGGIO",
        "room": "STANZA",
        "win_title": "LIVELLO {lvl} SUPERATO!",
        "win_msg": "Bravo! Clicca AVANTI o premi SPAZIO.",
        "win_sub": "C: Classifica  |  ESC: Menu",
        "next_btn": "PROSSIMO LIVELLO",
        "gameover_title": "GAME OVER",
        "gameover_msg": "Hai perso tutti i cuori!",
        "gameover_sub": "Apertura classifica...",
        "done_title": "SEI UN MAESTRO NOVA!",
        "done_msg": "Hai completato tutti i 10 livelli!",
        "done_sub": "Apertura classifica finale...",
    },
    "العربية": {
        "player": "JOUEUR",
        "level": "NIVEAU",
        "score": "SCORE",
        "room": "SALLE",
        "win_title": "NIVEAU {lvl} RÉUSSI !",
        "win_msg": "Bravo ! Cliquez sur SUIVANT ou appuyez sur ESPACE.",
        "win_sub": "C : Classement  |  ÉCHAP : Menu",
        "next_btn": "NIVEAU SUIVANT",
        "gameover_title": "GAME OVER",
        "gameover_msg": "Vous avez perdu tous vos cœurs !",
        "gameover_sub": "Affichage du classement des joueurs...",
        "done_title": "VOUS ÊTES UN MAÎTRE NOVA !",
        "done_msg": "Vous avez terminé les 10 niveaux !",
        "done_sub": "Affichage du classement final...",
    },
}


def _creer_son_synthetique(frequence=520, duree_ms=110, volume=0.22, glissando=0):
    """Génère un effet sonore doux en mémoire si aucun fichier WAV n'est présent."""
    try:
        mixer_info = pygame.mixer.get_init()
        if not mixer_info:
            return None
        sample_rate, _, channels = mixer_info
        nb_samples = max(1, int(sample_rate * (duree_ms / 1000.0)))
        buf = array.array("h")
        for i in range(nb_samples):
            t = i / sample_rate
            env = min(1.0, i / max(1, nb_samples * 0.1)) * (1.0 - (i / nb_samples))
            freq = frequence + glissando * (i / nb_samples)
            val = int(32767 * volume * env * math.sin(2.0 * math.pi * freq * t))
            if channels == 2:
                buf.append(val)
                buf.append(val)
            else:
                buf.append(val)
        return pygame.mixer.Sound(buffer=buf.tobytes())
    except Exception:
        return None


def load_sound(filename, fallback_freq=520, fallback_ms=90, fallback_gliss=0):
    path = _trouver_fichier_son(filename)
    try:
        if pygame.mixer.get_init() and os.path.exists(path):
            return pygame.mixer.Sound(path)
    except (pygame.error, FileNotFoundError):
        pass
    return _creer_son_synthetique(fallback_freq, fallback_ms, 0.20, fallback_gliss)


background_music = _trouver_fichier_son("background.mp3")
lose_sound = load_sound("lose_heart.wav", 240, 220, -90)
success_sound = load_sound("success.wav", 660, 260, 260)
gameover_sound = load_sound("game_over.wav", 180, 360, -80)
button_sound = load_sound("button.wav", 540, 70, 60)
snap_sound = load_sound("snap.wav", 780, 85, 140)
error_sound = load_sound("error.wav", 220, 95, -40)


def play_ui_click(sound_on=True):
    if sound_on and button_sound:
        try:
            button_sound.play()
        except pygame.error:
            pass


class GameManager:
    def __init__(
        self,
        level=1,
        music_on=True,
        sound_on=True,
        difficulty="Moyen",
        language="Français",
        light_mode=False,
        theme_color=CYAN,
    ):
        self.level = level
        self.difficulty = difficulty
        self.language = language
        self.light_mode = light_mode
        self.theme_color = theme_color
        self.max_lives = 3
        self.lives = 3
        self.music_on = music_on
        self.sound_on = sound_on
        self.duration = self._compute_duration(level)
        self.remaining_time = self.duration
        self.last_time = pygame.time.get_ticks()
        self.state = "playing"
        self.sound_played = False

        if not pygame.font.get_init():
            pygame.font.init()
        self.font = pygame.font.SysFont("Arial", 25, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 18, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 36, bold=True)
        self.play_music()

    def _compute_duration(self, level):
        base = LEVEL_TIMES.get(level, 120)
        mult = get_difficulty_config(self.difficulty)["time_mult"]
        return max(45, int(round(base * mult)))

    def play_music(self):
        if not self.music_on or not pygame.mixer.get_init():
            return
        if background_music and os.path.exists(background_music):
            try:
                if not pygame.mixer.music.get_busy():
                    pygame.mixer.music.load(background_music)
                    pygame.mixer.music.set_volume(0.4)
                    pygame.mixer.music.play(-1)
                else:
                    pygame.mixer.music.set_volume(0.4)
            except pygame.error:
                pass

    def stop_music(self):
        if pygame.mixer.get_init():
            try:
                pygame.mixer.music.stop()
            except pygame.error:
                pass

    def play_snap(self):
        if self.sound_on and snap_sound:
            try:
                snap_sound.play()
            except pygame.error:
                pass

    def play_error(self):
        if self.sound_on and error_sound:
            try:
                error_sound.play()
            except pygame.error:
                pass

    def update(self):
        if self.state != "playing":
            self.last_time = pygame.time.get_ticks()
            return
        current_time = pygame.time.get_ticks()
        elapsed = (current_time - self.last_time) / 1000.0
        self.last_time = current_time
        self.remaining_time -= elapsed
        if self.remaining_time <= 0:
            self.remaining_time = 0
            self.lose_life()

    def lose_life(self):
        self.lives -= 1
        if self.sound_on and lose_sound:
            try:
                lose_sound.play()
            except pygame.error:
                pass
        if self.lives <= 0:
            self.lives = 0
            self.state = "game_over"
            self.stop_music()
            if self.sound_on and gameover_sound:
                try:
                    gameover_sound.play()
                except pygame.error:
                    pass
        else:
            self.remaining_time = self.duration
            self.last_time = pygame.time.get_ticks()

    def win(self):
        if self.state != "playing":
            return
        self.state = "success"
        self.stop_music()
        if self.sound_on and success_sound:
            try:
                success_sound.play()
            except pygame.error:
                pass

    def restart(self):
        self.lives = self.max_lives
        self.remaining_time = self.duration
        self.last_time = pygame.time.get_ticks()
        self.state = "playing"
        self.play_music()

    def next_level(self):
        if self.level < 10:
            self.level += 1
            self.duration = self._compute_duration(self.level)
            self.remaining_time = self.duration
            self.last_time = pygame.time.get_ticks()
            self.state = "playing"
            self.play_music()
        else:
            self.state = "completed"

    def draw_hud(self, screen, pseudo="Joueur 1", score=0, code_salle=None):
        txt = HUD_TEXTS.get(self.language, HUD_TEXTS["Français"])
        bar_bg = (32, 48, 86) if self.light_mode else (14, 19, 36)
        barre = pygame.Rect(0, 0, WIDTH, 72)
        pygame.draw.rect(screen, bar_bg, barre)
        pygame.draw.line(screen, self.theme_color, (0, 72), (WIDTH, 72), 2)

        pseudo_txt = self.small_font.render(f"{txt['player']} : {pseudo}", True, self.theme_color)
        level_txt = self.font.render(f"{txt['level']} {self.level}/10  ({self.difficulty})", True, WHITE)
        screen.blit(pseudo_txt, (22, 10))
        screen.blit(level_txt, (22, 34))

        score_txt = self.font.render(f"{txt['score']} : {int(score)}", True, GOLD)
        screen.blit(score_txt, (320, 22))

        if code_salle:
            salle_rect = pygame.Rect(510, 16, 155, 40)
            pygame.draw.rect(screen, (22, 38, 78), salle_rect, border_radius=10)
            pygame.draw.rect(screen, self.theme_color, salle_rect, 1, border_radius=10)
            salle_txt = self.small_font.render(f"{txt['room']} : {code_salle}", True, GOLD)
            screen.blit(salle_txt, salle_txt.get_rect(center=salle_rect.center))

        minutes = int(self.remaining_time) // 60
        seconds = int(self.remaining_time) % 60
        time_str = f"{minutes:02d}:{seconds:02d}"

        chrono_center = (755, 36)
        if 0 < self.remaining_time <= 10 and self.state == "playing":
            battement = abs(math.sin(pygame.time.get_ticks() * 0.0025))
            taille_police = int(28 + battement * 5)
            police_battement = pygame.font.SysFont("Arial", taille_police, bold=True)
            timer_text = police_battement.render(time_str, True, RED)
            screen.blit(timer_text, timer_text.get_rect(center=chrono_center))
        else:
            couleur_chrono = RED if self.remaining_time <= 10 else (PINK if self.remaining_time <= 20 else WHITE)
            timer_text = self.font.render(time_str, True, couleur_chrono)
            screen.blit(timer_text, timer_text.get_rect(center=chrono_center))

        for i in range(self.max_lives):
            color = PINK if i < self.lives else (70, 75, 95)
            heart = self.font.render("♥", True, color)
            screen.blit(heart, (925 + i * 48, 20))

    def draw_message(self, screen, title, message, sous_message="", next_btn_rect=None):
        txt = HUD_TEXTS.get(self.language, HUD_TEXTS["Français"])
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 8, 35, 220))
        screen.blit(overlay, (0, 0))

        title_text = self.title_font.render(title, True, GOLD)
        message_text = self.font.render(message, True, WHITE)
        screen.blit(title_text, title_text.get_rect(center=(WIDTH // 2, 245)))
        screen.blit(message_text, message_text.get_rect(center=(WIDTH // 2, 310)))

        if sous_message:
            sub_text = self.small_font.render(sous_message, True, self.theme_color)
            screen.blit(sub_text, sub_text.get_rect(center=(WIDTH // 2, 360)))

        if next_btn_rect is not None:
            pygame.draw.rect(screen, (35, 115, 230), next_btn_rect, border_radius=16)
            pygame.draw.rect(screen, self.theme_color, next_btn_rect, 2, border_radius=16)
            btn_lbl = self.font.render(txt["next_btn"], True, WHITE)
            screen.blit(btn_lbl, btn_lbl.get_rect(center=next_btn_rect.center))

    def draw_end_screen(self, screen, next_btn_rect=None):
        txt = HUD_TEXTS.get(self.language, HUD_TEXTS["Français"])
        if self.state == "success":
            self.draw_message(
                screen,
                txt["win_title"].format(lvl=self.level),
                txt["win_msg"],
                txt["win_sub"],
                next_btn_rect=next_btn_rect,
            )
        elif self.state == "game_over":
            self.draw_message(
                screen,
                txt["gameover_title"],
                txt["gameover_msg"],
                txt["gameover_sub"],
            )
        elif self.state == "completed":
            self.draw_message(
                screen,
                txt["done_title"],
                txt["done_msg"],
                txt["done_sub"],
            )