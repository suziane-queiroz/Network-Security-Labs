
from pathlib import Path

lines = Path("encrypted_packets.txt").read_text().splitlines()

packets = {}

for line in lines:
    fields = line.split()
    number = fields[0]
    data = bytes.fromhex(fields[2])
    packets[number] = data[8:-8]

c1 = packets["206"]
c2 = packets["455"]

length = min(len(c1), len(c2))

xor_data = bytes(a ^ b for a, b in zip(c1[:length], c2[:length]))

document = Path("expense-form.txt").read_bytes()

for offset in [40, 48]:

    known = document[:length - offset]
    recovered = bytes(a ^ b for a, b in zip(xor_data[offset:], known))

    print("Offset:", offset)
    print("Recovered text:")
    print(recovered.decode("ascii", errors="replace"))
    print("------------------------------")

