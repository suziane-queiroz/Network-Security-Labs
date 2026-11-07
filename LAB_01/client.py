
#Importo la libreria socket
import socket

#Creo una connessione TCP al server locale
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

#Ci collego alla porta 9001
client.connect(("127.0.0.1", 9001))

#Preparo il comando ECHO
message = "ECHO I'm Suziane\n"

#Converto il testo in byte e lo inviamo
client.sendall(message.encode("ascii"))

#Ricevo la risposta dal server
response = client.recv(1024)

#Converto i byte ricevuti in testo
print("Server response:", response.decode("ascii"))

#Chiudo la connessione
client.close()

