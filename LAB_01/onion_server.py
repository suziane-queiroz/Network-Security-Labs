from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "0.0.0.0"
PORT = 8090

#Memorizza l'ultimo token ricevuto
last_token = b""


#classe che gestisce le richieste HTTP
class OnionHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        global last_token

        #richiesta alla pagina principale
        if self.path == "/":
            response = b"Onion service is working"

        #Richiesta dell'ultimo token ricevuto
        elif self.path == "/claim":
            response = last_token

        #Percorso non riconosciuto
        else:
            self.send_error(404)
            return

        #Invia la risposta HTTP
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


    #Gestisce le richieste POST
    def do_POST(self):
        global last_token

        #Accetta POST soltanto su /claim
        if self.path != "/claim":
            self.send_error(404)
            return

        #Legge la lunghezza del corpo della richiesta
        content_length = int(self.headers.get("Content-Length", 0))

        #Legge il token ricevuto
        last_token = self.rfile.read(content_length)

        #Conferma che il token è stato ricevuto
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"OK")


#Crea il server HTTP
server = ThreadingHTTPServer((HOST, PORT), OnionHandler)

print("Onion HTTP server listening on port 8090...")

#Mantiene il server in esecuzione
server.serve_forever()                