import random
import socket
import string
import threading
import time
from network import envoyer_message, nettoyer_socket, recevoir_message

HOST = "0.0.0.0"
PORT = 5000

salles = {}
lock = threading.Lock()
_serveur_actif = False
_serveur_lock = threading.Lock()


def nettoyer_pseudo(pseudo):
    if pseudo is None:
        return ""
    return " ".join(str(pseudo).strip().split())[:20]


def generer_code():
    code = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
    while code in salles:
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return code


def liste_joueurs(salle):
    return [
        {
            "pseudo": info["pseudo"],
            "est_hote": info["pseudo"] == salle["createur"],
            "score": info["score"],
            "statut": info["statut"],
        }
        for info in salle["joueurs_info"].values()
    ]


def construire_classement(salle):
    classement = []
    for info in salle["joueurs_info"].values():
        classement.append({
            "pseudo": info["pseudo"],
            "score": int(info["score"]),
            "temps": round(float(info["temps"]), 2),
            "coups": int(info["coups"]),
            "niveau": int(info["niveau"]),
            "vies": int(info["vies"]),
            "statut": info["statut"],
            "termine": bool(info["termine"]),
        })

    classement.sort(
        key=lambda x: (-x["score"], -x["niveau"], x["temps"], x["coups"], x["pseudo"].lower())
    )
    return classement


def diffuser(code, message):
    salle = salles.get(code)
    if not salle:
        return
    for sock in list(salle["joueurs"].values()):
        envoyer_message(sock, message)


def retirer_joueur_de_salle(code, pseudo):
    if not code or not pseudo or code not in salles:
        return
    salle = salles[code]
    salle["joueurs"].pop(pseudo, None)
    salle["joueurs_info"].pop(pseudo, None)

    if len(salle["joueurs"]) == 0:
        del salles[code]
        return

    if salle["createur"] == pseudo:
        nouveau_hote = next(iter(salle["joueurs"].keys()))
        salle["createur"] = nouveau_hote
        if nouveau_hote in salle["joueurs_info"]:
            salle["joueurs_info"][nouveau_hote]["est_hote"] = True

    diffuser(code, {
        "action": "joueurs_maj",
        "code_salle": code,
        "createur": salle["createur"],
        "difficulte": salle.get("difficulte", "Moyen"),
        "joueurs": liste_joueurs(salle),
        "message": f"{pseudo} a quitté la salle.",
    })


def gerer_client(client, adresse):
    pseudo = None
    salle_actuelle = None
    print("Nouvelle connexion :", adresse)

    try:
        while True:
            message = recevoir_message(client)
            if not message:
                break

            action = message.get("action")

            if action == "creer_salle":
                nom = nettoyer_pseudo(message.get("pseudo"))
                if not nom:
                    envoyer_message(client, {
                        "action": "erreur",
                        "message": "Veuillez saisir votre nom avant de créer une salle.",
                    })
                    continue

                difficulte = str(message.get("difficulte", "Moyen")).strip()
                if difficulte not in ("Facile", "Moyen", "Difficile"):
                    difficulte = "Moyen"

                with lock:
                    if salle_actuelle and pseudo:
                        retirer_joueur_de_salle(salle_actuelle, pseudo)

                    pseudo = nom
                    code = generer_code()
                    salles[code] = {
                        "createur": pseudo,
                        "difficulte": difficulte,
                        "joueurs": {pseudo: client},
                        "joueurs_info": {
                            pseudo: {
                                "pseudo": pseudo,
                                "score": 0,
                                "temps": 0.0,
                                "coups": 0,
                                "niveau": 1,
                                "vies": 3,
                                "statut": "En attente",
                                "est_hote": True,
                                "termine": False,
                            }
                        },
                        "etat": "en_attente",
                        "debut": None,
                    }
                    salle_actuelle = code
                    joueurs = liste_joueurs(salles[code])

                print(f"[SALLE CRÉÉE] Code : {code} | Hôte : {pseudo} | Difficulté : {difficulte}")
                envoyer_message(client, {
                    "action": "salle_creee",
                    "code_salle": code,
                    "pseudo": pseudo,
                    "createur": pseudo,
                    "difficulte": difficulte,
                    "joueurs": joueurs,
                    "message": f"Salle {code} créée ! Partagez ce code aux joueurs.",
                })

            elif action == "rejoindre_salle":
                nom = nettoyer_pseudo(message.get("pseudo"))
                code = str(message.get("code_salle", "")).strip().upper()

                if not code:
                    envoyer_message(client, {
                        "action": "erreur",
                        "message": "Veuillez saisir le code de la salle.",
                    })
                    continue

                if not nom:
                    envoyer_message(client, {
                        "action": "erreur",
                        "message": "Veuillez saisir votre nom de joueur.",
                    })
                    continue

                with lock:
                    if code not in salles:
                        envoyer_message(client, {
                            "action": "erreur",
                            "message": f"Salle '{code}' introuvable.",
                        })
                        continue

                    salle = salles[code]
                    if salle["etat"] != "en_attente":
                        envoyer_message(client, {
                            "action": "erreur",
                            "message": "Cette partie a déjà commencé.",
                        })
                        continue

                    noms_existants = {j.lower() for j in salle["joueurs"].keys()}
                    if nom.lower() in noms_existants:
                        envoyer_message(client, {
                            "action": "erreur",
                            "message": f"Le nom '{nom}' est déjà pris dans cette salle.",
                        })
                        continue

                    if salle_actuelle and pseudo:
                        retirer_joueur_de_salle(salle_actuelle, pseudo)

                    pseudo = nom
                    salle_actuelle = code
                    salle["joueurs"][pseudo] = client
                    salle["joueurs_info"][pseudo] = {
                        "pseudo": pseudo,
                        "score": 0,
                        "temps": 0.0,
                        "coups": 0,
                        "niveau": 1,
                        "vies": 3,
                        "statut": "En attente",
                        "est_hote": False,
                        "termine": False,
                    }

                    joueurs = liste_joueurs(salle)
                    createur = salle["createur"]
                    difficulte = salle.get("difficulte", "Moyen")

                print(f"[SALLE {code}] {pseudo} a rejoint la salle.")
                envoyer_message(client, {
                    "action": "rejoint_succes",
                    "code_salle": code,
                    "pseudo": pseudo,
                    "createur": createur,
                    "difficulte": difficulte,
                    "joueurs": joueurs,
                    "message": f"Connecté à la salle {code} ! En attente de l'hôte...",
                })

                diffuser(code, {
                    "action": "joueurs_maj",
                    "code_salle": code,
                    "createur": createur,
                    "difficulte": difficulte,
                    "joueurs": joueurs,
                    "nouveau_joueur": pseudo,
                    "message": f"{pseudo} a rejoint la salle !",
                })

            elif action == "quitter_salle":
                with lock:
                    if salle_actuelle and pseudo:
                        retirer_joueur_de_salle(salle_actuelle, pseudo)
                        salle_actuelle = None
                        pseudo = None

            elif action == "lancer_partie":
                with lock:
                    salle = salles.get(salle_actuelle)
                    if not salle:
                        envoyer_message(client, {
                            "action": "erreur",
                            "message": "Aucune salle active.",
                        })
                        continue

                    if salle["createur"] != pseudo:
                        envoyer_message(client, {
                            "action": "erreur",
                            "message": "Seul l'hôte peut lancer la partie.",
                        })
                        continue

                    if salle["etat"] != "en_attente":
                        continue

                    salle["etat"] = "en_cours"
                    salle["debut"] = time.time()
                    for info in salle["joueurs_info"].values():
                        info["score"] = 0
                        info["temps"] = 0.0
                        info["coups"] = 0
                        info["niveau"] = 1
                        info["vies"] = 3
                        info["statut"] = "En jeu"
                        info["termine"] = False

                    classement = construire_classement(salle)
                    joueurs = liste_joueurs(salle)
                    difficulte = salle.get("difficulte", "Moyen")

                    print(f"[DÉPART SALLE {salle_actuelle}] Niveau 1 lancé par {pseudo} ({len(joueurs)} joueurs)")
                    diffuser(salle_actuelle, {
                        "action": "depart",
                        "code_salle": salle_actuelle,
                        "niveau": 1,
                        "difficulte": difficulte,
                        "joueurs": joueurs,
                        "classement": classement,
                        "message": "La partie commence ! Niveau 1 pour tous les joueurs !",
                    })

            elif action == "maj_score":
                with lock:
                    salle = salles.get(salle_actuelle)
                    if salle and pseudo in salle["joueurs_info"] and salle["etat"] == "en_cours":
                        info = salle["joueurs_info"][pseudo]
                        if not info["termine"]:
                            info["score"] = max(0, int(message.get("score", info["score"])))
                            info["coups"] = max(0, int(message.get("coups", info["coups"])))
                            info["niveau"] = max(1, int(message.get("niveau", info["niveau"])))
                            info["vies"] = max(0, int(message.get("vies", info["vies"])))
                            if salle["debut"] is not None:
                                info["temps"] = round(time.time() - salle["debut"], 2)
                            info["statut"] = str(message.get("statut", "En jeu"))

                            diffuser(salle_actuelle, {
                                "action": "classement",
                                "final": False,
                                "classement": construire_classement(salle),
                                "message": "",
                            })

            elif action == "valider_puzzle":
                with lock:
                    salle = salles.get(salle_actuelle)
                    if salle and pseudo in salle["joueurs_info"] and salle["etat"] in ("en_cours", "termine"):
                        info = salle["joueurs_info"][pseudo]
                        coups = max(0, int(message.get("coups", info["coups"])))
                        temps_serveur = round(time.time() - salle["debut"], 2) if salle["debut"] else 0.0
                        score_client = message.get("score")
                        if score_client is not None:
                            score = max(0, int(score_client))
                        else:
                            score = max(1000 - int(temps_serveur * 10) - coups * 5, 100)

                        info["score"] = score
                        info["temps"] = temps_serveur
                        info["coups"] = coups
                        info["niveau"] = max(1, int(message.get("niveau", info["niveau"])))
                        info["vies"] = max(0, int(message.get("vies", info["vies"])))
                        info["statut"] = str(message.get("statut", "Terminé"))
                        info["termine"] = True

                        tous_termines = all(j["termine"] for j in salle["joueurs_info"].values())
                        if tous_termines:
                            salle["etat"] = "termine"

                        diffuser(salle_actuelle, {
                            "action": "classement",
                            "final": tous_termines,
                            "classement": construire_classement(salle),
                            "message": f"{pseudo} a terminé avec {score} pts !",
                        })

    except Exception as erreur:
        print("Erreur client :", erreur)

    finally:
        print("Déconnexion :", pseudo or adresse)
        with lock:
            if salle_actuelle and pseudo:
                retirer_joueur_de_salle(salle_actuelle, pseudo)
        nettoyer_socket(client)
        try:
            client.close()
        except OSError:
            pass


def _boucle_serveur(serveur_sock, host, port):
    global _serveur_actif
    print(f"Serveur Pixel Puzzle Arena en écoute sur {host}:{port}")
    try:
        while True:
            client, adresse = serveur_sock.accept()
            thread = threading.Thread(target=gerer_client, args=(client, adresse), daemon=True)
            thread.start()
    except OSError:
        pass
    finally:
        with _serveur_lock:
            _serveur_actif = False


def demarrer_serveur_arriere_plan(host=HOST, port=PORT):
    """Démarre le serveur TCP dans un thread daemon s'il n'écoute pas encore sur ce port."""
    global _serveur_actif
    with _serveur_lock:
        if _serveur_actif:
            return True
        serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            serveur.bind((host, port))
            serveur.listen()
        except OSError:
            try:
                serveur.close()
            except OSError:
                pass
            return False

        _serveur_actif = True
        thread = threading.Thread(target=_boucle_serveur, args=(serveur, host, port), daemon=True)
        thread.start()
        return True


def demarrer_serveur(host=HOST, port=PORT):
    serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    serveur.bind((host, port))
    serveur.listen()
    _boucle_serveur(serveur, host, port)


if __name__ == "__main__":
    demarrer_serveur()