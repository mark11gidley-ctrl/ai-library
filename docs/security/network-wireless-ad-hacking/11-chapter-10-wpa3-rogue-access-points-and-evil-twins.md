# Chapter 10: WPA3, rogue access points and evil twins


WPA2's weakness was offline passphrase guessing. WPA3 was designed to close it, and mostly does. But removing one weakness pushes attackers toward others — chiefly tricking a user or device into connecting to an access point the attacker controls. This chapter explains WPA3's SAE handshake and why it resists cracking, then covers rogue APs and evil twins as concepts and, above all, how to detect and defend against them. As with all of Part III, any hands-on work is against your own AP and your own devices.

## 10.1 WPA3-Personal and SAE

WPA3-Personal replaces the 4-way handshake's key setup with **SAE** (Simultaneous Authentication of Equals), based on the Dragonfly key exchange. The crucial change: SAE is a **password-authenticated key exchange**. Instead of letting an eavesdropper capture material they can grind offline, SAE makes each guess require an *interaction* with the AP or client. There is no captured value from which an attacker can test billions of passphrases alone. To test even one guess, the attacker must engage the live network, which is slow, rate-limited and detectable.

Concretely, SAE has each side commit to a value derived from the password using elliptic-curve maths, then exchange and confirm, so both derive the same key only if both know the password — and a passive listener learns nothing usable, while an active guesser gets one online try at a time. This gives WPA3-Personal **forward secrecy** too: capturing today's traffic and learning the password later still does not decrypt it. WPA3 also makes **802.11w** (protected management frames) mandatory, killing the deauth tricks of Chapter 9 on a pure-WPA3 network.

The practical upshot: against WPA3-Personal, the Chapter 9 capture-and-crack workflow simply does not apply. That is a real improvement, and the headline reason to deploy WPA3.

## 10.2 The caveats: Dragonblood and transition mode

WPA3 is not magic, and two honest caveats matter.

First, the **Dragonblood** research (2019) found implementation and side-channel flaws in early SAE deployments — timing and cache leaks that could, with effort, leak information about the password. These were implementation bugs, largely patched by vendors, not a break of SAE's design. The lesson is the usual one: keep firmware updated.

Second, and more important in practice, **WPA3 transition mode**. To support old devices, many networks run WPA3 and WPA2 on the same SSID simultaneously. An attacker can then stand up a rogue AP offering only WPA2 for that SSID and coax clients down to the WPA2 handshake, which *is* crackable (Chapter 9). So a network in transition mode inherits WPA2's crackability for any client that will accept it. A pure WPA3-only SSID does not have this problem. When you can retire the old devices, a WPA3-only network is meaningfully stronger than one in transition mode.

## 10.3 Rogue APs and evil twins

The attacks WPA3 pushes people toward do not break crypto at all — they impersonate a network so a victim connects to the attacker.

- A **rogue AP** is any unauthorised access point on (or near) a network. The classic insider version is an employee plugging a cheap AP into the office wire for convenience, creating an unmanaged door into the internal network.
- An **evil twin** is a rogue AP that *impersonates a legitimate one* — same SSID, often a stronger signal — so devices and people connect to it believing it is the real network. Once connected, the attacker is the client's gateway: a MITM position (Chapter 6) by construction, able to serve fake captive portals, strip or tamper with unprotected traffic, and harvest anything the victim types into a spoofed login page.

Evil twins are effective because devices and people identify networks by name, and a name is trivial to copy. The attack is mostly about the *connection decision*, not the cipher. This is why it survives even as encryption improves — and why the defences are about verifying identity and watching the air, not about stronger passwords.

This book does not walk through building a captive-portal credential harvester. That is a weaponised deception aimed at fooling real people, and it belongs to the social-engineering tradecraft the book deliberately leaves out (Section 1.6). What matters for a defender is understanding the shape of the attack well enough to detect and defeat it, which is the rest of the chapter.

## 10.4 Enterprise Wi-Fi and the evil twin

On WPA2/WPA3-Enterprise (802.1X), the evil-twin problem has a specific, important form. A client authenticates to a RADIUS server through an EAP method, and if the client is misconfigured to *not validate the server's certificate*, an attacker's rogue RADIUS can capture the client's credentials (for example the MSCHAPv2 challenge-response, which is then crackable offline). The defence is entirely on the client: configure devices to validate the RADIUS server certificate and to trust only the specific CA and server name. A correctly configured 802.1X client will refuse the evil twin because its certificate is wrong. Managed device configuration (via MDM/GPO) is what makes this reliable across a fleet.

## Detect and defend

**Detect.** Rogue and evil-twin APs are found by watching the air and the wire:

- A **WIDS** (wireless controller, or Kismet) alerts when a new BSSID advertises a known SSID, when two APs claim the same SSID with different BSSIDs, or when signal characteristics change suddenly — the signatures of an evil twin.
- **Wired-side rogue detection**: scanning switch ports and MAC tables for unexpected APs catches the employee-plugged-in-a-router case. Network access control (802.1X on the wire, Chapter 16) stops an unknown device getting a port at all.
- **Client-side**: unexpected certificate prompts on Enterprise Wi-Fi, or a captive portal where there should not be one, are user-visible tells worth training staff to report.

**Defend.**

- **Deploy WPA3-only** where device support allows, so offline cracking is off the table; where you must run **transition mode**, understand you keep WPA2's crackability and compensate with a strong passphrase.
- **Keep AP and client firmware updated** (the Dragonblood lesson).
- **On Enterprise Wi-Fi, enforce server-certificate validation on every client** via managed configuration — this is the single control that defeats the credential-stealing evil twin.
- **Enable 802.11w** everywhere (mandatory in WPA3) to stop the deauths that drive clients toward rogue APs.
- **Run a WIDS** and do periodic rogue-AP sweeps; **lock down wired ports** with 802.1X/NAC so a rogue AP cannot simply be plugged in.
- **Segregate wireless** from the core network so that even a successful evil twin or cracked PSK lands the attacker somewhere contained.

## Exercises

1. In your own words, explain why capturing a WPA3-Personal SAE exchange does not let an attacker crack the password offline, whereas capturing a WPA2 handshake does.
2. Your network runs WPA3 in transition mode for a few old printers. Describe the attack this enables and two ways to reduce the risk short of removing the printers.
3. Describe how you would detect an evil twin impersonating your office SSID, from both the wireless side and the wired side.
4. On Enterprise Wi-Fi, what single client-side misconfiguration makes credential theft by a rogue RADIUS possible, and what is the fix?

## Solutions

1. WPA2's captured handshake contains everything needed to test passphrase guesses offline (Chapter 9), so an attacker grinds guesses alone at GPU speed. SAE is a password-authenticated key exchange: a passive capture contains no value that lets an attacker test guesses by themselves, so each guess requires a fresh, slow, detectable interaction with the live network — which makes offline cracking infeasible.
2. Transition mode lets an attacker offer a WPA2-only rogue AP for the same SSID and crack any client that accepts the downgrade. Risk reductions short of removing the printers: use a long random passphrase so even a captured WPA2 handshake resists cracking, and put the legacy devices on a separate SSID/VLAN (ideally the old SSID WPA2-only and your real devices on a WPA3-only SSID) so the crackable network reaches nothing important.
3. Wireless side: a WIDS (or Kismet) flags a second BSSID advertising your SSID, duplicate-SSID/different-BSSID, or anomalous signal strength. Wired side: scan switch MAC tables and ports for unauthorised APs and use 802.1X/NAC so an unknown AP cannot get a working port. Staff reports of unexpected captive portals or certificate prompts are a useful third signal.
4. The misconfiguration is a client that does not validate the RADIUS server's certificate, so it will authenticate to any server presenting itself as the network — including the attacker's. The fix is to configure every client (via MDM/GPO) to validate the server certificate and trust only the specific CA and server name.

---

# Part IV — The directory

> The attacks in Part IV run against the `lab.local` domain you built in Chapter 2. They are the techniques behind a large share of real ransomware intrusions, which is exactly why you must only ever run them in your own lab. Snapshot your VMs first; several of these change the domain.
