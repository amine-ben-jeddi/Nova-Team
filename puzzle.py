import os
import random
import pygame  # pyright: ignore[reportMissingImports]
from GameManager import GameManager, play_ui_click
from competition import GestionnaireCompetition
from game import get_difficulty_config, get_level

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LARGEUR = 1100
HAUTEUR = 700
TAILLE_PUZZLE = 480
DEPART_X = 260
DEPART_Y = 95


def _creer_image_secours(num_niveau, taille=TAILLE_PUZZLE):
    """Génère une image colorée de secours si l'image du niveau est absente."""
    surf = pygame.Surface((taille, taille))
    palettes = [
        ((35, 95, 195), (90, 210, 255)),
        ((95, 55, 185), (255, 120, 180)),
        ((30, 145, 130), (255, 205, 85)),
        ((175, 70, 95), (255, 185, 95)),
    ]
    c1, c2 = palettes[(num_niveau - 1) % len(palettes)]
    for y in range(0, taille, 4):
        ratio = y / taille
        r = int(c1[0] * (1 - ratio) + c2[0] * ratio)
        g = int(c1[1] * (1 - ratio) + c2[1] * ratio)
        b = int(c1[2] * (1 - ratio) + c2[2] * ratio)
        pygame.draw.rect(surf, (r, g, b), (0, y, taille, 4))

    for i in range(6):
        cx = (i * 97 + num_niveau * 53) % taille
        cy = (i * 131 + num_niveau * 41) % taille
        pygame.draw.circle(surf, (255, 255, 255), (cx, cy), 45 + (i * 10), 3)

    police = pygame.font.SysFont("Arial", 64, bold=True)
    txt = police.render(f"NIVEAU {num_niveau}", True, (255, 255, 255))
    surf.blit(txt, txt.get_rect(center=(taille // 2, taille // 2)))
    return surf


def decouper_image(chemin_image, lignes=4, colonnes=4, num_niveau=1):
    """Découpe l'image du niveau en 4x4 = 16 pièces emboîtables."""
    if os.path.exists(chemin_image):
        image_originale = pygame.image.load(chemin_image).convert()
        image_originale = pygame.transform.smoothscale(image_originale, (TAILLE_PUZZLE, TAILLE_PUZZLE))
    else:
        image_originale = _creer_image_secours(num_niveau, TAILLE_PUZZLE)

    largeur_img, hauteur_img = image_originale.get_size()
    largeur_piece = largeur_img // colonnes
    hauteur_piece = hauteur_img // lignes

    rayon = 10
    marge = rayon + 4  # Surface 148x148 pour 16 pièces (120 + 2*14)

    pieces = []
    for r in range(lignes):
        for c in range(colonnes):
            surf_largeur = largeur_piece + (2 * marge)
            surf_hauteur = hauteur_piece + (2 * marge)

            piece_surf = pygame.Surface((surf_largeur, surf_hauteur), pygame.SRCALPHA)
            mask_surf = pygame.Surface((surf_largeur, surf_hauteur), pygame.SRCALPHA)

            pygame.draw.rect(mask_surf, (255, 255, 255, 255), (marge, marge, largeur_piece, hauteur_piece))
            cx, cy = marge + largeur_piece // 2, marge + hauteur_piece // 2

            if c < colonnes - 1:
                pygame.draw.circle(mask_surf, (255, 255, 255, 255), (marge + largeur_piece, cy), rayon)
            if c > 0:
                pygame.draw.circle(mask_surf, (0, 0, 0, 0), (marge, cy), rayon)

            if r < lignes - 1:
                pygame.draw.circle(mask_surf, (255, 255, 255, 255), (cx, marge + hauteur_piece), rayon)
            if r > 0:
                pygame.draw.circle(mask_surf, (0, 0, 0, 0), (cx, marge), rayon)

            piece_surf.blit(image_originale, (marge - c * largeur_piece, marge - r * hauteur_piece))
            piece_surf.blit(mask_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

            rect_correct = pygame.Rect(
                DEPART_X + c * largeur_piece,
                DEPART_Y + r * hauteur_piece,
                largeur_piece,
                hauteur_piece,
            )

            pieces.append({
                "surface": piece_surf,
                "rect": piece_surf.get_rect(),
                "rect_correct": rect_correct,
                "marge": marge,
                "bien_placee": False,
            })

    miniature = pygame.transform.smoothscale(image_originale, (88, 88))
    return pieces, miniature


def lancer_jeu_puzzle(
    niveau_initial=1,
    pseudo="Joueur 1",
    competition=None,
    fenetre=None,
    music_on=True,
    sound_on=True,
    difficulty="Moyen",
    language="Français",
    light_mode=False,
    theme_color=(55, 210, 255),
    vibration_on=False,
):
    if not pygame.get_init():
        pygame.init()

    if fenetre is None:
        fenetre = pygame.display.set_mode((LARGEUR, HAUTEUR))
    pygame.display.set_caption("Pixel Puzzle Arena")
    horloge = pygame.time.Clock()

    if competition is None:
        competition = GestionnaireCompetition(temps_limite_minutes=7, pseudo=pseudo)
    else:
        competition.definir_pseudo(pseudo)

    competition.reinitialiser_partie()
    competition.demarrer_chronometre()

    diff_cfg = get_difficulty_config(difficulty)
    manager = GameManager(
        niveau_initial,
        music_on=music_on,
        sound_on=sound_on,
        difficulty=diff_cfg["key"],
        language=language,
        light_mode=light_mode,
        theme_color=theme_color,
    )

    COULEUR_TAPIS_FOND = (44, 58, 92) if light_mode else (24, 30, 44)
    COULEUR_ZONE_JEU = (28, 38, 66) if light_mode else (16, 20, 32)
    COULEUR_CADRE = theme_color
    BLANC = (245, 247, 255)

    police_ui = pygame.font.SysFont("Arial", 16, bold=True)
    police_btn = pygame.font.SysFont("Arial", 18, bold=True)

    nb_niveaux_max = 10
    niveaux_cache = {}
    for i in range(1, nb_niveaux_max + 1):
        info = get_level(i, difficulty=diff_cfg["key"])
        grille = 4  # Toujours 16 pièces (4x4)
        niveaux_cache[i] = decouper_image(info["image"], grille, grille, num_niveau=i)

    def charger_niveau(num_niveau):
        donnees_pieces, miniature = niveaux_cache[num_niveau]
        indices = list(range(len(donnees_pieces)))
        rng = random.Random(num_niveau * 1337)
        rng.shuffle(indices)

        positions = []
        # 16 pièces : 10 à gauche (5 lignes x 2 colonnes) + 6 à droite (3 lignes x 2 colonnes)
        # Sans aucun chevauchement avec le plateau (x=260..740) ni le panneau scores (y>=470)
        for ordre, idx in enumerate(indices):
            data = donnees_pieces[idx]
            rect_actuel = data["surface"].get_rect()

            if ordre < 10:
                col = ordre % 2
                row = ordre // 2
                rect_actuel.x = 6 + col * 100
                rect_actuel.y = 82 + row * 112
            else:
                idx_d = ordre - 10
                col = idx_d % 2
                row = idx_d // 2
                rect_actuel.x = 756 + col * 165
                rect_actuel.y = 82 + row * 112

            positions.append({
                "surface": data["surface"],
                "rect": rect_actuel,
                "rect_correct": data["rect_correct"],
                "marge": data["marge"],
                "bien_placee": False,
            })
        return positions, miniature

    niveau_actuel = max(1, min(nb_niveaux_max, int(niveau_initial)))
    positions_pieces, miniature_actuelle = charger_niveau(niveau_actuel)
    competition.niveau_actuel = niveau_actuel
    if competition.est_en_salle():
        competition.envoyer_maj_score(niveau_actuel)

    piece_selectionnee = None
    drag_origin = None
    niveau_termine = False
    afficher_classement = False
    shake_frames = 0

    panneau_live_rect = pygame.Rect(756, 470, 330, 215)
    btn_quitter_rect = pygame.Rect(585, 636, 155, 42)
    btn_classement_rect = pygame.Rect(405, 636, 168, 42)
    btn_suivant_rect = pygame.Rect(LARGEUR // 2 - 135, 425, 270, 54)
    btn_retour_menu_rect = pygame.Rect(LARGEUR // 2 - 140, 575, 280, 52)

    def passer_niveau_suivant():
        nonlocal niveau_actuel, positions_pieces, miniature_actuelle, piece_selectionnee, niveau_termine, afficher_classement
        if niveau_actuel < nb_niveaux_max:
            niveau_actuel += 1
            positions_pieces, miniature_actuelle = charger_niveau(niveau_actuel)
            piece_selectionnee = None
            niveau_termine = False
            manager.next_level()
            competition.niveau_actuel = niveau_actuel
            competition.envoyer_maj_score(niveau_actuel)
        else:
            manager.state = "completed"
            manager.stop_music()
            competition.enregistrer_resultat(
                pseudo=competition.pseudo,
                niveau=niveau_actuel,
                victoire=True,
                statut="Terminé",
            )
            afficher_classement = True

    def tenter_poser_piece():
        nonlocal piece_selectionnee, niveau_termine, afficher_classement, shake_frames
        if piece_selectionnee is None:
            return
        m = piece_selectionnee["marge"]
        cible_x = piece_selectionnee["rect_correct"].x - m
        cible_y = piece_selectionnee["rect_correct"].y - m
        tolerance = diff_cfg["tolerance"]

        if (
            abs(piece_selectionnee["rect"].x - cible_x) < tolerance
            and abs(piece_selectionnee["rect"].y - cible_y) < tolerance
        ):
            piece_selectionnee["rect"].topleft = (cible_x, cible_y)
            piece_selectionnee["bien_placee"] = True
            manager.play_snap()
            pts = int(round(25 * diff_cfg["score_mult"]))
            competition.enregistrer_coup(correct=True, points=pts)
            competition.envoyer_maj_score(niveau_actuel)
            if vibration_on:
                shake_frames = 4
        else:
            manager.play_error()
            competition.enregistrer_coup(correct=False)
            if vibration_on:
                shake_frames = 6

        piece_selectionnee = None

        if all(item["bien_placee"] for item in positions_pieces):
            niveau_termine = True
            bonus_temps = int(manager.remaining_time * diff_cfg["score_mult"])
            competition.ajouter_points(correct=True, points=100 + bonus_temps)
            competition.envoyer_maj_score(niveau_actuel)
            manager.win()
            if niveau_actuel >= nb_niveaux_max:
                manager.state = "completed"
                competition.enregistrer_resultat(
                    pseudo=competition.pseudo,
                    niveau=niveau_actuel,
                    victoire=True,
                    statut="Terminé",
                )
                afficher_classement = True

    en_cours = True
    while en_cours:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                manager.stop_music()
                return "QUITTE"

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    manager.stop_music()
                    if competition.est_en_salle() and not competition.resultat_enregistre:
                        competition.enregistrer_resultat(
                            pseudo=competition.pseudo,
                            niveau=niveau_actuel,
                            victoire=False,
                            statut="Quitté",
                        )
                    return "MENU"

                if afficher_classement:
                    if event.key == pygame.K_RETURN:
                        manager.stop_music()
                        return "MENU"
                    continue

                if event.key == pygame.K_c:
                    if not competition.resultat_enregistre:
                        competition.enregistrer_resultat(
                            pseudo=competition.pseudo,
                            niveau=niveau_actuel,
                            victoire=niveau_termine,
                            statut="Terminé",
                        )
                    manager.stop_music()
                    afficher_classement = True

                elif niveau_termine and event.key in (pygame.K_n, pygame.K_SPACE):
                    play_ui_click(sound_on)
                    passer_niveau_suivant()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos

                if afficher_classement:
                    if btn_retour_menu_rect.collidepoint(pos):
                        play_ui_click(sound_on)
                        manager.stop_music()
                        return "MENU"
                    continue

                if niveau_termine and manager.state == "success" and btn_suivant_rect.collidepoint(pos):
                    play_ui_click(sound_on)
                    passer_niveau_suivant()
                    continue

                if btn_quitter_rect.collidepoint(pos):
                    play_ui_click(sound_on)
                    manager.stop_music()
                    if competition.est_en_salle() and not competition.resultat_enregistre:
                        competition.enregistrer_resultat(
                            pseudo=competition.pseudo,
                            niveau=niveau_actuel,
                            victoire=False,
                            statut="Quitté",
                        )
                    return "MENU"

                if btn_classement_rect.collidepoint(pos):
                    play_ui_click(sound_on)
                    manager.stop_music()
                    if not competition.resultat_enregistre:
                        competition.enregistrer_resultat(
                            pseudo=competition.pseudo,
                            niveau=niveau_actuel,
                            victoire=niveau_termine,
                            statut="Terminé",
                        )
                    afficher_classement = True
                    continue

                if not niveau_termine and manager.state == "playing":
                    if piece_selectionnee is None:
                        for item in reversed(positions_pieces):
                            if not item["bien_placee"] and item["rect"].collidepoint(pos):
                                piece_selectionnee = item
                                drag_origin = pos
                                positions_pieces.remove(item)
                                positions_pieces.append(item)
                                break
                    else:
                        tenter_poser_piece()

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if piece_selectionnee is not None and drag_origin is not None and not afficher_classement:
                    dist = abs(event.pos[0] - drag_origin[0]) + abs(event.pos[1] - drag_origin[1])
                    if dist > 14:
                        tenter_poser_piece()
                    drag_origin = None

            elif event.type == pygame.MOUSEMOTION:
                if piece_selectionnee is not None and manager.state == "playing" and not afficher_classement:
                    piece_selectionnee["rect"].center = event.pos

        if not afficher_classement:
            manager.update()
            competition.vies = manager.lives
            if manager.state == "game_over":
                piece_selectionnee = None
                if not competition.resultat_enregistre:
                    competition.enregistrer_resultat(
                        pseudo=competition.pseudo,
                        niveau=niveau_actuel,
                        victoire=False,
                        statut="Éliminé",
                    )
                afficher_classement = True
            elif manager.state != "playing":
                piece_selectionnee = None

        ox = random.randint(-3, 3) if shake_frames > 0 else 0
        oy = random.randint(-3, 3) if shake_frames > 0 else 0
        if shake_frames > 0:
            shake_frames -= 1

        fenetre.fill(COULEUR_TAPIS_FOND)

        cadre_total = pygame.Rect(DEPART_X + ox, DEPART_Y + oy, TAILLE_PUZZLE, TAILLE_PUZZLE)
        pygame.draw.rect(fenetre, COULEUR_ZONE_JEU, cadre_total, border_radius=6)
        pygame.draw.rect(fenetre, COULEUR_CADRE, cadre_total, 2, border_radius=6)

        # Grille 4x4 (16 pièces)
        g = 4
        pas = TAILLE_PUZZLE // g
        couleur_grille = (42, 54, 88) if diff_cfg["key"] != "Difficile" else (24, 30, 48)
        for idx_g in range(1, g):
            pygame.draw.line(
                fenetre,
                couleur_grille,
                (DEPART_X + ox + idx_g * pas, DEPART_Y + oy),
                (DEPART_X + ox + idx_g * pas, DEPART_Y + oy + TAILLE_PUZZLE),
                1,
            )
            pygame.draw.line(
                fenetre,
                couleur_grille,
                (DEPART_X + ox, DEPART_Y + oy + idx_g * pas),
                (DEPART_X + ox + TAILLE_PUZZLE, DEPART_Y + oy + idx_g * pas),
                1,
            )

        for item in positions_pieces:
            if item["bien_placee"]:
                fenetre.blit(item["surface"], (item["rect"].x + ox, item["rect"].y + oy))
        for item in positions_pieces:
            if not item["bien_placee"]:
                fenetre.blit(item["surface"], item["rect"])

        mini_rect = pygame.Rect(DEPART_X, 588, 92, 92)
        pygame.draw.rect(fenetre, COULEUR_CADRE, mini_rect.inflate(4, 4), 2, border_radius=6)
        fenetre.blit(miniature_actuelle, mini_rect.topleft)

        places_ok = sum(1 for item in positions_pieces if item["bien_placee"])
        lbl_mod = police_ui.render(f"16 pièces ({places_ok}/16)", True, theme_color)
        fenetre.blit(lbl_mod, (DEPART_X + 104, 594))
        lbl_aide = police_ui.render(f"Mode : {diff_cfg['key']}", True, (185, 205, 235))
        fenetre.blit(lbl_aide, (DEPART_X + 104, 616))

        pygame.draw.rect(fenetre, (32, 95, 195), btn_classement_rect, border_radius=12)
        pygame.draw.rect(fenetre, theme_color, btn_classement_rect, 2, border_radius=12)
        txt_cl = police_btn.render("CLASSEMENT", True, BLANC)
        fenetre.blit(txt_cl, txt_cl.get_rect(center=btn_classement_rect.center))

        pygame.draw.rect(fenetre, (145, 45, 65), btn_quitter_rect, border_radius=12)
        pygame.draw.rect(fenetre, (235, 110, 125), btn_quitter_rect, 2, border_radius=12)
        txt_qt = police_btn.render("QUITTER", True, BLANC)
        fenetre.blit(txt_qt, txt_qt.get_rect(center=btn_quitter_rect.center))

        competition.afficher_classement_live_panneau(fenetre, panneau_live_rect, accent_color=theme_color)

        manager.draw_hud(
            fenetre,
            pseudo=competition.pseudo,
            score=competition.score,
            code_salle=competition.code_salle,
        )

        if afficher_classement:
            competition.afficher_ecran_classement(
                fenetre,
                bouton_retour_rect=btn_retour_menu_rect,
                accent_color=theme_color,
            )
        elif niveau_termine:
            manager.draw_end_screen(
                fenetre,
                next_btn_rect=btn_suivant_rect if manager.state == "success" else None,
            )

        pygame.display.flip()
        horloge.tick(60)

    return "MENU"


if __name__ == "__main__":
    lancer_jeu_puzzle(1)
