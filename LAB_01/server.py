
import socket  # Importiamo la libreria per le comunicazioni di rete
import threading  # Importiamo la libreria per gestire più client contemporaneamente

#Indirizzo IPv4 su cui il server ascolta
HOST = "0.0.0.0"

#Porta richiesta dal lab
PORT = 9001

#dizionario condiviso per memorizzare le coppie chiave-valore
store = {}

#Lock per proteggere gli accessi al dizionario condiviso
store_lock = threading.Lock()


#funzione che gestisce la comunicazione con un singolo client
def handle_client(client_socket, client_address):

    #Mostra l'indirizzo del client collegato
    print("Client connected:", client_address)

    #Gestisce e chiudiamo il socket in sicurezza
    with client_socket:

        #buffer per conservare i byte ricevuti
        buffer = b""

        #Continua a leggere dalla connessione
        while True:

            #Riceve fino a 1024 byte
            data = client_socket.recv(1024)

            #se non arrivano più dati, il client ha chiuso
            if not data:
                break

            #aggiunge i byte ricevuti al buffer
            buffer += data

            #Elabora tutte le righe complete
            while b"\n" in buffer:

                #Separa la prima riga dal resto
                line, buffer = buffer.split(b"\n", 1)

                #Converte i byte ASCII in testo
                message = line.decode("ascii")

                #Controlla il comando PING
                if message == "PING":
                    response = "PONG"

                #Controlla il comando ECHO
                elif message.startswith("ECHO "):
                    response = message[5:]

                #Controlla il comando SET
                elif message.startswith("SET "):
                    parts = message.split(" ", 2)

                    if len(parts) == 3 and parts[1] and parts[2]:
                        key = parts[1]
                        value = parts[2]

                        #protegge la scrittura nel dizionario
                        with store_lock:
                            store[key] = value

                        response = "OK"
                    else:
                        response = "ERR"

                #Controlla il comando GET
                elif message.startswith("GET "):
                    parts = message.split(" ")

                    if len(parts) == 2 and parts[1]:
                        key = parts[1]

                        #protegge la lettura del dizionario
                        with store_lock:
                            response = store.get(key, "NOT_FOUND")
                    else:
                        response = "ERR"

                #Risponde agli altri comandi con ERR
                else:
                    response = "ERR"

                #Aggiunge il terminatore di riga
                response = response + "\n"

                #Converte la risposta in byte e la inviamo
                client_socket.sendall(response.encode("ascii"))

    #informa che la connessione è terminata
    print("Client disconnected:", client_address)


#Creia un socket IPv4 di tipo TCP
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

#permette di riutilizzare rapidamente la porta
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

#Associa il socket all'indirizzo e alla porta
server.bind((HOST, PORT))

#Mette il server in ascolto
server.listen(5)

#Informa che il server è pronto
print("Server listening on port 9001...")

#Continua ad accettare connessioni
while True:

    #Aspetta la connessione di un client
    client_socket, client_address = server.accept()

    #Creia un thread per gestire questo client
    thread = threading.Thread(
        target=handle_client,
        args=(client_socket, client_address),
        daemon=True
    )

    #Avvia il thread
    thread.start()




