
import asyncio
import ssl
import hashlib

from aioquic.asyncio import serve
from aioquic.quic.configuration import QuicConfiguration
from aioquic.h3.connection import H3Connection
from aioquic.h3.events import HeadersReceived, DataReceived
from aioquic.asyncio.protocol import QuicConnectionProtocol

#indirizzo e porta del server HTTP/3
HOST = "0.0.0.0"
PORT = 4433

#certificato e chiave privata già creati nella Challenge 3
SERVER_CERT = "server.crt"
SERVER_KEY = "server.key"

#configurazione QUIC per il server
configuration = QuicConfiguration(
    is_client=False,
    alpn_protocols=["h3"]
)

#carico il certificato e la chiave privata
configuration.load_cert_chain(
    certfile=SERVER_CERT,
    keyfile=SERVER_KEY
)


#classe che gestisce una connessione QUIC
class Http3Protocol(QuicConnectionProtocol):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        #Oggetto che interpreta i messaggi HTTP/3
        self.http = H3Connection(self._quic)

        #Memorizza i dati delle richieste per stream
        self.requests = {}

    def quic_event_received(self, event):

        #Converte gli eventi QUIC in eventi HTTP/3
        for http_event in self.http.handle_event(event):

            #Ricezione delle intestazioni HTTP/3
            if isinstance(http_event, HeadersReceived):

                #Recupera l'identificatore dello stream
                stream_id = http_event.stream_id

                #converte gli header in un dizionario
                headers = dict(http_event.headers)

                method = headers.get(b":method", b"").decode()
                path = headers.get(b":path", b"").decode()

                #Creia lo spazio per questa richiesta
                self.requests[stream_id] = {
                    "method": method,
                    "path": path,
                    "body": bytearray()
                }

                #la richiesta potrebbe terminare con gli header
                if http_event.stream_ended:
                    self.respond(stream_id)

            #Ricezione dei dati del corpo
            elif isinstance(http_event, DataReceived):

                stream_id = http_event.stream_id

                if stream_id in self.requests:
                    self.requests[stream_id]["body"].extend(
                        http_event.data
                    )

                    #Risponde quando il corpo è completo
                    if http_event.stream_ended:
                        self.respond(stream_id)

    #metodo che prepara e invia la risposta HTTP/3
    def respond(self, stream_id):

        #Recupero i dati della richiesta
        request = self.requests.pop(stream_id)

        method = request["method"]
        path = request["path"]
        body = bytes(request["body"])

        #Seleziona la risposta
        if method == "GET" and path == "/":
            status = 200
            response_body = b"HTTP/3 server is working"

        elif method == "GET" and path == "/proto":
            status = 200
            response_body = b"HTTP/3"

        elif method == "POST" and path == "/hash":
            status = 200
            response_body = hashlib.sha256(body).hexdigest().encode("ascii")

        else:
            status = 404
            response_body = b"Not Found"

        #Invia gli header HTTP/3
        self.http.send_headers(
            stream_id=stream_id,
            headers=[
                (b":status", str(status).encode("ascii")),
                (b"content-type", b"text/plain"),
                (b"content-length", str(len(response_body)).encode("ascii"))
            ]
        )

        #Invia il corpo della risposta e terminiamo lo stream
        self.http.send_data(
            stream_id=stream_id,
            data=response_body,
            end_stream=True
        )

        #Trasmette i dati QUIC al client
        self.transmit()

#Funzione asincrona che avvia il server HTTP/3
async def main():

    #Avvia il server QUIC sulla porta UDP 4433
    server = await serve(
        HOST,
        PORT,
        configuration=configuration,
        create_protocol=Http3Protocol
    )

    print("HTTP/3 server listening on UDP port 4433...")

    #Mantiene il server in esecuzione
    try:
        await asyncio.Future()
    finally:
        server.close()


#punto di ingresso del programma
if __name__ == "__main__":
    asyncio.run(main())
