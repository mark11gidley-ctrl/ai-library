# Chapter 2: Legal and Ethical Ground Rules


Modding is legal and welcome in most games, within rules set by copyright law, the game’s licence and the community’s norms. This chapter explains those rules in plain language so you can build and share mods with confidence. It is general information, not legal advice. When real money or a takedown notice is involved, read the actual terms and ask a lawyer.

## 2.1 Who owns what

The game’s code, art, music and story belong to its developer or publisher. Your mod’s original work (your textures, your scripts, your writing) belongs to you, but it only works inside their game, and in many legal systems it is a derivative work that depends on their permission. That permission comes from three places:

1. **The licence you agreed to** when you installed the game, often called the EULA (End User Licence Agreement) or terms of service.
2. **A modding policy or usage guidelines**, which many publishers publish separately to say what mods may and may not do. Mojang’s Minecraft Usage Guidelines and the terms that ship with official tools such as Bethesda’s Creation Kit are examples.
3. **The terms of the platform where you share**, such as Steam Workshop, Nexus Mods, CurseForge, Modrinth or an official portal.

Read all three for every game you mod seriously. They differ more than people expect.

## 2.2 What is generally fine, and what is not

| Usually fine | Usually not allowed | Never do |
| --- | --- | --- |
| Changing your own copy for single-player play | Redistributing the game’s own files, even edited ones | Distributing pirated games or cracks |
| Sharing mods that contain only your own work | Selling mods without the publisher’s permission | Bypassing DRM or anti-cheat |
| Using official tools and APIs as documented | Using assets ripped from other games or films | Cheating in online or competitive play |
| Asking for donations where the policy allows | Mods that break platform content rules | Shipping malware, miners or hidden data collection |
| Server-side mods on servers you run | Using the game’s trademarks to look official | Harassing or doxxing people |

The most common beginner mistake is in the middle column: shipping a modified copy of an original game file. Distribute only what you made. If your mod must change an original file, ship a patch (a description of the change) or a script that applies the change on the player’s machine, not the file itself.

## 2.3 Multiplayer, cheating and anti-cheat

Single-player mods affect only the person who installs them. Online games are different: other people’s time, rankings and purchases are at stake. Three rules hold everywhere:

1. **Cheating in multiplayer is not modding.** Aim assistance, wall hacks, speed hacks, item duplication and automated play in competitive games harm other players, break terms of service and get accounts banned. This book does not teach them.
2. **Never bypass or tamper with anti-cheat or DRM.** These systems exist to protect other players and the developer. Tampering breaks terms of service and, in many countries, laws against circumventing technical protection measures.
3. **Use the multiplayer channel the game provides.** Many games support mods online the right way: dedicated servers that load server-side mods, official mod sync that makes every player download the same mods (Factorio and Garry’s Mod do this), or private servers with the owner’s consent. Some games allow mods in single-player only and ban any modification online, even cosmetic ones. Respect that split.

If you are not sure whether a mod is allowed online, the answer is to keep it offline and ask the developer.

## 2.4 Reverse engineering

Some mods need you to understand code the developer did not document. Reading files to learn their format, or decompiling to see which method to hook, is common practice in modding communities, and many publishers tolerate it. The legal picture varies by country and by licence. Some legal systems allow limited reverse engineering for interoperability, while some EULAs forbid it outright. Practical guidance:

- Prefer documented APIs and community-maintained mappings and documentation over your own decompiling.
- Never publish the game’s decompiled code. Publish only your own mod code.
- Respect any rule in the game’s terms about reverse engineering. If the terms forbid it, use only the official tools.

## 2.5 Money

Many modders fund their work through donations or memberships, and many policies allow that as long as the mod itself stays free. Selling a mod outright, or locking features behind payment, usually needs the publisher’s explicit permission. Some publishers offer official paid programmes. Bethesda’s Creations system, introduced for Skyrim Special Edition in December 2023, pays Verified Creators. Minecraft Bedrock Edition has the Minecraft Marketplace for approved partners. Facepunch’s s&box pays creators whose games people play. An earlier paid-mod experiment for Skyrim on Steam in 2015 was withdrawn within days after a strong community backlash, which shows how sensitive this topic is.

Before you take money, check three things: the game’s policy on monetisation, the platform’s rules, and the licences of every asset and library in your mod.

## 2.6 Respecting other modders

The modding community runs on trust and credit.

- **Ask before you include someone else’s work**, even a small texture or script. Many authors state permissions on their mod page (Nexus Mods has a permissions section on every file page).
- **Credit people** in your mod’s description and in a credits file inside the mod.
- **Never re-upload another person’s mod** to a different site without permission. It is one of the fastest ways to be banned from a community.
- **License your own work clearly.** Code is commonly released under open source licences such as MIT (permissive) or GPL (copyleft, requires derivative code to stay open). Art is often released under a Creative Commons licence. A clear licence tells others what they may build on.
- **Make compatibility, not war.** If your mod conflicts with a popular one, contact its author and look for a compatibility patch rather than telling users to choose.

## 2.7 Keeping players safe

Players install your files on their computers and trust you.

- Ship as few executable files as possible. A texture pack never needs an .exe or .dll.
- Build releases from clean source on your own machine, and publish checksums (Chapter 12 shows how).
- Never collect data about players without telling them and asking for consent.
- Keep your accounts secure with strong unique passwords and two-factor sign-in. A stolen modder account is a common way malware reaches players.
- Warn clearly when a mod changes saves permanently, and say how to back them up.

## 2.8 A pre-release checklist

Run through these questions before you publish anything:

1. Does the game’s licence or modding policy allow this kind of mod?
2. Does my mod contain only files I made, or files I have permission to use, with credit?
3. Does it work only in single-player, or through the game’s supported multiplayer channel?
4. Does it avoid touching anti-cheat, DRM and other players’ experience?
5. Does it follow the platform’s content rules and age ratings?
6. If money is involved, is it allowed by the publisher, the platform and every licence in the mod?
7. Does the description say honestly what the mod does, what it changes, and how to remove it?

If any answer is no or unsure, fix it before you ship.

## Exercises

1. Find the modding policy or usage guidelines for one game you play. Summarise in three bullet points what it allows and forbids.
2. Your friend wants to upload a mod that includes the game’s own edited weapon models file. Explain what is wrong and suggest two better ways to ship the change.
3. Decide whether each is acceptable and why: (a) a server-side mod for a private Minecraft server you run; (b) a cosmetic skin changer for a competitive online shooter; (c) a donation link on a free Stardew Valley mod; (d) bundling another author’s library inside your mod without asking.
