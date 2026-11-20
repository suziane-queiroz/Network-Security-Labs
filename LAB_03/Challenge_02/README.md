# LAB 03 — Challenge 2: Key Reinstallation (KRACK)

**Inputs:** `capture-5.pcap`, `expense-form.txt` · **Tools:** Wireshark/TShark, Python 3.

### Analysis Logic (Pseudocode)
```text
INPUT: PCAP file, known plaintext file

handshake = FIND original 4-way handshake
retransmission = FIND additional EAPOL message 3

FOR each encrypted frame:
    EXTRACT transmitter address and packet number (PN)
    IF same transmitter, encryption key and PN are reused:
        SAVE candidate frame pair

SELECT frames 206 and 455
EXTRACT encrypted payloads
REMOVE CCMP headers and MICs

xor_data = XOR(ciphertext_206, ciphertext_455)

known_text = READ expense-form.txt

FOR each candidate offset:
    recovered = XOR(xor_data[offset:], known_text)
    IF recovered contains a valid HTTP login request:
        EXTRACT password as flag

OUTPUT: flag
```

### 1. Inspect the capture (Wireshark)
Open the Challenge 2 PCAP and filter `eapol`.

- Frames **32–35**: original 4-way handshake of `8c:85:90:6d:80:57`.
- Frames **364–365**: additional EAPOL messages 3 and 4 for that station.
- EAPOL replay counters: frame 34 = **2**, frame 364 = **3**. These are **not** CCMP packet numbers.

Filter the client's encrypted frames:

```text
wlan.ta == 8c:85:90:6d:80:57 && wlan.fc.protected == 1
```

Under **IEEE 802.11 Data → CCMP parameters**, the PN returned to **1** after the additional message 3. Frames **206** (before) and **455** (after) both have **PN = 16**, the same transmitter and Key Index 0.

### 2. Export the relevant frames (Mac Terminal)

```bash
cd ~/Downloads/LABs/LAB_03/Challenge_02
cat expense-form.txt
/Applications/Wireshark.app/Contents/MacOS/tshark -r capture-5.pcap -Y 'wlan.ta == 8c:85:90:6d:80:57 && wlan.fc.protected == 1' -T fields -e frame.number -e wlan.ccmp.extiv -e frame.len
/Applications/Wireshark.app/Contents/MacOS/tshark -r capture-5.pcap -Y 'frame.number == 206 || frame.number == 455' -T fields -e frame.number -e wlan.ccmp.extiv -e data.data > encrypted_packets.txt
wc -l -c encrypted_packets.txt
```

The export contained **2 lines / 3360 bytes**. The public expense form contained **1367 bytes** (`wc -c expense-form.txt`).

### 3. Inspect CCMP fields — `krack_analysis.py`

```python
from pathlib import Path

for line in Path("encrypted_packets.txt").read_text().splitlines():
    number, pn, hex_data = line.split()
    data = bytes.fromhex(hex_data)
    ciphertext = data[8:-8]
    print("Packet:", number, "PN:", pn)
    print("CCMP header:", data[:8].hex())
    print("Ciphertext length:", len(ciphertext))
    print("MIC:", data[-8:].hex())
```

Run `python3 krack_analysis.py`. Both frames had the same 8-byte CCMP header; ciphertext sizes were **1407 bytes (206)** and **221 bytes (455)**. The first 8 bytes and last 8 bytes of `data.data` are the CCMP header and MIC, respectively.

### 4. XOR the ciphertexts — `krack_xor.py`

```python
from pathlib import Path

packets = {}
for line in Path("encrypted_packets.txt").read_text().splitlines():
    number, pn, hex_data = line.split()
    packets[number] = bytes.fromhex(hex_data)[8:-8]

c1 = packets["206"]
c2 = packets["455"]
xor_data = bytes(a ^ b for a, b in zip(c1, c2))
print("XOR length:", len(xor_data))
print("First 64 XOR bytes:", xor_data[:64].hex())
```

Run `python3 krack_xor.py`. The result was **221 bytes**. When the same keystream is reused, `C1 XOR C2 = P1 XOR P2`; the XOR alone is not yet readable plaintext.

### 5. Recover the login with known plaintext — `krack_known.py`

```python
from pathlib import Path

packets = {}
for line in Path("encrypted_packets.txt").read_text().splitlines():
    number, pn, hex_data = line.split()
    packets[number] = bytes.fromhex(hex_data)[8:-8]

xor_data = bytes(a ^ b for a, b in zip(packets["206"], packets["455"]))
document = Path("expense-form.txt").read_bytes()

for offset in [40, 48]:
    known = document[:len(xor_data) - offset]
    recovered = bytes(a ^ b for a, b in zip(xor_data[offset:], known))
    print("Offset:", offset)
    print(recovered.decode("ascii", errors="replace"))
```

Run `python3 krack_known.py`. **Offset 40** produced readable HTTP text; offset 48 did not:

```http
POST /login HTTP/1.1
Host: intranet.acme.test
Content-Type: application/x-www-form-urlencoded
Content-Length: 62

user=m.rossi&password=netsec{07fe98579a43d845136a7995a309ce35}
```

## Result
**Flag:** `netsec{07fe98579a43d845136a7995a309ce35}` — submitted successfully

