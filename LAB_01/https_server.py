
from http.server import BaseHTTPRequestHandler, HTTPServer
import ssl
import json
import secrets
from http.cookies import SimpleCookie


HOST = "0.0.0.0"
PORT = 8443


sessions = {}


#classe che gestisce le richieste HTTP
class MyHandler(BaseHTTPRequestHandler):

    #Funzione di supporto per inviare risposte JSON
    def send_json(self, status, data, cookie=None):

        #converto il dizionario Python in JSON
        response = json.dumps(data).encode("utf-8")

        #preparo la risposta HTTP
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))

        #Se necessario, aggiunge il cookie
        if cookie is not None:
            self.send_header("Set-Cookie", cookie)

        self.end_headers()

        #invia il corpo della risposta
        self.wfile.write(response)

    #gestisce le richieste GET
    def do_GET(self):

        #Risponde alla richiesta GET /
        if self.path == "/":
            response = b"HTTPS server is working"

            self.send_response(200)
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()

            self.wfile.write(response)

        #Gestisce GET /me
        elif self.path == "/me":

            #legge il cookie ricevuto dal client
            cookies = SimpleCookie()

            try:
                cookies.load(self.headers.get("Cookie", ""))
            except Exception:
                self.send_json(401, {"error": "Unauthorized"})
                return

            #Controlla se esiste il cookie session
            if "session" not in cookies:
                self.send_json(401, {"error": "Unauthorized"})
                return

            #Recupera il token della sessione
            token = cookies["session"].value

            #Verifica che il token sia valido
            if token not in sessions:
                self.send_json(401, {"error": "Unauthorized"})
                return

            #Recupera il nome utente
            username = sessions[token]

            #Restituisce i dati dell'utente
            self.send_json(200, {"user": username})

        #Altri percorsi restituiscono 404
        else:
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()

    #Gestisce le richieste POST
    def do_POST(self):

        #Accetta il login sul percorso /login
        if self.path != "/login":
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        #Legge la lunghezza del corpo della richiesta
        content_length = int(
            self.headers.get("Content-Length", "0")
        )

        #Legge JSON inviato dal client
        body = self.rfile.read(content_length)

        #Converte il JSON in un oggetto Python
        try:
            data = json.loads(body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json(400, {"error": "Invalid JSON"})
            return

        #Controlla che il JSON sia un dizionario
        if not isinstance(data, dict):
            self.send_json(400, {"error": "Invalid JSON"})
            return

        #Recupera username e password
        username = data.get("user")
        password = data.get("password")

        #Controlla la password
        if password != "netsec" or not isinstance(username, str):
            self.send_json(401, {"error": "Unauthorized"})
            return

        #Genero un token casuale per la sessione
        token = secrets.token_urlsafe(32)

        #Associa il token al nome utente
        sessions[token] = username

        #Creia un cookie con gli attributi richiesti
        cookie = SimpleCookie()
        cookie["session"] = token
        cookie["session"]["secure"] = True
        cookie["session"]["httponly"] = True
        cookie["session"]["path"] = "/"

        #risponde con 200 e inviamo il cookie
        self.send_json(
            200,
            {"message": "Login successful"},
            cookie["session"].OutputString()
        )


#Creia il server HTTP sulla porta 8443
server = HTTPServer((HOST, PORT), MyHandler)

#Creia un contesto TLS
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

#Carica il certificato e la chiave privata
context.load_cert_chain(
    certfile="server.crt",
    keyfile="server.key"
)

#Protegge il socket del server con TLS
server.socket = context.wrap_socket(
    server.socket,
    server_side=True
)

print("HTTPS server listening on port 8443...")

#Mantiene il server in esecuzione
server.serve_forever()

