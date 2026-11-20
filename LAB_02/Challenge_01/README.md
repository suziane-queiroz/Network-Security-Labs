# Network Security - LAB 02

## Challenge 1 - Who is behind the NAT?

Challenge 1 file: capture-5.pcap - Who is behind the NAT?

Technique: TCP SYN Signature (p0f-style)

### Analysis Logic (Pseudocode)
```text
INPUT: PCAP file

admin = FIND HTTP POST to "/admin/login"
reference_SYN = FIND initial SYN of admin TCP stream

fingerprint = EXTRACT TCP SYN characteristics

FOR each TCP SYN packet:
    IF packet matches fingerprint:
        SAVE TCP stream ID

FOR each selected HTTP request:
    EXTRACT X-Trace fragment

SORT fragments by fragment index
flag = CONCATENATE fragments

OUTPUT: flag
```
  
## Wireshark Display Filters

### 1. Identify the Administrator's Login

Filter HTTP POST requests to locate the administrator's login.

```text
http.request.method == "POST" &&
http.request.uri == "/admin/login"
```

Result: Packet 2616, TCP stream 260.

### 2. Find the Reference SYN Packet

Find the initial SYN packet of the administrator's TCP stream.

````text
tcp.stream == 260 &&
tcp.flags.syn == 1 &&
tcp.flags.ack == 0
```

Result: Packet 2613.

### 3. Filter Matching SYN Packets

Compare the TCP SYN characteristics to identify candidate connections from the same PC.

````text
tcp.flags.syn == 1 &&
tcp.flags.ack == 0 &&
ip.src == 198.51.100.7 &&
ip.ttl == 63 &&
tcp.window_size_value == 64240 &&
tcp.options.mss_val == 1420 &&
tcp.options.wscale.shift == 2
```

Result: 28 candidate connections.

## Terminal Commands

### 1. Define the TShark Executable

Set the path to TShark on macOS.

````bash
TSHARK=/Applications/Wireshark.app/Contents/MacOS/tshark
```
### 2. Identify Matching TCP Streams

Extract the TCP stream IDs of connections matching the administrator's SYN fingerprint.

```bash
STREAMS=$("$TSHARK" -r capture-5.pcap \
-Y 'tcp.flags.syn == 1 && tcp.flags.ack == 0 && ip.src == 198.51.100.7 && ip.ttl == 63 && tcp.window_size_value == 64240 && tcp.options.mss_val == 1420 && tcp.options.wscale.shift == 2' \
-T fields -e tcp.stream | paste -sd ' ' -)
```
### 3. Format the Stream IDs

Replace spaces with commas to use the stream IDs in a TShark filter.

````bash
STREAMS_CSV=$(echo "$STREAMS" | tr ' ' ',')
```
### 4. Extract X-Trace Headers

Extract and sort the unique X-Trace fragments from the selected HTTP requests.

````bash
"$TSHARK" -r capture-5.pcap \
-Y "http.request && tcp.stream in {$STREAMS_CSV}" \
-T fields -e http.request.line |
grep -oE 'X-Trace: [1-8]-[0-9a-fA-F]{6}' |
sort -u
```

### Results – X-Trace Fragments
````text
X-Trace: 1-f27fda
X-Trace: 2-897207
X-Trace: 3-4c99a5
X-Trace: 4-0e0a12
X-Trace: 5-fbe9c8
X-Trace: 6-6c7ec2
X-Trace: 7-11ef18
X-Trace: 8-c3daf2
```

Concatenate the eight X-Trace fragments to obtain a 48-character hexadecimal token.

### Final Flag
netsec{f27fda8972074c99a50e0a12fbe9c86c7ec211ef18c3daf2}

