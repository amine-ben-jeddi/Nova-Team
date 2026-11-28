# client.py
import socket
import threading
from network import envoyer_message, recevoir_message

# Use "127.0.0.1" (localhost) when testing server and client on the same PC.
# On a local Wi-Fi network, change this to the server PC's IPv4 address (for example, "192.168.1.15").
HOST = "127.0.0.1"
PORT = 5000


def ecouter_serveur(sock):
    """Run in a background thread and print messages sent by the server."""
    while True:
        reponse = recevoir_message(sock)

        # If recevoir_message returns None, the connection ended or failed
        if not reponse:
            print("\n[DÉCONNECTÉ] Connexion au serveur perdue.")
            break

        type_action = reponse.get("action")
        message_serveur = reponse.get("message", "")

        if type_action == "depart":
            print(f"\n>>> {message_serveur} <<<")

        elif type_action == "classement":
            print(f"\n[CLASSEMENT] {message_serveur}")
            liste_joueurs = reponse.get("classement", [])
            # enumerate(..., start=1) numbers players starting at 1 instead of 0
            for position, joueur in enumerate(liste_joueurs, start=1):
                pseudo_joueur = joueur["pseudo"]
                temps = joueur["temps"]
                coups = joueur["coups"]
                score = joueur["score"]
                print(f"  {position}. {pseudo_joueur} - {temps}s | {coups} coups | Score: {score}")

        else:
            print(f"\n[SERVEUR] {message_serveur}")


def connecter_au_serveur(host, port):
    """Create a TCP socket and connect it to the server."""
    # AF_INET = IPv4 address, SOCK_STREAM = reliable TCP connection
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((host, port))
        print("Connecté au serveur avec succès !")
        return sock
    except Exception as erreur:
        print(f"Impossible de se connecter au serveur : {erreur}")
        return None


def configurer_salle(sock):
    """Ask the player for a nickname and whether to create or join a room."""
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
        print("Choix non reconnu. Vous pouvez quand même envoyer des commandes.")


def boucle_commandes(sock):
    """Read test commands from the terminal and send them to the server."""
    while True:
        commande = input("\nCommandes: 'start' (lancer), 'win' (simuler victoire), 'quit' (quitter) : ").strip().lower()

        if commande == "start":
            envoyer_message(sock, {"action": "lancer_partie"})

        elif commande == "win":
            # Simulates finishing the puzzle in 15 moves
            envoyer_message(sock, {"action": "valider_puzzle", "coups": 15})

        elif commande == "quit":
            sock.close()
            print("Fermeture du client.")
            break

        else:
            print("Commande inconnue. Utilisez 'start', 'win' ou 'quit'.")


# --- Program start ---
client_sock = connecter_au_serveur(HOST, PORT)
if client_sock is None:
    exit()

# daemon=True lets Python exit cleanly when the main loop ends, even if this thread is waiting on recv()
thread_ecoute = threading.Thread(target=ecouter_serveur, args=(client_sock,), daemon=True)
thread_ecoute.start()

configurer_salle(client_sock)
boucle_commandes(client_sock)
