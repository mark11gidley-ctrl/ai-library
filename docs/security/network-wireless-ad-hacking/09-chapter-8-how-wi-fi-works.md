# Chapter 8: How Wi-Fi works


Wireless attacks make no sense until you can picture what is actually flying through the air. This chapter is the 802.11 primer: frames, channels, how a device joins a network, and how the security protocols evolved from the broken (WEP) to the current (WPA3). Chapter 9 then tests WPA2 on your own AP, and the maths there will be obvious because of what you learn here.

## 8.1 The hardware reality

Wi-Fi is radio. An access point (AP) and its clients share a channel — a slice of the 2.4 GHz, 5 GHz or 6 GHz band — and take turns transmitting. Two hardware facts shape everything an attacker can do:

- A normal wireless card only hands your operating system frames addressed to it, already decrypted if it has the key. To see *all* frames in the air, raw, you need the card in **monitor mode**, and not every chipset supports it. Testers buy adapters known to work (common choices use Atheros or Ralink/MediaTek chipsets and support monitor mode and packet injection).
- Radio is a shared broadcast medium. Unlike a switched wire (Chapter 3), there is no switch deciding who hears what — everyone in range hears every frame. Encryption, not the medium, is what keeps traffic private. That is why a weak wireless cipher is catastrophic: the ciphertext is already in everyone's hands.

## 8.2 The three kinds of 802.11 frame

802.11 frames come in three families, and attackers care about each differently:

- **Management frames** set up and tear down the relationship between client and AP: *beacons* (the AP advertising itself), *probe requests/responses* (clients and APs finding each other), *authentication* and *association*, and *deauthentication/disassociation*. Historically these were unprotected, which is the root of deauthentication attacks (Section 8.5).
- **Control frames** coordinate access to the channel (RTS/CTS, ACK). Rarely attacked directly.
- **Data frames** carry the actual payload — your encrypted traffic.

A monitor-mode capture shows all three. Beacons alone map every nearby network: SSID, channel, supported security, and the AP's MAC (its BSSID).

## 8.3 How a client joins

The join sequence is worth knowing because several attacks impersonate steps of it:

1. **Discovery.** The client either listens for beacons or sends probe requests; APs answer. (Probe requests leak the names of networks a device has previously joined — a privacy issue in its own right.)
2. **Authentication.** In modern WPA2/WPA3 this is a near-empty "open system" step; the real authentication comes later.
3. **Association.** The client asks to join; the AP assigns it an association ID.
4. **The key exchange.** For WPA2-Personal this is the **4-way handshake** (Chapter 9); for WPA3 it is the **SAE/Dragonfly** handshake (Chapter 10). This is where the client proves it knows the password and both sides derive session keys.
5. **Data.** Encrypted frames flow.

## 8.4 The security protocols, from broken to current

| Protocol | Year | Status | One-line verdict |
| --- | --- | --- | --- |
| WEP | 1999 | Broken | Trivially cracked in minutes; never acceptable |
| WPA (TKIP) | 2003 | Broken | A stopgap over WEP hardware; also deprecated |
| WPA2 (CCMP/AES) | 2004 | Legacy, mostly OK | Strong cipher, but personal mode is offline-crackable if the passphrase is weak |
| WPA3 (SAE) | 2018 | Current | Resists offline cracking; the target to deploy |

**WEP** used RC4 with a short, reused initialisation vector; its flaws let an attacker recover the key from enough captured traffic. It is dead, and you will only meet it on ancient gear. **WPA** patched WEP hardware with TKIP and is also deprecated. **WPA2** brought AES-CCMP, which is cryptographically sound; its weakness is not the cipher but that in *Personal* (pre-shared key) mode an attacker who captures the handshake can guess passphrases offline, forever, with no further contact (Chapter 9). **WPA3-Personal** replaces the handshake with SAE, which is resistant to that offline guessing — a genuinely important upgrade (Chapter 10).

A second axis is **Personal vs Enterprise**. Personal uses one shared passphrase for everyone. Enterprise (802.1X/EAP) authenticates each user individually against a RADIUS server, so there is no single passphrase to crack and each user can be revoked. Enterprise has its own attack surface (rogue RADIUS, EAP downgrade) that is beyond this book's lab scope, but knowing the distinction matters: the attacks in Chapter 9 are against *Personal* mode.

## 8.5 Deauthentication: the unprotected management frame

For most of Wi-Fi's history, management frames were not authenticated, so anyone could forge a **deauthentication** frame telling a client "the AP is disconnecting you". The client believes it and drops off — then usually reconnects, performing a fresh 4-way handshake. Attackers used this for two things: a nuisance denial of service, and, more importantly, to *force a handshake* they could capture (Chapter 9). The fix is **Management Frame Protection (802.11w)**, which authenticates these frames; it is mandatory in WPA3 and optional in WPA2. On an AP that enforces 802.11w, forged deauths are ignored.

## Detect and defend (wireless, in general)

**Detect.** A wireless intrusion-detection system (WIDS) watches the air for the signatures of these attacks: floods of deauthentication frames, multiple APs advertising the same SSID (a possible evil twin, Chapter 10), and unexpected BSSIDs. Enterprise wireless controllers include WIDS; open tools like Kismet do the same.

**Defend.** The wireless hygiene that defeats most of Part III: run **WPA3**, or WPA2 with a **long random passphrase** and **802.11w** enabled; use **Enterprise (802.1X)** where you can so there is no shared secret; hide nothing in "hidden SSIDs" (they are not a security control); and separate guest and IoT devices onto their own SSIDs/VLANs so a weak device cannot reach anything that matters.

## Exercises

1. In monitor mode on your test adapter, capture beacons near you (your own networks) and list the SSID, BSSID, channel and security of each. Which use WPA2 and which WPA3?
2. Explain why radio being a shared broadcast medium makes encryption the only thing protecting Wi-Fi traffic, and contrast this with a switched wire.
3. Describe the five steps a client takes to join a WPA2 network, and name which step the 4-way handshake is.
4. Why does enabling 802.11w (Management Frame Protection) stop both deauthentication denial-of-service and the handshake-capture trick that depends on it?

## Solutions

1. Your capture should show each nearby network's beacon with its parameters; WPA2 vs WPA3 appears in the robust-security-network information in the beacon (WPA3 advertises SAE). The exercise is about reading the air, not attacking it — list only your own networks.
2. On radio, every device in range physically receives every frame, so there is no equivalent of a switch withholding traffic; the only thing stopping a listener from reading it is that it is encrypted. On a switched wire, the switch itself limits who receives a frame, so even unencrypted traffic is not automatically visible to everyone.
3. Discovery (beacons/probes), authentication (open-system placeholder), association, the 4-way handshake (the key exchange — this is the one that proves knowledge of the passphrase and derives session keys), then encrypted data.
4. Both attacks rely on forging a management frame the client will believe. 802.11w authenticates management frames, so a forged deauth is rejected; the client is not kicked off, so the attacker cannot cause the disconnect-reconnect that yields a fresh handshake.
