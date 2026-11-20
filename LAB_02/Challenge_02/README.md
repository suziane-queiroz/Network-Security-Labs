# Network Security - LAB 02

## Challenge 2 - Which App Is Calling Home?

Challenge 2 file: capture-5.pcap - Which app is calling home?

Technique: TLS Fingerprinting (JA4)

### Analysis Logic (Pseudocode)
```text
INPUT: PCAP file

FOR each TLS ClientHello packet:
    IF SNI contains "syncbridge.example":
        reference_JA4 = packet.JA4

FOR each TLS ClientHello packet:
    IF packet.JA4 == reference_JA4:
        EXTRACT SNI prefix
        SAVE prefix and packet number

SORT prefixes by packet number
flag = CONCATENATE prefixes

OUTPUT: flag
```

### 1. Identify TLS ClientHello Packets - Wireshark

Display all TLS ClientHello messages in the capture.

````text
tls.handshake.type == 1
```

Result: 286 ClientHello packets.

### 2. Locate the Known C2 Domain - Wireshark

Find the TLS ClientHello containing the known C2 domain in the SNI.

````text
tls.handshake.extensions_server_name contains "syncbridge.example"
```

Result:
Packet: 1464
TCP stream: 105
SNI: ba5d1c.syncbridge.example

### 3. Extract the JA4 Fingerprint - Mac Terminal (TShark)

Extract the JA4 fingerprint from the known C2 ClientHello.

```bash
/Applications/Wireshark.app/Contents/MacOS/tshark \ 
-r capture-5.pcap \ 
-Y 'frame.number == 1464' \ 
-T fields \ 
-e frame.number \ 
-e tcp.stream \ 
-e tls.handshake.extensions_server_name \ 
-e tls.handshake.ja4
```

Result:
Packet: 1464
TCP stream: 105
SNI: ba5d1c.syncbridge.example
JA4: t13d1516h2_8daaf6152771_9829734ff3cf

### 4. Identify Matching JA4 Fingerprints - Wireshark

Filter ClientHello packets with the same JA4 fingerprint as the C2 connection.

````text
tls.handshake.ja4 == "t13d1516h2_8daaf6152771_9829734ff3cf"
```

Result: 8 matching TLS ClientHello packets.

### 5. Extract the SNI Prefixes - Wireshark

Read the first six hexadecimal characters of each SNI from the Info column.
Keep the packets in capture order.

### Results - SNI Prefixes
````text
Packet 17:   ecb491
Packet 334:  695c97
Packet 990:  148205
Packet 1464: ba5d1c
Packet 2090: ae38f6
Packet 2374: 4e3bdf
Packet 3039: 9d39c8
Packet 3704: 3b65a7
```

Concatenate the eight SNI prefixes in capture order to obtain a 48-character hexadecimal token.

### Final Flag
````text
netsec{ecb491695c97148205ba5d1cae38f64e3bdf9d39c83b65a7}
```

