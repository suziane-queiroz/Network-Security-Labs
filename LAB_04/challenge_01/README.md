
# Lab 4 – Challenge 1: GATT Log Reconstruction

## 1. Objective

Reconstruct the original sensor log of ENV-MeetingRoom
from unencrypted BLE notifications and recover the flag.

## 2. Tools

- Wireshark
- Python 3
- Scapy

## 3. Methodology

- Identify the target BLE device and connection.
- Filter the relevant ATT notifications.
- Extract the sequence numbers and fragment data.
- Remove duplicate fragments.
- Sort the fragments and check for missing sequences.
- Reconstruct the original log.

## 4. Pseudocode

```text

BEGIN

    Load the PCAP file
    Define the target connection, opcode and handle

    Create an empty list of notifications
    Create an empty dictionary of fragments

    FOR each packet DO
        IF the packet matches the target parameters THEN
            Add the packet to the notification list
        END IF
    END FOR

    FOR each notification DO
        Extract the sequence number
        Extract the fragment data

        IF the sequence number is new THEN
            Store the fragment
        ELSE IF the fragment data is different THEN
            Display a warning
        END IF
    END FOR

    Sort the fragments by sequence number
    Check for missing sequence numbers

    Concatenate the ordered fragments
    Decode the reconstructed log using UTF-8

    Display the reconstructed log

END
```

## 5. Python Implementation

I developed a Python script using Scapy to automatically
analyse the BLE traffic and reconstruct the original log.

Source code: [gatt_log.py](./gatt_log.py)

## 6. Results

| Parameter | Value |
|---|---:|
| Total packets | 329 |
| Matching notifications | 78 |
| Unique fragments | 72 |
| Duplicates removed | 6 |
| Missing sequences | 0 |
| Challenge status | Solved |

## 7. Security Observations

This challenge demonstrated that data fragmentation
does not provide confidentiality.

Without encryption, a passive observer can capture
and reconstruct the original information.