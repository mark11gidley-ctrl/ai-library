# Chapter 13: Security for individuals and small teams


Most people will never run a security operations centre, but everyone has accounts, devices and data worth protecting, and small organisations face the same attackers as large ones with a fraction of the resources. The good news is that a short list of habits stops the great majority of real attacks. This chapter turns the rest of the book into practical action for yourself, your family and a small team.

## 13.1 Start with a personal threat model

Apply the four questions from Chapter 2 to your own life. What are you protecting? For most people the answer is email (the key to every other account), money, photos and documents, phones, and identity. Who might attack? For most people, opportunistic criminals and scammers; for some, a former partner, a stalker, or people hostile to their work, which changes the priorities considerably. What could go wrong, and what will you do about it?

The answers shape the plan. A journalist protecting sources, a person leaving an abusive relationship and a retired teacher need different emphasis, though the foundations below serve everyone.

## 13.2 The essential habits

If you do only these eight things, you will be safer than most people and most small businesses.

| Habit | Why it matters | How |
| --- | --- | --- |
| Use a password manager | Unique, strong passwords everywhere end password reuse, the root of credential stuffing (Section 10.4) | Use a reputable manager; protect it with a long passphrase and MFA |
| Turn on MFA, preferably passkeys | Stolen passwords become useless; passkeys also defeat phishing (Section 5.5) | Start with email, then banking, cloud storage, social media and anything with payment details |
| Secure your email account above all | Email resets every other password | Strongest MFA available, current recovery options, review of connected apps and forwarding rules |
| Keep everything updated | Exploited vulnerabilities are the top way in (Section 1.5) | Automatic updates on phones, computers, browsers and apps; replace devices that no longer receive updates |
| Back up what matters | Ransomware, theft, failure and mistakes all destroy data | Automatic cloud backup with version history, plus an occasional offline copy of irreplaceable files |
| Lock and encrypt devices | A lost phone or laptop should expose nothing | Screen lock with a strong PIN or biometric; full-disk encryption (on by default on modern phones, FileVault on Mac, BitLocker or device encryption on Windows) |
| Pause before acting on urgent requests | Social engineering relies on hurry (Section 10.1) | Verify through a channel you already trust; never use contact details from the message itself |
| Be stingy with what you share | Public details fuel phishing, account recovery attacks and identity fraud | Review social media privacy settings; think before posting travel plans, children’s details or answers to security questions |

## 13.3 Recognising scams

Scams change their stories constantly, but their structure barely changes. Be suspicious of any unexpected contact, by email, text, phone, social media or even in person, that does any of the following:

- creates **urgency or fear**: an account about to close, a parcel held, a fine to pay, a relative in trouble;
- asks you to **pay in unusual ways**: gift cards, cryptocurrency, wire transfers, or moving money to a “safe account”;
- asks for **codes, passwords or remote access**: no legitimate bank, delivery company or technology firm will ask for a one-time code you have just been sent, or ask you to install remote-control software;
- asks you to **keep it secret** from family or colleagues;
- offers something **too good to be true**: investment returns, prizes, jobs that pay for little work, romance that quickly turns to money.

The universal defence is to stop, hang up or close the message, and contact the organisation or person through a channel you find yourself: the number on your bank card, the official app, a phone number you already have. With voice cloning, even a familiar voice is not proof (Section 10.11). Some families agree a code word for genuine emergencies.

If you have been scammed, act quickly: contact your bank immediately (fast reporting improves the chance of recovering money), change passwords and secure your email, report to the police or national fraud reporting service, and warn others. Scammers target people who have already been scammed with fake “recovery” services; be wary of anyone offering to get your money back for a fee.

## 13.4 Phones, home networks and smart devices

**Phones** hold most people’s digital lives. Install apps only from official stores, review app permissions, keep the operating system updated, use a strong screen lock, turn on the find-and-erase feature, and add a PIN to your mobile account with your carrier to resist SIM swapping (Section 5.4). Be cautious with text-message links, which are now clicked more often than email links (Section 1.5).

**Home routers** are small computers that are often forgotten. Change the default administrator password, keep the firmware updated (or replace a router the maker no longer supports), use WPA3 or WPA2 with a long passphrase, turn off remote administration and WPS, and use the guest network for visitors and for smart devices (Section 3.8).

**Smart devices**, such as cameras, doorbells, speakers, televisions and toys, are frequently insecure and rarely updated, as the Mirai botnet showed (Section 10.5). Buy from makers with a track record of security updates (labelling schemes such as the US Cyber Trust Mark and the UK’s product security law help), change default passwords, keep them on a separate network, and switch off features you do not use.

## 13.5 Privacy

Privacy is part of security, because the information you leak is the raw material for attacks. Practical steps: review the privacy settings of your main accounts; limit apps’ access to location, contacts and photos; use browsers with tracking protection; consider a privacy-respecting search engine; remove yourself from data-broker sites where the law allows; and use end-to-end encrypted messaging such as Signal or WhatsApp for sensitive conversations. A reputable consumer VPN can protect you on untrusted networks, but understand its limits (Section 3.7). Use separate email addresses, or the aliases many services offer, to limit what one breach reveals.

## 13.6 When an account is hacked

Signs include password reset emails you did not request, logins from unfamiliar places, messages you did not send, changed recovery details, or friends asking about strange posts. Work through these steps calmly:

1. **Secure your email first**, from a device you trust. Change its password and sign out all other sessions.
2. **Recover the hacked account** through the service’s official recovery process, found by typing its address yourself.
3. **Change the password** to a new unique one, and **turn on MFA** if it was off.
4. **Check recovery details, forwarding rules and connected apps**, which attackers change to keep access.
5. **Check other accounts** that used the same password, and change them.
6. **Scan the device** if malware might be involved, especially an infostealer (Section 10.2); if in doubt, reset the device.
7. **Warn contacts** if the account was used to message them, and tell your bank if financial details may be exposed.
8. **Check whether your details appear in breaches** using a service such as Have I Been Pwned (Section 5.3).

## 13.7 Helping family members

Older relatives and children face particular risks. For older people, scams are the dominant threat: set up automatic updates, a password manager or a simple written system kept somewhere safe, MFA on email and banking, and a standing agreement that they will call you before acting on any unexpected request for money or access. For children, age-appropriate parental controls, conversations about not sharing personal information and about what to do if something online upsets them, and modelling good habits matter more than any single technology. Avoid secretly monitoring adults; it damages trust and can be illegal.

## 13.8 A security baseline for a small team

A small business, charity or club with a handful of staff can reach a strong baseline in a few weeks with modest cost. This list draws on the CIS Controls IG1 (Section 11.5) and government guidance for small organisations, such as the UK’s Cyber Essentials scheme.

| Area | Baseline |
| --- | --- |
| Identity | One account per person in a business email and file-sharing platform; MFA (ideally passkeys) for everyone; separate admin accounts; prompt removal of leavers |
| Devices | Company-managed laptops and phones where possible, with automatic updates, disk encryption, screen locks and built-in or business antivirus/EDR; no shared logins |
| Software | An inventory of the applications in use; remove what is unused; keep everything updated |
| Data | Store business files in the managed cloud platform, not personal accounts or USB sticks; back up critical data with version history and a copy the main admin account cannot delete |
| Email | Platform security features on; SPF, DKIM and DMARC for your domain; a button for staff to report suspicious messages |
| Payments | Written rule that any new payee or changed bank details are confirmed by phone on a known number, and large payments need two people |
| Network | Business-grade router, updated, with separate staff and guest Wi-Fi; no exposed remote desktop |
| People | Short, friendly security training at onboarding and once a year; a culture of reporting, not blame |
| Plan | A one-page incident plan: who to call (IT support, bank, insurer, police, data protection regulator), how to reach each other if email is down, where backups are |
| Suppliers | Know which suppliers hold your data or have access to your systems; check that they use MFA |

Small organisations rarely need specialist tools or staff. They need someone to own the list, the discipline to keep it up, and a trusted IT provider for help. Many governments offer free resources: the UK National Cyber Security Centre’s Small Business Guide, CISA’s resources for small and medium businesses in the US, and equivalents elsewhere.

## 13.9 Worked example: one evening with a family

Sam helps their parents, who are in their seventies, after their father nearly paid a fake parcel fee. In one evening they:

1. install a password manager on both parents’ phones and laptops and move their most important accounts into it, with new unique passwords;
2. set up passkeys for both email accounts and the bank, with a printed recovery sheet kept in a drawer;
3. turn on automatic updates on every device and find that the old tablet no longer receives updates, so it is retired;
4. change the router’s default admin password, update its firmware and move the smart doorbell to the guest network;
5. turn on cloud photo backup with version history;
6. add a PIN to the mobile phone account;
7. agree a family rule: “Any message asking for money, codes or remote access gets a call to Sam first,” with a family code word for real emergencies.

None of it is technical beyond following on-screen instructions, and together these steps defeat almost every attack the parents are likely to face.

## Exercises

1. Write a personal threat model for yourself in five sentences: your most important assets, the most likely threats, and your top three defences.
2. Audit your own email account: what MFA does it use, what recovery options are set, what apps are connected, and are there any forwarding rules you did not create?
3. List four signs that a text message about a delivery is a scam, and what you would do instead of clicking.
4. You receive a call from someone claiming to be your bank’s fraud team, who asks you to read out a code just sent to your phone. Explain what is happening and what to do.
5. Write a one-page incident plan for a five-person charity.
6. Compare the baseline in Section 13.8 with an organisation you know. Which three gaps would you close first, and why?
7. Explain to a non-technical friend, in three sentences, why a password manager makes them safer even though it puts all their passwords in one place.

## Key takeaways

- Start with a personal threat model; priorities differ for different people.
- Password managers, MFA (especially passkeys), a well-secured email account, updates, backups and device encryption stop most attacks.
- Scams share a structure: urgency, unusual payments, requests for codes or access, secrecy. Verify through a channel you choose.
- Secure phones, routers and smart devices; protect privacy because leaked information fuels attacks.
- When hacked, secure email first, recover, enable MFA, and check for persistence such as forwarding rules.
- Small teams can reach a strong baseline with modest cost by following IG1-style essentials and a clear payment verification rule.
