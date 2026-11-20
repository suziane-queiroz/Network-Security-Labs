from pathlib import Path

path = Path("encrypted_packets.txt")

lines = path.read_text().splitlines()

for line in lines:

    fields = line.split()

    if len(fields) != 3:
        print("Riga non valida")
        continue

    packet_number = fields[0]
    pn = fields[1]
    hex_data = fields[2]

    encrypted_data = bytes.fromhex(hex_data)

    print("Packet:", packet_number)
    print("PN:", pn)
    ccmp_header = encrypted_data[:8]
    ciphertext = encrypted_data[8:-8]
    mic = encrypted_data[-8:]

    print("CCMP header:", ccmp_header.hex())
    print("Ciphertext length:", len(ciphertext))
    print("First 16 encrypted bytes:", ciphertext[:16].hex())
    print("MIC:", mic.hex())		
    print("------------------------------")

