import importlib
import socket
import threading
import time
from network import envoyer_message, nettoyer_socket, recevoir_message

try:
    pygame = importlib.import_module("pygame")
except ImportError:
    pygame = None


LARGEUR_DEFAUT = 1100
HAUTEUR_DEFAUT = 700

BLANC = (245, 247, 255)
NOIR_TRANSPARENT = (8, 12, 25, 232)
VERT = (60, 220, 140)
DORE = (255, 205, 65)
ROUGE = (235, 85, 85)
GRIS = (175, 185, 200)
BLEU = (55, 210, 255)
BLEU_FONCE = (35, 105, 230)
FOND_CARTE = (18, 25, 52)


def _cle_tri_classement(entree):
    """Trie du meilleur score au moins bon, puis par niveau, temps et coups."""
    return (
        -int(entree.get("score", 0)),
        -int(entree.get("niveau", 1)),
        float(entree.get("temps", 0.0)),
        int(entree.get("coups", 0)),
        str(entree.get("pseudo", "")).lower(),
    )


class GestionnaireCompetition:
    """Gère la partie locale, les salles multijoueurs, les scores en direct et le classement."""

    classement_local = []

    def __init__(self, temps_limite_minutes=7, pseudo="Joueur 1"):
        self.pseudo = self._nettoyer_pseudo(pseudo)
        self.temps_limite_minutes = max(1, int(temps_limite_minutes))
        self.intervalle_vie = self.temps_limite_minutes * 60

        self.score = 0
        self.coups = 0
        self.niveau_actuel = 1
        self.vies_max = 3
        self.vies = self.vies_max

        self.debut = None
        self.dernier_controle = None
        self.temps_total = 0.0
        self.etat = "pret"  # pret, en_cours, gagne, perdu, termine
        self.resultat_enregistre = False

        self._lock = threading.Lock()
        self.classement = []
        self.joueurs_salle = []
        self.code_salle = None
        self.createur_salle = None
        self.difficulte_salle = "Moyen"
        self.est_hote = False
        self.partie_demarree = False
        self.niveau_depart = 1
        self.classement_final_recu = False
        self.message_reseau = ""
        self.erreur_reseau = ""
        self.evenement_lobby = ""

        self.socket = None
        self._hote_connecte = None
        self._port_connecte = None
        self._thread_reception = None
        self._arreter_reception = threading.Event()

        self.police = None
        self.police_petite = None
        self.police_titre = None
        self._init_polices_si_possible()

    def _init_polices_si_possible(self):
        if pygame is None:
            return
        if not pygame.font.get_init():
            pygame.font.init()
        self.police = pygame.font.SysFont("Arial", 24, bold=True)
        self.police_petite = pygame.font.SysFont("Arial", 18, bold=True)
        self.police_titre = pygame.font.SysFont("Arial", 38, bold=True)

    @staticmethod
    def _nettoyer_pseudo(pseudo, defaut="Joueur 1"):
        if pseudo is None:
            return defaut
        nettoye = " ".join(str(pseudo).strip().split())
        return nettoye[:20] if nettoye else defaut

    def definir_pseudo(self, pseudo):
        self.pseudo = self._nettoyer_pseudo(pseudo)
        return self.pseudo

    def reinitialiser_partie(self):
        """Remet à zéro les compteurs locaux avant de commencer une nouvelle partie."""
        self.score = 0
        self.coups = 0
        self.niveau_actuel = 1
        self.vies = self.vies_max
        self.debut = None
        self.dernier_controle = None
        self.temps_total = 0.0
        self.etat = "pret"
        self.resultat_enregistre = False
        with self._lock:
            self.classement_final_recu = False

    # ------------------------------------------------------------------
    # Chronomètre, vies et score
    # ------------------------------------------------------------------

    def demarrer_chronometre(self):
        maintenant = time.monotonic()
        self.debut = maintenant
        self.dernier_controle = maintenant
        self.temps_total = 0.0
        self.etat = "en_cours"
        self.resultat_enregistre = False

    def obtenir_temps_total(self):
        if self.debut is None:
            return round(self.temps_total, 2)
        if self.etat == "en_cours":
            return round(time.monotonic() - self.debut, 2)
        return round(self.temps_total, 2)

    def arreter_chronometre(self, victoire=False):
        if self.debut is not None and self.etat == "en_cours":
            self.temps_total = time.monotonic() - self.debut
        if self.etat == "en_cours":
            self.etat = "gagne" if victoire else "termine"
        return round(self.temps_total, 2)

    def verifier_temps_ecoule(self):
        if self.etat != "en_cours" or self.debut is None:
            return
        maintenant = time.monotonic()
        ecoule = maintenant - self.dernier_controle
        while ecoule >= self.intervalle_vie and self.vies > 0:
            self.vies -= 1
            self.dernier_controle += self.intervalle_vie
            ecoule -= self.intervalle_vie
        if self.vies <= 0:
            self.vies = 0
            self.etat = "perdu"
            self.arreter_chronometre(victoire=False)

    def verifier_defaite(self):
        return self.vies <= 0 or self.etat == "perdu"

    def ajouter_points(self, correct=True, points=20):
        if self.etat != "en_cours":
            return self.score
        if correct:
            self.score += int(points)
        return self.score

    def enregistrer_coup(self, correct=False, points=25):
        if self.etat == "en_cours":
            self.coups += 1
            if correct:
                self.score += int(points)
        return self.score

    # ------------------------------------------------------------------
    # Résultats et classement
    # ------------------------------------------------------------------

    def ajouter_joueur_classement(self, pseudo, score, temps=0.0, coups=0, niveau=1, statut="Terminé"):
        nom = self._nettoyer_pseudo(pseudo, defaut="Joueur")
        nouvelle_entree = {
            "pseudo": nom,
            "score": int(score),
            "temps": round(max(0.0, float(temps)), 2),
            "coups": max(0, int(coups)),
            "niveau": max(1, int(niveau)),
            "statut": statut,
            "termine": True,
        }
        existantes = [r for r in type(self).classement_local if r["pseudo"].lower() != nom.lower()]
        existantes.append(nouvelle_entree)
        existantes.sort(key=_cle_tri_classement)
        type(self).classement_local = existantes
        with self._lock:
            if not self.classement:
                self.classement = list(existantes)
        return self.obtenir_classement()

    def enregistrer_resultat(self, pseudo=None, temps=None, victoire=None, niveau=None, statut=None):
        if pseudo is not None:
            self.pseudo = self._nettoyer_pseudo(pseudo)
        if niveau is not None:
            self.niveau_actuel = int(niveau)

        if self.etat == "en_cours" and victoire is not None:
            self.arreter_chronometre(victoire=victoire)

        temps_final = self.obtenir_temps_total() if temps is None else float(temps)
        if statut is None:
            statut = "Éliminé" if self.verifier_defaite() else "Terminé"

        if not self.resultat_enregistre:
            self.ajouter_joueur_classement(
                pseudo=self.pseudo,
                score=self.score,
                temps=temps_final,
                coups=self.coups,
                niveau=self.niveau_actuel,
                statut=statut,
            )
            self.resultat_enregistre = True
            if self.est_en_salle():
                self.envoyer_resultat_serveur(niveau=self.niveau_actuel, statut=statut)

        return self.obtenir_classement()

    def obtenir_classement(self):
        with self._lock:
            source = list(self.classement) if self.classement else list(type(self).classement_local)

        propre = []
        for item in source:
            if isinstance(item, dict):
                propre.append({
                    "pseudo": self._nettoyer_pseudo(item.get("pseudo"), defaut="Joueur"),
                    "score": int(item.get("score", 0)),
                    "temps": round(max(0.0, float(item.get("temps", 0.0))), 2),
                    "coups": max(0, int(item.get("coups", 0))),
                    "niveau": max(1, int(item.get("niveau", 1))),
                    "statut": str(item.get("statut", "Terminé")),
                    "termine": bool(item.get("termine", False)),
                })
        propre.sort(key=_cle_tri_classement)
        return propre

    def obtenir_meilleur_score_local(self):
        classement = self.obtenir_classement()
        if not classement:
            return None
        return classement[0]

    def obtenir_joueurs_salle(self):
        with self._lock:
            return list(self.joueurs_salle)

    def est_en_salle(self):
        with self._lock:
            return self.socket is not None and self.code_salle is not None

    def consommer_depart(self):
        """Retourne (niveau_depart, difficulte) si le serveur a lancé la partie, sinon None."""
        with self._lock:
            if self.partie_demarree:
                self.partie_demarree = False
                return self.niveau_depart, self.difficulte_salle
        return None

    def consommer_evenement_lobby(self):
        with self._lock:
            evt = self.evenement_lobby
            self.evenement_lobby = ""
            return evt

    # ------------------------------------------------------------------
    # Affichage Pygame (Live scores pendant le jeu + Classement final)
    # ------------------------------------------------------------------

    def afficher_classement_live_panneau(self, fenetre, rect, accent_color=BLEU, titre_texte="SCORES DES JOUEURS"):
        """Affiche les scores de chaque joueur en direct dans un panneau latéral."""
        if pygame is None:
            return
        if self.police_petite is None:
            self._init_polices_si_possible()

        pygame.draw.rect(fenetre, FOND_CARTE, rect, border_radius=14)
        pygame.draw.rect(fenetre, accent_color, rect, 2, border_radius=14)

        titre = self.police_petite.render(titre_texte, True, DORE)
        fenetre.blit(titre, (rect.x + 14, rect.y + 10))
        pygame.draw.line(fenetre, (45, 70, 125), (rect.x + 10, rect.y + 36), (rect.right - 10, rect.y + 36), 1)

        classement = self.obtenir_classement()
        if not classement:
            classement = [{
                "pseudo": self.pseudo,
                "score": self.score,
                "niveau": self.niveau_actuel,
                "statut": "En jeu",
            }]

        for idx, joueur in enumerate(classement[:6], start=1):
            y = rect.y + 44 + (idx - 1) * 28
            if y + 24 > rect.bottom:
                break
            est_moi = joueur["pseudo"].lower() == self.pseudo.lower()
            couleur = DORE if idx == 1 else (VERT if est_moi else BLANC)
            nom_affiche = joueur["pseudo"][:12]
            ligne = f"{idx}. {nom_affiche}"
            score_txt = f"N{joueur.get('niveau', 1)} | {joueur['score']} pts"

            rendu_nom = self.police_petite.render(ligne, True, couleur)
            rendu_score = self.police_petite.render(score_txt, True, couleur)
            fenetre.blit(rendu_nom, (rect.x + 14, y))
            fenetre.blit(rendu_score, (rect.right - rendu_score.get_width() - 14, y))

    def afficher_ecran_classement(self, fenetre, bouton_retour_rect=None, accent_color=BLEU):
        """Affiche le classement final avec les noms des joueurs et leurs scores."""
        if pygame is None:
            return
        if self.police is None:
            self._init_polices_si_possible()

        largeur, hauteur = fenetre.get_size()
        overlay = pygame.Surface((largeur, hauteur), pygame.SRCALPHA)
        overlay.fill(NOIR_TRANSPARENT)
        fenetre.blit(overlay, (0, 0))

        titre = self.police_titre.render("CLASSEMENT DES JOUEURS", True, DORE)
        fenetre.blit(titre, titre.get_rect(center=(largeur // 2, 85)))

        sous_titre_txt = (
            f"Salle {self.code_salle} — Scores finaux"
            if self.code_salle
            else "Résultat de la partie"
        )
        sous_titre = self.police_petite.render(sous_titre_txt, True, accent_color)
        fenetre.blit(sous_titre, sous_titre.get_rect(center=(largeur // 2, 126)))

        classement = self.obtenir_classement()
        if not classement:
            classement = [{
                "pseudo": self.pseudo,
                "score": self.score,
                "temps": self.obtenir_temps_total(),
                "coups": self.coups,
                "niveau": self.niveau_actuel,
                "statut": "Éliminé" if self.verifier_defaite() else "Terminé",
            }]

        panneau_largeur = min(960, largeur - 100)
        panneau_gauche = (largeur - panneau_largeur) // 2
        panneau = pygame.Rect(panneau_gauche, 155, panneau_largeur, 395)
        pygame.draw.rect(fenetre, FOND_CARTE, panneau, border_radius=16)
        pygame.draw.rect(fenetre, accent_color, panneau, 2, border_radius=16)

        col_rang = panneau_gauche + 28
        col_joueur = panneau_gauche + 115
        col_score = panneau_gauche + 380
        col_niveau = panneau_gauche + 520
        col_temps = panneau_gauche + 635
        col_coups = panneau_gauche + 755
        col_statut = panneau_gauche + 845

        entetes = ("RANG", "JOUEUR", "SCORE", "NIVEAU", "TEMPS", "COUPS", "STATUT")
        positions_x = (col_rang, col_joueur, col_score, col_niveau, col_temps, col_coups, col_statut)

        for entete, x in zip(entetes, positions_x):
            rendu = self.police_petite.render(entete, True, accent_color)
            fenetre.blit(rendu, (x, panneau.y + 18))

        pygame.draw.line(
            fenetre,
            (55, 85, 145),
            (panneau.x + 18, panneau.y + 46),
            (panneau.right - 18, panneau.y + 46),
            1,
        )

        for rang, joueur in enumerate(classement[:8], start=1):
            y = panneau.y + 58 + (rang - 1) * 40
            est_courant = joueur["pseudo"].lower() == self.pseudo.lower()
            couleur = DORE if rang == 1 else (VERT if est_courant else BLANC)

            valeurs = (
                f"#{rang}",
                joueur["pseudo"][:16],
                f"{joueur['score']} pts",
                f"Niv. {joueur.get('niveau', 1)}",
                f"{joueur['temps']:.1f}s",
                str(joueur["coups"]),
                joueur.get("statut", "Terminé")[:10],
            )
            for valeur, x in zip(valeurs, positions_x):
                rendu = self.police_petite.render(valeur, True, couleur)
                fenetre.blit(rendu, (x, y))

        if bouton_retour_rect is not None:
            pygame.draw.rect(fenetre, BLEU_FONCE, bouton_retour_rect, border_radius=18)
            pygame.draw.rect(fenetre, accent_color, bouton_retour_rect, 2, border_radius=18)
            txt_btn = self.police.render("RETOUR AU MENU", True, BLANC)
            fenetre.blit(txt_btn, txt_btn.get_rect(center=bouton_retour_rect.center))

        msg = self.message_reseau or "Appuyez sur ÉCHAP ou cliquez sur RETOUR AU MENU."
        rendu_msg = self.police_petite.render(msg[:85], True, GRIS)
        fenetre.blit(rendu_msg, rendu_msg.get_rect(center=(largeur // 2, hauteur - 30)))

    # ------------------------------------------------------------------
    # Communication TCP avec seveur.py
    # ------------------------------------------------------------------

    def connecter_serveur(self, host="127.0.0.1", port=5000):
        cible_host = (host or "127.0.0.1").strip() or "127.0.0.1"
        cible_port = int(port)
        with self._lock:
            deja_connecte = (self.socket is not None and self._hote_connecte==cible_host and self._port_connecte==cible_port)
        if deja_connecte:
            return True
        if self.socket is not None:
            self.fermer_connexion() 

        try:
            sock = socket.create_connection((cible_host, cible_port), timeout=4)
            sock.settimeout(None)
            with self._lock:
                self.socket = sock
                self._hote_connecte = cible_host
                self._port_connecte = cible_port
                self.erreur_reseau = ""
                self.message_reseau = "Connecté au serveur !"
            self._arreter_reception.clear()
            self._thread_reception = threading.Thread(target=self._ecouter_serveur, daemon=True)
            self._thread_reception.start()
            return True
        except OSError as erreur:
            with self._lock:
                self.socket = None
                self._hote_connecte = None
                self._port_connecte = None
                self.erreur_reseau = f"Connexion impossible : {erreur}"
                self.message_reseau = self.erreur_reseau
            return False

    def _envoyer(self, donnees):
        with self._lock:
            sock = self.socket
        if sock is None:
            return False
        ok = envoyer_message(sock, donnees)
        if not ok:
            with self._lock:
                self.erreur_reseau = "Erreur d'envoi vers le serveur."
        return ok

    def _verifier_est_hote(self, createur, joueurs):
        if createur and str(createur).strip().lower() == self.pseudo.strip().lower():
            return True
        for j in joueurs or []:
            if str(j.get("pseudo", "")).strip().lower() == self.pseudo.strip().lower() and j.get("est_hote"):
                return True
        return False

    def _ecouter_serveur(self):
        while not self._arreter_reception.is_set():
            with self._lock:
                sock = self.socket
            if sock is None:
                break

            reponse = recevoir_message(sock)
            if not reponse:
                break

            action = reponse.get("action")
            msg = reponse.get("message", "")

            with self._lock:
                if msg:
                    self.message_reseau = msg

                if action == "erreur":
                    self.erreur_reseau = msg or "Erreur serveur."

                elif action == "salle_creee":
                    self.erreur_reseau = ""
                    self.code_salle = reponse.get("code_salle")
                    self.createur_salle = reponse.get("createur", self.pseudo)
                    self.difficulte_salle = reponse.get("difficulte", self.difficulte_salle)
                    self.joueurs_salle = reponse.get("joueurs", [])
                    self.est_hote = True
                    self.partie_demarree = False
                    self.evenement_lobby = f"Salle {self.code_salle} créée !"

                elif action == "rejoint_succes":
                    self.erreur_reseau = ""
                    self.code_salle = reponse.get("code_salle")
                    self.createur_salle = reponse.get("createur")
                    self.difficulte_salle = reponse.get("difficulte", self.difficulte_salle)
                    self.joueurs_salle = reponse.get("joueurs", [])
                    self.est_hote = self._verifier_est_hote(self.createur_salle, self.joueurs_salle)
                    self.partie_demarree = False
                    self.evenement_lobby = f"Connecté à la salle {self.code_salle}"

                elif action == "joueurs_maj":
                    self.createur_salle = reponse.get("createur", self.createur_salle)
                    self.difficulte_salle = reponse.get("difficulte", self.difficulte_salle)
                    self.joueurs_salle = reponse.get("joueurs", [])
                    self.est_hote = self._verifier_est_hote(self.createur_salle, self.joueurs_salle)
                    if msg:
                        self.evenement_lobby = msg

                elif action == "depart":
                    self.erreur_reseau = ""
                    self.niveau_depart = int(reponse.get("niveau", 1))
                    self.difficulte_salle = reponse.get("difficulte", self.difficulte_salle)
                    self.joueurs_salle = reponse.get("joueurs", self.joueurs_salle)
                    self.classement = reponse.get("classement", self.classement)
                    self.classement_final_recu = False
                    self.partie_demarree = True

                elif action == "classement":
                    self.classement = reponse.get("classement", [])
                    if reponse.get("final"):
                        self.classement_final_recu = True

        with self._lock:
            if not self._arreter_reception.is_set():
                self.message_reseau = "Connexion au serveur fermée."
            self.socket = None

    def creer_salle(self, pseudo=None, difficulte="Moyen"):
        self.pseudo = self._nettoyer_pseudo(pseudo or self.pseudo)
        with self._lock:
            self.erreur_reseau = ""
            self.code_salle = None
            self.difficulte_salle = difficulte
            self.partie_demarree = False
        return self._envoyer({
            "action": "creer_salle",
            "pseudo": self.pseudo,
            "difficulte": difficulte,
        })

    def rejoindre_salle(self, code_salle, pseudo=None):
        self.pseudo = self._nettoyer_pseudo(pseudo or self.pseudo)
        code = str(code_salle).strip().upper()
        with self._lock:
            self.erreur_reseau = ""
            self.code_salle = None
            self.partie_demarree = False
        return self._envoyer({
            "action": "rejoindre_salle",
            "pseudo": self.pseudo,
            "code_salle": code,
        })

    def quitter_salle(self):
        if self.socket is not None:
            self._envoyer({"action": "quitter_salle"})
        with self._lock:
            self.code_salle = None
            self.createur_salle = None
            self.est_hote = False
            self.joueurs_salle = []
            self.partie_demarree = False
            self.classement = []

    def lancer_partie_reseau(self):
        return self._envoyer({"action": "lancer_partie"})

    def envoyer_maj_score(self, niveau):
        if not self.est_en_salle():
            return False
        self.niveau_actuel = int(niveau)
        return self._envoyer({
            "action": "maj_score",
            "pseudo": self.pseudo,
            "score": int(self.score),
            "niveau": int(niveau),
            "coups": int(self.coups),
            "vies": int(self.vies),
            "statut": "En jeu",
        })

    def envoyer_resultat_serveur(self, niveau=None, statut="Terminé"):
        if niveau is not None:
            self.niveau_actuel = int(niveau)
        return self._envoyer({
            "action": "valider_puzzle",
            "pseudo": self.pseudo,
            "score": int(self.score),
            "temps": self.obtenir_temps_total(),
            "coups": int(self.coups),
            "niveau": int(self.niveau_actuel),
            "vies": int(self.vies),
            "statut": statut,
        })

    def fermer_connexion(self):
        self._arreter_reception.set()
        with self._lock:
            sock = self.socket
            self.socket = None
            self.code_salle = None
            self.joueurs_salle = []
            self.est_hote = False
            self.partie_demarree = False
        if sock is not None:
            nettoyer_socket(sock)
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            try:
                sock.close()
            except OSError:
                pass
        self.message_reseau = "Déconnecté"
