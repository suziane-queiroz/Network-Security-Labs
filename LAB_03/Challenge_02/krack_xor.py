
from pathlib import Path

lines = Path("encrypted_packets.txt").read_text().splitlines()

packets = {}

for line in lines:
    fields = line.split()

    number = fields[0]
    data = bytes.fromhex(fields[2])

    ciphertext = data[8:-8]

    packets[number] = ciphertext

c1 = packets["206"]
c2 = packets["455"]

length = min(len(c1), len(c2))

result = bytes(a ^ b for a, b in zip(c1[:length], c2[:length]))

print("Packet 206:", len(c1), "bytes")
print("Packet 455:", len(c2), "bytes")
print("XOR length:", len(result))
print("First 64 XOR bytes:")
print(result[:64].hex())
print("XOR as text:")

for byte in result:
    if 32 <= byte <= 126:
        print(chr(byte), end="")
    else:
        print(".", end="")

print()
