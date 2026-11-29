import json
import threading

_buffers = {}
_buffers_lock = threading.Lock()
_send_lock = threading.Lock()


def nettoyer_socket(sock):
    """Supprime le tampon associé à une socket fermée."""
    if sock is None:
        return
    with _buffers_lock:
        _buffers.pop(id(sock), None)


def envoyer_message(sock, data):
    """Envoie un dictionnaire Python sur une socket TCP au format JSON (une ligne)."""
    if sock is None:
        return False
    try:
        texte_json = json.dumps(data, ensure_ascii=False)
        octets = (texte_json + "\n").encode("utf-8")
        with _send_lock:
            sock.sendall(octets)
        return True
    except Exception as erreur:
        print(f"[Erreur Envoi] Impossible d'envoyer le message : {erreur}")
        return False


def recevoir_message(sock):
    """Lit exactement un message JSON complet (délimité par '\\n') depuis la socket."""
    if sock is None:
        return None

    cle = id(sock)
    try:
        while True:
            with _buffers_lock:
                tampon = _buffers.get(cle, "")
                if "\n" in tampon:
                    ligne, reste = tampon.split("\n", 1)
                    _buffers[cle] = reste
                    ligne = ligne.strip()
                    if ligne:
                        try:
                            return json.loads(ligne)
                        except json.JSONDecodeError:
                            continue
                    continue

            octets_recus = sock.recv(4096)
            if not octets_recus:
                nettoyer_socket(sock)
                return None

            morceau = octets_recus.decode("utf-8", errors="replace")
            with _buffers_lock:
                _buffers[cle] = _buffers.get(cle, "") + morceau
    except Exception:
        nettoyer_socket(sock)
        return None
