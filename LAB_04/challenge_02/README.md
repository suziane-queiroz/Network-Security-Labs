
# Lab 4 – Challenge 2: Smart Lock

## 1. Objective

Analyse the security mechanism of a BLE smart lock
and interact with the simulated lock in the laboratory.

## 2. Tools

- Wireshark
- Python 3
- Scapy
- WireGuard (VPN connection)

## 3. Methodology

- Analyse the BLE traffic using Wireshark.
- Identify the relevant GATT attributes.
- Study the XOR operation and CRC-32.
- Analyse the 11-byte frame structure.
- Develop a Python program for TCP communication.
- Connect to the laboratory VPN using WireGuard.
- Run the checker and verify the results.

## 4. Pseudocode


## 4. Pseudocode

```text
BEGIN

    Load the PCAP file
    Analyse the BLE packets
    Identify the communication sessions

    Analyse the frame structure
    Study the security mechanism

    Initialise the TCP server

    WHILE the server is running DO

        Accept a connection
        Receive the message
        Process the protocol message
        Send the response
        Receive and check the status
        Close the connection

    END WHILE

END
```

## 5. Python Implementation

The following Python scripts were developed during
the challenge:

- [test_xor.py](./test_xor.py): XOR operation test.
- [test_crc.py](./test_crc.py): CRC-32 calculation test.
- [test_frame.py](./test_frame.py): Frame structure test.
- [task2.py](./task2.py): Main Python program.

## 6. Results

| Parameter | Result |
|---|---|
| First unlock | Passed |
| Second unlock | Passed |
| New challenge validation | Passed |
| Challenge status | Solved |

## 7. Security Observations

CRC-32 is used to detect errors, not to authenticate
messages. The combination of XOR and CRC-32 does
not provide secure message authentication.
