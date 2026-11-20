
from http.server import BaseHTTPRequestHandler, HTTPServer
import ssl

#indirizzo e porta del server HTTPS classico
HOST = "0.0.0.0"
PORT = 4433

#classe che gestisce le richieste HTTP
class MyHandler(BaseHTTPRequestHandler):
    # Utilizziamo HTTP/1.1 per le risposte
    protocol_version = "HTTP/1.1"

    #Gestisco le richieste GET
    def do_GET(self):

        #Risposta per GET /
        if self.path == "/":
            response = b"HTTPS server is working"
            status = 200

        #Risposta per GET /proto
        elif self.path == "/proto":
            response = self.request_version.encode("ascii")
            status = 200

        #Percorsi sconosciuti
        else:
            response = b"Not Found"
            status = 404

        #Invio lo stato HTTP
        self.send_response(status)

        #Comunica che HTTP/3 è disponibile sulla porta 4433
        self.send_header("Alt-Svc", 'h3=":4433"')

        #Invia gli altri header
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()

        #Invia il contenuto della risposta
        self.wfile.write(response)


#Crea il server HTTPS sulla porta TCP 4433
server = HTTPServer((HOST, PORT), MyHandler)

#Creia il contesto TLS
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

#Carica il certificato e la chiave privata
context.load_cert_chain(
    certfile="server.crt",
    keyfile="server.key"
)

#Protegge il socket TCP con TLS
server.socket = context.wrap_socket(
    server.socket,
    server_side=True
)

print("HTTPS server listening on TCP port 4433...")

#manteniene il server in esecuzione
server.serve_forever()
