
# Lab 01 – Network Programming

## Overview

Five network programming challenges were completed using
Python and the temporary VPN provided for the university
laboratory, with a two-hour validity period.

## Challenge 1 – TCP: Line-based Server

### Pseudocode – TCP Server

```text
BEGIN

    Create a shared dictionary
    Create a lock to protect the dictionary

    Create a TCP socket
    Bind the socket to port 9001
    Start listening for connections

    WHILE the server is running DO
        Accept a client connection
        Start a new thread to handle the client
    END WHILE

END

PROCEDURE Handle Client

    Create an empty buffer

    WHILE the client is connected DO

        Receive data
        Add the received data to the buffer

        WHILE the buffer contains a complete line DO

            Extract and decode the message

            IF command is PING THEN
                Return PONG
            ELSE IF command is ECHO THEN
                Return the received text
            ELSE IF command is SET THEN
                Validate the key-value pair
                Store the key-value pair using the lock
                Return OK if valid, otherwise ERR
            ELSE IF command is GET THEN
                Validate the key
                Read the value using the lock
            ELSE
                Return ERR
            END IF

            Send the response with a newline

        END WHILE

    END WHILE

    Close the client connection

END PROCEDURE
```

### Pseudocode – TCP Client

```text
BEGIN

    Create a TCP socket
    Connect to the local server on port 9001

    Prepare an ECHO message
    Encode and send the message

    Receive the server response
    Decode and display the response

    Close the connection

END
```

### Python Implementation

- [server.py](./server.py): Multi-client TCP server.
- [client.py](./client.py): Local TCP client for testing.


## Challenge 2 – HTTP: Mini API

### Pseudocode – HTTP Server

```text
BEGIN

    Create an empty dictionary for notes
    Initialise the next note ID to 1

    Create an HTTP server on port 8080
    Start listening for HTTP requests

    WHILE the server is running DO

        Receive an HTTP request
        Identify the method and URL path

        IF method is GET THEN

            IF path is "/" THEN
                Return server confirmation (200)
            ELSE IF path is "/echo" THEN
                Extract the message
                Return the message in JSON format (200)
            ELSE IF path refers to an existing note THEN
                Return the note in JSON format (200)
            ELSE
                Return Not Found (404)
            END IF

        ELSE IF method is POST THEN

            IF path is not "/notes" THEN
                Return Not Found (404)
            ELSE IF content type is not JSON THEN
                Return Unsupported Media Type (415)
            ELSE IF JSON data is invalid THEN
                Return Bad Request (400)
            ELSE
                Assign an ID to the new note
                Store the note in the dictionary
                Increment the next ID
                Return the note ID (201)
            END IF

        ELSE IF method is DELETE THEN

            IF the requested note exists THEN
                Delete the note
                Return No Content (204)
            ELSE
                Return Not Found (404)
            END IF

        ELSE IF method is PUT THEN

            IF path refers to the notes endpoint THEN
                Return Method Not Allowed (405)
            ELSE
                Return Not Found (404)
            END IF

        END IF

    END WHILE

END
```

### Python Implementation

- [http_server.py](./http_server.py): HTTP server
  implementing a mini API for creating, retrieving,
  and deleting notes.

## Challenge 3 – HTTPS: TLS, Session and mTLS

### Pseudocode – HTTPS Server

```text
BEGIN

    Create an empty dictionary for sessions

    Create an HTTP server on port 8443
    Create a TLS context
    Load the server certificate and private key
    Protect the server socket using TLS

    WHILE the server is running DO

        Receive an HTTPS request

        IF method is POST AND path is "/login" THEN

            Read and validate the JSON data

            IF JSON data is invalid THEN
                Return Bad Request (400)
            ELSE IF login credentials are invalid THEN
                Return Unauthorized (401)
            ELSE
                Generate a random session token
                Store the token and username
                Create a Secure and HttpOnly cookie
                Return Login Successful (200)
            END IF

        ELSE IF method is GET AND path is "/" THEN

            Return server confirmation (200)

        ELSE IF method is GET AND path is "/me" THEN

            Read the session cookie

            IF the session token is valid THEN
                Return the username in JSON format (200)
            ELSE
                Return Unauthorized (401)
            END IF

        ELSE
            Return Not Found (404)
        END IF

    END WHILE

END
```

### Pseudocode – mTLS Server

```text
BEGIN

    Create an HTTP server on port 8444

    Create a TLS context
    Load the server certificate and private key
    Load the trusted CA certificate
    Require a valid client certificate

    Protect the server socket using TLS

    WHILE the server is running DO

        Accept authenticated TLS connections
        Receive an HTTP request

        IF method is GET THEN

            IF path is "/whoami" THEN
                Read the client certificate
                Extract the Common Name
                Return the Common Name (200)
            ELSE
                Return Not Found (404)
            END IF

        END IF

    END WHILE

END
```

### Python Implementation

- [https_server.py](./https_server.py): HTTPS server
  with TLS, login and session cookie management.
- [mtls_server.py](./mtls_server.py): Mutual TLS server
  with client certificate authentication.

## Challenge 4 – HTTP/3: QUIC

### Pseudocode – HTTPS Server

```text
BEGIN

    Create an HTTP server on TCP port 4433
    Create a TLS context
    Load the server certificate and private key
    Protect the server socket using TLS

    WHILE the server is running DO

        Receive a GET request

        IF path is "/" THEN
            Return server confirmation (200)
        ELSE IF path is "/proto" THEN
            Return the HTTP protocol version (200)
        ELSE
            Return Not Found (404)
        END IF

        Add the Alt-Svc header to announce HTTP/3
        Send the HTTP response

    END WHILE

END
```

### Pseudocode – HTTP/3 Server

```text
BEGIN

    Configure the QUIC protocol
    Load the server certificate and private key
    Enable HTTP/3

    Start the asynchronous server on UDP port 4433

    WHILE the server is running DO

        Receive QUIC events
        Convert QUIC events into HTTP/3 events

        IF request headers are received THEN
            Extract the method and path
            Store the request using its stream ID
        ELSE IF request data is received THEN
            Add the data to the request body
        END IF

        IF the request is complete THEN

            IF method is GET AND path is "/" THEN
                Return server confirmation (200)
            ELSE IF method is GET AND path is "/proto" THEN
                Return HTTP/3 (200)
            ELSE IF method is POST AND path is "/hash" THEN
                Calculate the SHA-256 hash of the body
                Return the hash (200)
            ELSE
                Return Not Found (404)
            END IF

            Send the HTTP/3 response
            End the stream

        END IF

    END WHILE

END
```

### Python Implementation

- [http3_https_server.py](./http3_https_server.py):
  HTTPS server announcing HTTP/3 availability through Alt-Svc.
- [http3_server.py](./http3_server.py):
  Asynchronous HTTP/3 server using QUIC and SHA-256.

## Challenge 5 – Onion: Hidden Service


### Pseudocode – Onion Server

```text
BEGIN

    Initialise an empty token

    Create a multi-threaded HTTP server on port 8090
    Start listening for HTTP requests

    WHILE the server is running DO

        Receive an HTTP request
        Identify the method and path

        IF method is GET THEN

            IF path is "/" THEN
                Return service confirmation (200)
            ELSE IF path is "/claim" THEN
                Return the last stored token (200)
            ELSE
                Return Not Found (404)
            END IF

        ELSE IF method is POST THEN

            IF path is "/claim" THEN
                Read the request body
                Store the received token
                Return OK (200)
            ELSE
                Return Not Found (404)
            END IF

        END IF

    END WHILE

END
```

### Python Implementation

- [onion_server.py](./onion_server.py):
  Multi-threaded HTTP server for receiving,
  storing and returning a token through a Tor Onion service.