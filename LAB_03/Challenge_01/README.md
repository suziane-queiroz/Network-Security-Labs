# LAB 03 — Challenge 1: Crack the Office Wi-Fi

**Input:** `capture-5.pcap` · **Tools:** Wireshark, hcxpcapngtool, Hashcat.

### Analysis Logic (Pseudocode)
```text
INPUT: Wi-Fi PCAP file

target_network = FIND SSID "Acme-WiFi"
handshakes = EXTRACT EAPOL frames

FOR each captured handshake:
    IF handshake belongs to target_network:
        SAVE WPA2 handshake

FOR each candidate matching "Acme" + 6 digits:
    DERIVE WPA2 keys
    IF calculated MIC matches captured MIC:
        SAVE passphrase

CONFIGURE Wireshark with recovered passphrase
DECRYPT CCMP traffic

FOR each HTTP request:
    IF request contains "netsec{":
        EXTRACT flag

OUTPUT: flag
```

### 1. Identify the network and handshake (Wireshark)
Open the supplied PCAP and apply these display filters:

```text
wlan.ssid == "Acme-WiFi"
eapol && wlan.bssid == 00:1a:1e:06:6a:7c
```

The target BSSID was `00:1a:1e:06:6a:7c`. The capture included complete EAPOL 4-way handshakes (for example, frames 514–517). Other handshakes were present, so the target network had to be checked.

### 2. Extract and filter WPA2 hashes (Mac Terminal)

```bash
cd ~/Downloads/LABs/LAB_03/Challenge_01
hcxpcapngtool -o hash.22000 capture-5.pcap
awk -F'*' '$6=="41636d652d57694669"' hash.22000 > acme.22000
wc -l acme.22000
```

The extractor reported **4 best EAPOL pairs**; the SSID-filtered file contained **3 entries**. The hexadecimal string represents `Acme-WiFi`. Check the AP MAC as well when interpreting hashes.

### 3. Recover candidate passphrases
The challenge specified the pattern `Acme` followed by six digits. Run a Hashcat mask attack:

```bash
hashcat -m 22000 -a 3 acme.22000 'Acme?d?d?d?d?d?d'
hashcat -m 22000 acme.22000 --show
```

Hashcat reported **Cracked (3/3)**. Relevant recovered passphrases:

```text
Acme457020
Acme170277
```

### 4. Decrypt and inspect HTTP (Wireshark)
Go to **Preferences → Protocols → IEEE 802.11**, enable decryption and add these `wpa-pwd` entries:

```text
Acme457020:Acme-WiFi
Acme170277:Acme-WiFi
```

Apply `http.request`. The capture then displayed decrypted HTTP traffic. Select **frame 1477**, `POST /api/notes`, and use **Follow → TCP Stream**. The request to `intranet.acme.test` contained:

```text
Wi-Fi audit, remember: netsec{07b881c90055562ab574a0441c36922a}
```

## Result
**Flag:** `netsec{07b881c90055562ab574a0441c36922a}` — submitted successfully

