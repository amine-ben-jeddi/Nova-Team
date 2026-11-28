# network.py
import json


def envoyer_message(sock, data):
    """Send a Python dictionary over a network socket as JSON."""
    try:
        # 1. Convert the Python dictionary into a JSON text string
        texte_json = json.dumps(data)

        # 2. Add a newline ('\n') to mark the end of this message
        message_complet = texte_json + "\n"

        # 3. Convert text into bytes (UTF-8) and send all of it over the socket
        octets = message_complet.encode("utf-8")
        sock.sendall(octets)
    except Exception as erreur:
        print(f"[Erreur Envoi] Impossible d'envoyer le message : {erreur}")


def recevoir_message(sock):
    """Receive JSON data from a socket and convert it back into a dictionary."""
    try:
        # 1. Wait for up to 4096 bytes from the connection
        octets_recus = sock.recv(4096)

        # If nothing is returned, the other side closed the connection
        if not octets_recus:
            return None

        # 2. Convert bytes back into a string and remove extra spaces/newlines
        texte_recu = octets_recus.decode("utf-8").strip()

        # 3. Grab the first line (one complete JSON message)
        lignes = texte_recu.split("\n")
        premiere_ligne = lignes[0]

        # 4. Turn the JSON text back into a Python dictionary
        return json.loads(premiere_ligne)
    except Exception:
        # If data is incomplete, invalid JSON, or the socket closed unexpectedly
        return None
