frame = bytes.fromhex("01010011223344aabbccdd")

op = frame[0]
counter = int.from_bytes(frame[1:3], "little")
challenge = frame[3:7]
crc = frame[7:11]

print("Frame length:", len(frame))
print("Operation:", op)
print("Counter:", counter)
print("Challenge:", challenge.hex())
print("CRC field:", crc.hex())
