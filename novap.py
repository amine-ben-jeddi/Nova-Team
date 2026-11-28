import os
import sys
import pygame

# Requires: pip install pygame   (or: pip install pygame-ce)
pygame.init()
pygame.display.set_caption("PIXEL PUZZLE AREA")
WIDTH, HEIGHT = 1100, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from puzzle import lancer_jeu_puzzle

BG_PATH = os.path.join(BASE_DIR, "assets", "images", "nova_menu.jpeg")

try:
    background = pygame.image.load(BG_PATH).convert()
    background = pygame.transform.smoothscale(background, (WIDTH, HEIGHT))
except pygame.error as error:
    print("Cannot load background image:", error)
    pygame.quit()
    sys.exit()

FONT = pygame.font.SysFont("arial", 22, bold=True)
SMALL = pygame.font.SysFont("arial", 17, bold=True)
BIG = pygame.font.SysFont("arial", 42, bold=True)
WHITE = (255, 255, 255)
CYAN = (55, 210, 255)
BLUE = (35, 105, 230)
DARK = (8, 15, 48)

# Settings states
settings_open = True
light_mode = False
music_on = True
sound_on = True
vibration_on = False
summer_mode = True
languages = ["English", "Français", "العربية", "Espagnol", "Italien"]
language_index = 0
current_page = "menu"
message = ""
message_until = 0

# Clickable areas (coordinates for 1100 x 700 window)
PLAY = pygame.Rect(405, 315, 350, 115)
LEVELS = pygame.Rect(350, 475, 125, 95)
SETTINGS_BUTTON = pygame.Rect(470, 475, 135, 95)
STATS = pygame.Rect(615, 475, 125, 95)
QUIT = pygame.Rect(755, 475, 125, 95)

# Settings panel controls
PANEL = pygame.Rect(845, 95, 235, 385)
CLOSE = pygame.Rect(1040, 105, 35, 35)
LIGHT = pygame.Rect(920, 170, 65, 38)
DARK_BTN = pygame.Rect(990, 170, 75, 38)
MUSIC = pygame.Rect(1020, 218, 48, 28)
SOUND = pygame.Rect(1020, 265, 48, 28)
VIBRATION = pygame.Rect(1020, 312, 48, 28)
LANGUAGE = pygame.Rect(950, 355, 120, 38)
SUMMER = pygame.Rect(1015, 420, 55, 32)


def draw_text(text, font, color, center):
    image = font.render(str(text), True, color)
    screen.blit(image, image.get_rect(center=center))


def draw_toggle(rect, enabled):
    color = CYAN if enabled else (105, 115, 145)
    pygame.draw.rect(screen, color, rect, border_radius=16)
    knob_x = rect.right - 14 if enabled else rect.left + 14
    pygame.draw.circle(screen, WHITE, (knob_x, rect.centery), 10)


def show_message(text):
    global message, message_until
    message = text
    message_until = pygame.time.get_ticks() + 2200


def apply_audio_settings():
    if pygame.mixer.get_init():
        pygame.mixer.music.set_volume(0.4 if music_on else 0.0)


def draw_settings():
    if not settings_open:
        pygame.draw.rect(screen, (5, 12, 42), PANEL, border_radius=22)
        pygame.draw.rect(screen, (70, 150, 255), PANEL, 2, border_radius=22)
        draw_text("SETTINGS", FONT, WHITE, (PANEL.centerx, PANEL.centery - 15))
        draw_text("Click the gear to open", SMALL, (190, 210, 255), (PANEL.centerx, PANEL.centery + 20))
        return

    pygame.draw.rect(screen, (8, 20, 65), PANEL, border_radius=22)
    pygame.draw.rect(screen, (70, 160, 255), PANEL, 2, border_radius=22)
    draw_text("SETTINGS", FONT, WHITE, (PANEL.centerx - 5, 125))
    draw_text("×", FONT, WHITE, CLOSE.center)
    draw_text("Mode:", SMALL, WHITE, (875, 188))
    pygame.draw.rect(screen, BLUE if light_mode else (30, 45, 95), LIGHT, border_radius=14)
    pygame.draw.rect(screen, BLUE if not light_mode else (30, 45, 95), DARK_BTN, border_radius=14)
    draw_text("Light", SMALL, WHITE, LIGHT.center)
    draw_text("Dark", SMALL, WHITE, DARK_BTN.center)
    draw_text("Music", SMALL, WHITE, (890, 232))
    draw_toggle(MUSIC, music_on)
    draw_text("Sound FX", SMALL, WHITE, (890, 279))
    draw_toggle(SOUND, sound_on)
    draw_text("Vibration", SMALL, WHITE, (890, 326))
    draw_toggle(VIBRATION, vibration_on)
    draw_text("Language", SMALL, WHITE, (890, 374))
    pygame.draw.rect(screen, (25, 55, 125), LANGUAGE, border_radius=12)
    draw_text(languages[language_index], SMALL, WHITE, LANGUAGE.center)
    draw_text("Summer mode", SMALL, WHITE, (900, 436))
    draw_toggle(SUMMER, summer_mode)
    draw_text("Click a setting to change it", SMALL, (170, 205, 255), (PANEL.centerx, 465))


def draw_page():
    if current_page == "menu":
        return

    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((3, 8, 35, 210))
    screen.blit(overlay, (0, 0))
    titles = {
        "play": "CHOOSE YOUR PUZZLE",
        "levels": "SELECT A LEVEL",
        "stats": "YOUR STATISTICS",
    }
    draw_text(titles.get(current_page, "PIXEL PUZZLE AREA"), BIG, WHITE, (WIDTH // 2, 230))
    if current_page == "play":
        draw_text("Image gallery will be added in the next step", FONT, (180, 220, 255), (550, 310))
    elif current_page == "levels":
        draw_text("EASY      MEDIUM      HARD", FONT, (180, 220, 255), (550, 310))
    elif current_page == "stats":
        draw_text("Your best time will appear here", FONT, (180, 220, 255), (550, 310))
    draw_text("Press ESC to return to the main menu", SMALL, WHITE, (550, 390))


running = True
while running:
    mouse_pos = pygame.mouse.get_pos()

    screen.blit(background, (0, 0))

    if light_mode:
        tint = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        tint.fill((100, 150, 255, 35))
        screen.blit(tint, (0, 0))

    draw_settings()
    draw_page()

    if message and pygame.time.get_ticks() < message_until:
        pygame.draw.rect(screen, (10, 25, 75), (330, 625, 440, 42), border_radius=15)
        draw_text(message, SMALL, WHITE, (550, 646))

    if current_page == "menu" and PLAY.collidepoint(mouse_pos):
        pygame.draw.rect(screen, (80, 220, 255), PLAY, 3, border_radius=40)

    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if current_page != "menu":
                    current_page = "menu"
                else:
                    settings_open = not settings_open
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if current_page != "menu":
                if pos[1] > 350:
                    current_page = "menu"
                continue
            if PLAY.collidepoint(pos):
                lancer_jeu_puzzle(1)
                pygame.init()
                screen = pygame.display.set_mode((WIDTH, HEIGHT))
                pygame.display.set_caption("PIXEL PUZZLE AREA")
                clock = pygame.time.Clock()
                apply_audio_settings()
            elif LEVELS.collidepoint(pos):
                current_page = "levels"
            elif SETTINGS_BUTTON.collidepoint(pos):
                settings_open = not settings_open
            elif STATS.collidepoint(pos):
                current_page = "stats"
            elif QUIT.collidepoint(pos):
                running = False
            elif settings_open:
                if CLOSE.collidepoint(pos):
                    settings_open = False
                elif LIGHT.collidepoint(pos):
                    light_mode = True
                elif DARK_BTN.collidepoint(pos):
                    light_mode = False
                elif MUSIC.collidepoint(pos):
                    music_on = not music_on
                    apply_audio_settings()
                    show_message("Music setting: " + ("ON" if music_on else "OFF"))
                elif SOUND.collidepoint(pos):
                    sound_on = not sound_on
                    show_message("Sound effects: " + ("ON" if sound_on else "OFF"))
                elif VIBRATION.collidepoint(pos):
                    vibration_on = not vibration_on
                    show_message("Vibration setting changed")
                elif LANGUAGE.collidepoint(pos):
                    language_index = (language_index + 1) % len(languages)
                elif SUMMER.collidepoint(pos):
                    summer_mode = not summer_mode
                    show_message("Summer mode: " + ("ON" if summer_mode else "OFF"))

    clock.tick(60)

pygame.quit()
sys.exit()