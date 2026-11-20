# Network-Security-Labs

Laboratory exercises and practical activities completed during the Network Security course.

## Lab 01 – Network Programming

Python implementations developed for five challenges involving **TCP servers, HTTP APIs, HTTPS/TLS, HTTP/3 (QUIC), and Tor Onion services**.

## Lab 02 – Network Fingerprinting

Network traffic analysis using **Wireshark** and **TShark**.

- **Challenge 1 – Who is behind the NAT?** TCP SYN Signature (p0f-style) fingerprinting.
- **Challenge 2 – Which app is calling home?** TLS Fingerprinting (JA4).

The `LAB_02` folder contains two challenges, each organized in a separate directory:

- `Challenge_01` – Includes the PCAP capture and a `README.md` documenting the Wireshark display filters, TShark commands, analysis steps, and results.
- `Challenge_02` – Includes the PCAP capture and a `README.md` documenting the TLS ClientHello analysis, JA4 fingerprint extraction, Wireshark filters, and results.

Both challenges include the commands and procedures used to analyze the network traffic and obtain the final flags.

## Lab 03 – Wireless Network Security

Wireless network security analysis using **Wireshark** and **Python**.

- **Challenge 1 – Crack the office Wi-Fi:** WPA2 password recovery, CCMP traffic decryption, and HTTP traffic analysis to retrieve the intranet flag.
- **Challenge 2 – Key reinstallation:** Analysis of WPA2 handshake retransmissions and packet number (PN) reuse, using known-plaintext analysis and XOR operations to recover credentials.

The `LAB_03` folder contains two challenges, each organized in a separate directory, with the relevant capture files, Python scripts, and Markdown documentation (`README.md`).
