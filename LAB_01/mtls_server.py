from http.server import BaseHTTPRequestHandler, HTTPServer
import ssl


HOST = "0.0.0.0"
PORT = 8444

#file necessari per TLS e mTLS
SERVER_CERT = "server.crt"
SERVER_KEY = "server.key"
CA_CERT = "ca.crt"

#classe che gestisce le richieste HTTP
class MyHandler(BaseHTTPRequestHandler):

    #gestisce le richieste GET
    def do_GET(self):

        #Controlla il percorso richiesto
        if self.path == "/whoami":

            #Recupera il certificato del client
            certificate = self.connection.getpeercert()

            #Cerca il Common Name nel Subject
            common_name = ""

            for field in certificate.get("subject", ()):
                for name, value in field:
                    if name == "commonName":
                        common_name = value

            #Prepara la risposta come testo
            response = common_name.encode("utf-8")

            # Inviamo la risposta HTTP
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()

            self.wfile.write(response)

        #altri percorsi restituiscono 404
        else:
            self.send_response(404)
            self.end_headers()


#creia il server HTTP sulla porta 8444
server = HTTPServer((HOST, PORT), MyHandler)

#crea il contesto TLS del server
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

#carica il certificato e la chiave privata del server
context.load_cert_chain(
    certfile=SERVER_CERT,
    keyfile=SERVER_KEY
)

#carica il certificato della CA del corso
context.load_verify_locations(cafile=CA_CERT)

#richiede obbligatoriamente un certificato al client
context.verify_mode = ssl.CERT_REQUIRED

#Protegge la connessione con TLS
server.socket = context.wrap_socket(
    server.socket,
    server_side=True
)

#Informa che il server è pronto
print("mTLS server listening on port 8444...")

#Mantiene il server in esecuzione
server.serve_forever()            