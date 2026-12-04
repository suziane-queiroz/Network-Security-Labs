from scapy.all import rdpcap
from scapy.layers.bluetooth4LE import BTLE
from scapy.layers.bluetooth import ATT_Hdr, ATT_Handle_Value_Notification

# Load the packet capture
packets = rdpcap("capture-5.pcap")

# Target parameters
ACCESS_ADDRESS = 0x94c92229
OPCODE = 0x1b
HANDLE = 0x003b

# Store relevant notifications
notifications = []

# Filter packets
for packet in packets:
    if packet.haslayer(BTLE) and packet.haslayer(ATT_Handle_Value_Notification):
        if (
            packet[BTLE].access_addr == ACCESS_ADDRESS
            and packet[ATT_Hdr].opcode == OPCODE
            and packet[ATT_Handle_Value_Notification].gatt_handle == HANDLE
        ):
            notifications.append(packet)

print("Total packets:", len(packets))
print("Matching notifications:", len(notifications))

# Dictionary for unique fragments
fragments = {}

# Extract sequence number and text
for packet in notifications:
    value = bytes(packet[ATT_Handle_Value_Notification].value)

    seq = int.from_bytes(value[:2], "little")
    text = value[2:]

    # Remove duplicates
    if seq not in fragments:
        fragments[seq] = text
    elif fragments[seq] != text:
        print("Warning: conflicting fragment", seq)

print("Unique fragments:", len(fragments))
print("Duplicates removed:", len(notifications) - len(fragments))

# Sort fragments
ordered_seq = sorted(fragments)

# Check sequence completeness
missing = sorted(set(range(72)) - set(fragments))
print("Missing sequences:", missing)

# Reconstruct the original log
log_bytes = b"".join(fragments[seq] for seq in ordered_seq)

# Decode the reconstructed log
log_text = log_bytes.decode("utf-8")

# Print the reconstructed log
print("\n--- RECONSTRUCTED LOG ---\n")
print(log_text)
