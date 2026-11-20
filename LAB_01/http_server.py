
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json

#indirizzo e porta del server HTTP
HOST = "0.0.0.0"
PORT = 8080

#Dizionario per memorizzare le note
notes = {}

#Identificativo della prossima nota
next_id = 1


#Classe per gestire le richieste HTTP
class MyHandler(BaseHTTPRequestHandler):

    #Funzione di supporto per inviare risposte JSON
    def send_json(self, status, data):

        #Converto i dati Python in JSON e poi in byte
        response_bytes = json.dumps(data).encode("utf-8")

        #invia lo stato HTTP e gli header
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response_bytes)))
        self.end_headers()

        #Invio il contenuto JSON
        self.wfile.write(response_bytes)

    #Metodo per chiamare quando arriva una richiesta GET
    def do_GET(self):

        #Separazione del percorso dai parametri dell'URL
        parsed_url = urlparse(self.path)
        path = parsed_url.path

        #Controllo se il percorso richiesto è "/"
        if path == "/":

            response_bytes = b"HTTP server is working"

            self.send_response(200)
            self.send_header("Content-Length", str(len(response_bytes)))
            self.end_headers()

            self.wfile.write(response_bytes)

        #controllo il percorso /echo
        elif path == "/echo":

            #Legge i parametri dell'URL
            parameters = parse_qs(parsed_url.query)

            #Recupera il parametro msg
            message = parameters.get("msg", [""])[0]

            #Invia la risposta JSON
            self.send_json(200, {"msg": message})

        #controlla la richiesta di una nota
        elif path.startswith("/notes/"):

            #recupera la parte dell'URL che contiene l'ID
            note_id_text = path[len("/notes/"):]

            #verifica che l'ID sia numerico
            if not note_id_text.isdigit():
                self.send_response(404)
                self.send_header("Content-Length", "0")
                self.end_headers()

            else:
                note_id = int(note_id_text)

                #controlla se la nota esiste
                if note_id in notes:
                    self.send_json(
                        200,
                        {"id": note_id, "text": notes[note_id]}
                    )

                else:
                    self.send_response(404)
                    self.send_header("Content-Length", "0")
                    self.end_headers()

        #qualsiasi altro percorso restituisce 404
        else:
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()

    #mnetodo per chiamare quando arriva una richiesta POST
    def do_POST(self):

        #indica che modificheremo la variabile globale
        global next_id

        #recuperi il percorso richiesto
        path = urlparse(self.path).path

        #accetta POST soltanto sul percorso /notes
        if path != "/notes":
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        #controllo il formato del contenuto - Content-Type indica quale formato viene dichiarato
        content_type = self.headers.get("Content-Type", "")

        if content_type.split(";")[0].strip().lower() != "application/json":
            self.send_response(415)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        #legge la lunghezza del contenuto ricevuto
        content_length = int(self.headers.get("Content-Length", "0"))

        #Legge il corpo della richiesta
        body = self.rfile.read(content_length)

        #prova a interpretare il contenuto come JSON
        try:
            data = json.loads(body)

        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_response(400)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        #controlla che sia presente un campo text di tipo stringa
        if not isinstance(data, dict) or not isinstance(data.get("text"), str):
            self.send_response(400)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        #Assegna un identificativo alla nuova nota
        note_id = next_id
        next_id += 1

        #Memorizza il testo della nota
        notes[note_id] = data["text"]

        #Risponde con 201 Created e l'ID
        self.send_json(201, {"id": note_id})

    #metodo per chiamare quando arriva una richiesta DELETE
    def do_DELETE(self):

        #recupera il percorso richiesto
        path = urlparse(self.path).path

        #controlla che il percorso inizi con /notes/
        if not path.startswith("/notes/"):
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        #Recupera l'ID dalla URL
        note_id_text = path[len("/notes/"):]

        #Controlla che l'ID sia numerico
        if not note_id_text.isdigit():
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        note_id = int(note_id_text)

        #verifica che la nota esista
        if note_id not in notes:
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        #elimina la nota dal dizionario
        del notes[note_id]

        #Restituisce 204 senza corpo della risposta
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()

    #gestisce il metodo PUT non supportato su /notes
    def do_PUT(self):

        path = urlparse(self.path).path

        if path == "/notes" or path.startswith("/notes/"):
            self.send_response(405)
        else:
            self.send_response(404)

        self.send_header("Content-Length", "0")
        self.end_headers()


#creo il server HTTP
server = HTTPServer((HOST, PORT), MyHandler)

#informo che il server è pronto
print("HTTP server listening on port 8080...")

# Mantengo il server in esecuzione
server.serve_forever()



