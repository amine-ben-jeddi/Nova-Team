import socket
import threading
import time
import random
import string
from network import envoyer_message, recevoir_message

HOST = "0.0.0.0"
PORT = 5000

salles = {}
lock = threading.Lock()


# Generate a room code
def generer_code():
    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
    while code in salles:
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return code


# Send a message to all players in a room
def diffuser(code, message):
    for sock in salles[code]["joueurs"].values():
        envoyer_message(sock, message)


# Handle each connected player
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

            # Create a room
            if action == "creer_salle":
                pseudo = message.get("pseudo")

                with lock:
                    code = generer_code()

                    salles[code] = {
                        "createur": pseudo,
                        "joueurs": {pseudo: client},
                        "etat": "en_attente",
                        "debut": None,
                        "classement": []
                    }

                    salle_actuelle = code

                envoyer_message(client, {
                    "action": "salle_creee",
                    "code_salle": code,
                    "message": "Salle créée !"
                })

            # Join a room
            elif action == "rejoindre_salle":
                pseudo = message.get("pseudo")
                code = message.get("code_salle")

                with lock:
                    if code in salles and salles[code]["etat"] == "en_attente":

                        salle_actuelle = code
                        salles[code]["joueurs"][pseudo] = client

                        envoyer_message(client, {
                            "action": "rejoint_succes",
                            "code_salle": code
                        })

                        diffuser(code, {
                            "action": "info",
                            "message": pseudo + " a rejoint la salle !"
                        })

                    else:
                        envoyer_message(client, {
                            "action": "erreur",
                            "message": "Salle introuvable ou déjà commencée."
                        })

            # Start the game
            elif action == "lancer_partie":

                with lock:
                    salle = salles.get(salle_actuelle)

                    if salle and salle["createur"] == pseudo:
                        if salle["etat"] == "en_attente":

                            salle["etat"] = "en_cours"
                            salle["debut"] = time.time()

                            diffuser(salle_actuelle, {
                                "action": "depart",
                                "message": "La partie commence !"
                            })

            # Validate the puzzle
            elif action == "valider_puzzle":

                with lock:
                    salle = salles.get(salle_actuelle)

                    if salle and salle["etat"] == "en_cours":

                        coups = message.get("coups", 0)
                        temps = round(time.time() - salle["debut"], 2)

                        score = max(1000 - int(temps * 10) - coups * 5, 100)

                        resultat = {
                            "pseudo": pseudo,
                            "temps": temps,
                            "coups": coups,
                            "score": score
                        }

                        salle["classement"].append(resultat)

                        salle["classement"].sort(
                            key=lambda x: x["score"],
                            reverse=True
                        )

                        diffuser(salle_actuelle, {
                            "action": "classement",
                            "classement": salle["classement"],
                            "message": pseudo + " a terminé !"
                        })

    except Exception as e:
        print("Erreur :", e)

    finally:
        print("Déconnexion :", pseudo)

        if salle_actuelle and pseudo:
            with lock:
                if salle_actuelle in salles:

                    salles[salle_actuelle]["joueurs"].pop(pseudo, None)

                    if len(salles[salle_actuelle]["joueurs"]) == 0:
                        del salles[salle_actuelle]

                    else:
                        diffuser(salle_actuelle, {
                            "action": "info",
                            "message": pseudo + " a quitté la partie."
                        })

        client.close()


# Start the server
serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
serveur.bind((HOST, PORT))
serveur.listen()

print("Serveur en écoute sur le port", PORT)

while True:
    client, adresse = serveur.accept()

    thread = threading.Thread(
        target=gerer_client,
        args=(client, adresse),
        daemon=True
    )

    thread.start()