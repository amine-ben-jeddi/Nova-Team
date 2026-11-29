import socket
import threading
from network import envoyer_message, nettoyer_socket, recevoir_message

HOST = "127.0.0.1"
PORT = 5000


def ecouter_serveur(sock):
    """Écoute en arrière-plan les messages envoyés par le serveur."""
    while True:
        reponse = recevoir_message(sock)
        if not reponse:
            print("\n[DÉCONNECTÉ] Connexion au serveur perdue.")
            break

        type_action = reponse.get("action")
        message_serveur = reponse.get("message", "")

        if type_action == "salle_creee":
            print(f"\n[SALLE CRÉÉE] Code : {reponse.get('code_salle')} | {message_serveur}")

        elif type_action == "rejoint_succes":
            print(f"\n[SALLE REJOINTE] Code : {reponse.get('code_salle')} | {message_serveur}")

        elif type_action == "joueurs_maj":
            noms = [j["pseudo"] for j in reponse.get("joueurs", [])]
            print(f"\n[JOUEURS] {message_serveur} -> {', '.join(noms)}")

        elif type_action == "depart":
            print(f"\n>>> {message_serveur} (Niveau {reponse.get('niveau', 1)}) <<<")

        elif type_action == "classement":
            if message_serveur:
                print(f"\n[CLASSEMENT] {message_serveur}")
            for position, joueur in enumerate(reponse.get("classement", []), start=1):
                print(
                    f"  {position}. {joueur['pseudo']} - {joueur['score']} pts | "
                    f"Niv. {joueur.get('niveau', 1)} | {joueur['temps']}s | {joueur['coups']} coups"
                )
        else:
            print(f"\n[SERVEUR] {message_serveur}")


def connecter_au_serveur(host, port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((host, port))
        print("Connecté au serveur avec succès !")
        return sock
    except Exception as erreur:
        print(f"Impossible de se connecter au serveur : {erreur}")
        return None


def configurer_salle(sock):
    pseudo = input("Entrez votre pseudo : ").strip()
    choix = input("Tapez '1' pour CRÉER une salle, ou '2' pour REJOINDRE : ").strip()

    if choix == "1":
        envoyer_message(sock, {"action": "creer_salle", "pseudo": pseudo})
    elif choix == "2":
        code_salle = input("Entrez le code de la salle : ").strip().upper()
        envoyer_message(
            sock,
            {"action": "rejoindre_salle", "pseudo": pseudo, "code_salle": code_salle},
        )
    else:
        print("Choix non reconnu.")


def boucle_commandes(sock):
    while True:
        commande = input("\nCommandes: 'start', 'score', 'win', 'quit' : ").strip().lower()

        if commande == "start":
            envoyer_message(sock, {"action": "lancer_partie"})
        elif commande == "score":
            envoyer_message(sock, {"action": "maj_score", "score": 250, "niveau": 1, "coups": 8})
        elif commande == "win":
            envoyer_message(sock, {"action": "valider_puzzle", "score": 500, "niveau": 1, "coups": 15})
        elif commande == "quit":
            nettoyer_socket(sock)
            sock.close()
            print("Fermeture du client.")
            break
        else:
            print("Commande inconnue.")


if __name__ == "__main__":
    client_sock = connecter_au_serveur(HOST, PORT)
    if client_sock is None:
        raise SystemExit(1)

    thread_ecoute = threading.Thread(target=ecouter_serveur, args=(client_sock,), daemon=True)
    thread_ecoute.start()

    configurer_salle(client_sock)
    boucle_commandes(client_sock)
