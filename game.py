import math
import os
import pygame

# Initialisation
pygame.init()
pygame.mixer.init()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOUND_FOLDER = os.path.join(BASE_DIR, "assets", "sounds")

WIDTH = 1100
HEIGHT = 700

# Couleurs NOVA
NAVY = (12, 15, 48)
BLUE = (40, 100, 190)
PURPLE = (120, 75, 190)
WHITE = (255, 255, 255)
PINK = (255, 100, 160)
RED = (231, 76, 60)

# Temps accordé pour chaque niveau (secondes)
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


def load_sound(filename):
    path = os.path.join(SOUND_FOLDER, filename)
    try:
        return pygame.mixer.Sound(path)
    except (pygame.error, FileNotFoundError):
        return None


background_music = os.path.join(SOUND_FOLDER, "background.mp3")
lose_sound = load_sound("lose_heart.wav")
success_sound = load_sound("success.wav")
gameover_sound = load_sound("game_over.wav")
button_sound = load_sound("button.wav")


class GameManager:
    def __init__(self, level=1):
        self.level = level
        self.max_lives = 3
        self.lives = 3
        self.duration = LEVEL_TIMES.get(level, 120)
        self.remaining_time = self.duration
        self.last_time = pygame.time.get_ticks()
        self.state = "playing"
        self.sound_played = False
        self.font = pygame.font.SysFont("Arial", 32, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 23)
        # Démarrer la musique
        self.play_music()

    def play_music(self):
        if os.path.exists(background_music):
            try:
                if not pygame.mixer.music.get_busy():
                    pygame.mixer.music.load(background_music)
                    pygame.mixer.music.set_volume(0.4)
                    pygame.mixer.music.play(-1)
            except pygame.error:
                pass

    def update(self):
        if self.state != "playing":
            self.last_time = pygame.time.get_ticks()
            return
        current_time = pygame.time.get_ticks()
        elapsed = (current_time - self.last_time) / 1000
        self.last_time = current_time
        self.remaining_time -= elapsed
        if self.remaining_time <= 0:
            self.remaining_time = 0
            self.lose_life()

    def lose_life(self):
        self.lives -= 1
        if lose_sound:
            lose_sound.play()
        if self.lives <= 0:
            self.state = "game_over"
            pygame.mixer.music.stop()
            if gameover_sound:
                gameover_sound.play()
        else:
            # Recommencer le chronomètre en conservant les cœurs restants
            self.remaining_time = self.duration
            self.last_time = pygame.time.get_ticks()

    def win(self):
        if self.state != "playing":
            return
        self.state = "success"
        pygame.mixer.music.stop()
        if success_sound:
            success_sound.play()

    def restart(self):
        self.lives = self.max_lives
        self.remaining_time = self.duration
        self.last_time = pygame.time.get_ticks()
        self.state = "playing"
        self.play_music()

    def next_level(self):
        if self.level < 10:
            self.level += 1
            self.duration = LEVEL_TIMES[self.level]
            self.remaining_time = self.duration
            self.last_time = pygame.time.get_ticks()
            self.state = "playing"
            self.play_music()
        else:
            self.state = "completed"

    def draw_hud(self, screen):
        # Niveau
        level_text = self.font.render(f"LEVEL {self.level}", True, WHITE)
        screen.blit(level_text, (40, 25))

        # Chronomètre : rouge avec battement lent et doux dans les 10 dernières secondes
        minutes = int(self.remaining_time) // 60
        seconds = int(self.remaining_time) % 60
        time_str = f"{minutes:02d}:{seconds:02d}"

        if 0 < self.remaining_time <= 10 and self.state == "playing":
            # Vitesse ralentie (0.0025) pour un battement doux et régulier
            battement = abs(math.sin(pygame.time.get_ticks() * 0.0025))
            taille_police = int(32 + battement * 5)
            police_battement = pygame.font.SysFont("Arial", taille_police, bold=True)
            timer_text = police_battement.render(time_str, True, RED)
            rect_chrono = timer_text.get_rect(center=(480 + 45, 25 + 18))
            screen.blit(timer_text, rect_chrono)
        else:
            couleur_chrono = RED if self.remaining_time <= 10 else (PINK if self.remaining_time <= 20 else WHITE)
            timer_text = self.font.render(time_str, True, couleur_chrono)
            screen.blit(timer_text, (480, 25))

        # Les trois cœurs
        for i in range(self.max_lives):
            color = PINK if i < self.lives else (75, 75, 100)
            heart = self.font.render("♥️", True, color)
            screen.blit(heart, (850 + i * 55, 25))

    def draw_message(self, screen, title, message):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 8, 35, 220))
        screen.blit(overlay, (0, 0))

        title_text = self.font.render(title, True, WHITE)
        message_text = self.small_font.render(message, True, WHITE)

        screen.blit(title_text, title_text.get_rect(center=(WIDTH // 2, 280)))
        screen.blit(message_text, message_text.get_rect(center=(WIDTH // 2, 340)))

    def draw_end_screen(self, screen):
        if self.state == "success":
            self.draw_message(
                screen,
                "CONGRATULATIONS!",
                "You completed the puzzle! Press N or SPACE for next level.",
            )
        elif self.state == "game_over":
            self.draw_message(
                screen,
                "GAME OVER",
                "You lost all your hearts! Waiting for other players to see the final ranking.",
            )
        elif self.state == "completed":
            self.draw_message(
                screen,
                "YOU ARE A NOVA MASTER!",
                "You completed all 10 levels!",
            )