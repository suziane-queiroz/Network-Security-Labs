import zlib

data = b"123456789"

crc = zlib.crc32(data)

print("Data:", data)
print("CRC-32:", hex(crc))
print("CRC length:", 4, "bytes")
print("Little-endian:", crc.to_bytes(4, "little").hex())
