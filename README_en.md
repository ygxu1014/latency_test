## Introduction
This is a small tool for testing network communication latency.

**Enter your local IP address and port in the “Server” field, and the target IP address and port in the “Client” field**.

### 1. Server Mode
In Server Mode
* **IP Address**: Refers to the network interface address of **your local machine (your computer)**.
  * Typically, enter **`0.0.0.0`**, which means “listen for requests on all network interfaces of this machine” (you will receive requests regardless of whether others are connecting via a LAN IP or a Wi-Fi IP).
  * You can also enter `127.0.0.1`, which means “only allow programs on this machine to communicate with each other”; external computers cannot connect.
* **Port**: Refers to which port on **this computer** you want to open to receive data (e.g., `9999`).

### 2. Client Mode
In Client Mode
* **IP Address**: Refers to the IP address of the **target computer (the one running the Server)**. Enter the IP address of the computer you want to send data to.
  * If the Server and Client are being tested on the **same computer**, enter `127.0.0.1`.
  * If the Server is on **another computer**, you need to look up that computer’s local network IP (e.g., `192.168.1.100`) and enter it here.
* **Port**: This refers to the port opened on the **target machine (Server)** (it must match the port entered on the server side, such as `9999`).

---

### 💡 Example (Testing between two computers):

Suppose there are two computers on the same local area network under the same router:
* **Computer A** (IP is `192.168.1.10`)
* **Computer B** (IP is `192.168.1.20`)

To test the latency from Computer B to Computer A:

**Step 1: Start the Server on 【Computer A】**
1. Select Operation Mode: `Server`
2. Select Protocol: `TCP`
3. Enter IP Address: **`0.0.0.0`** (indicates listening on all network interfaces of the local machine)
4. Enter Port: `9999`
5. Click “Start Speed Test”.

**Step 2: Launch the Client on [Computer B]**
1. Select `Client` as the operating mode
2. Select `TCP` as the protocol
3. Enter the IP address: **`192.168.1.10`** (the IP address of the target computer, Computer A)
4. Enter the port: `9999` (matching the Server)
5. Click “Start Speed Test”.

This will cause Computer B to continuously send data packets to Computer A, and the interface will display the network latency in real time.

*(Note: When selecting “Server”, the IP field automatically changes to `0.0.0.0`; when selecting “Client”, the IP automatically changes to `127.0.0.1`, which are the default values for convenient local testing.)*

Translated with DeepL.com (free version)