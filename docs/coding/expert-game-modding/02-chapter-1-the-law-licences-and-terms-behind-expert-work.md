# Chapter 1: The Law, Licences and Terms Behind Expert Work


Expert modding work touches more legal ground than writing a mod does. A mod uses a game. A platform analyses how the game works, is reused by hundreds of other people, accepts contributions from strangers, and may handle players’ data. This chapter maps that ground so you know which questions to ask and when to ask a lawyer. It is not legal advice, and laws differ between countries.

## 1.1 What changes at the expert level

Four things change when you move from a mod to a platform.

1. **You study the game more deeply.** A loader or framework needs to know how the game starts, loads files and calls code. That is closer to reverse engineering than editing a data file is.
2. **Other people build on your work.** Your licence decides what they may do with your code, and theirs decides what you may do with theirs.
3. **Strangers contribute.** Every pull request raises the question of whether the contributor had the right to give you that code.
4. **You hold data.** Crash reports, accounts and download logs belong to real people.

None of these is a reason to stop. Each is a reason to decide deliberately rather than by accident.

## 1.2 Reverse engineering for interoperability

Many jurisdictions allow some reverse engineering when the purpose is to make an independently created program work with another one. Two examples show the shape of these rules.

In the European Union, Article 6 of Directive 2009/24/EC on the legal protection of computer programs allows reproduction and translation of a program’s code without the rightholder’s permission when this is indispensable to obtain the information needed for interoperability of an independently created program. The person must be a licensee or otherwise entitled to use a copy, the information must not have been readily available already, and the acts must be confined to the parts of the program needed for interoperability. Article 6(2) then limits what you do with the result: the information may not be used for other purposes, may not be given to others unless that is necessary for interoperability, and may not be used to make a program substantially similar in its expression.

In the United States, 17 U.S.C. section 1201(f) allows a person who has lawfully obtained the right to use a copy of a program to get around a technical protection measure in order to identify and analyse the elements needed for interoperability of an independently created program, when those elements were not readily available. The information may be shared only to enable interoperability, and none of this may infringe copyright or break other laws.

Read what these rules do *not* say.

- They are about interoperability with an independently created program. A loader that lets mods talk to a game is a strong fit. A tool that unlocks paid content or defeats copy protection so people can play without buying is not.
- They do not override every contract. A game’s licence agreement or terms of service may restrict reverse engineering, and how far such terms can be enforced depends on where you live.
- They do not make online cheating legal or acceptable. Anti-cheat systems exist to protect other players, and this book never helps you get around them.

The practical rule for expert work: analyse only what your platform needs, keep a record of why you needed it, never ship the game’s own code or assets, and prefer official documentation, SDKs and data formats whenever they exist.

## 1.3 Choosing a licence for a platform

A mod is often published with no licence at all. A platform cannot be. Without a licence, nobody else may legally copy, change or redistribute your code, which defeats the point of a framework. The common choices fall into three families.

| Family | Examples | What others must do | Fits |
| --- | --- | --- | --- |
| Permissive | MIT, BSD, Apache-2.0 | Keep your copyright notice (Apache-2.0 also has patent and notice terms) | Libraries you want everyone to use, including closed mods |
| Weak copyleft | LGPL, MPL-2.0 | Share changes to your files; their own code can stay closed | Frameworks where you want fixes back but not to control dependants |
| Strong copyleft | GPL-3.0 | Release the whole combined work under the GPL when they distribute it | Tools and engines you want to keep open, such as reimplementations |

Two details matter for game modding in particular.

- **Your code runs inside a proprietary game.** A GPL loader that is injected into a closed-source game creates questions about what the “combined work” is. Many modding frameworks choose permissive or weak copyleft licences partly to avoid that argument. If you want strong copyleft for a framework that loads into a closed game, take advice first.
- **Code and art need different licences.** Software licences fit code badly when applied to textures and music. Creative Commons licences such as CC BY 4.0 fit art better. Put each in its own folder with its own licence file, and say so in the README.

Mark every source file with an SPDX identifier, a one-line comment like `SPDX-License-Identifier: MIT`. Tools can then check the licences of a whole modpack automatically, and Exercise 1.3 asks you to write one.

## 1.4 Accepting contributions safely

When someone sends a pull request, you need some assurance that they had the right to send it. There are two common mechanisms.

**A contributor licence agreement (CLA)** is a document each contributor signs, usually once, that grants the project rights to their contributions. CLAs are thorough but add friction, and some contributors refuse to sign them.

**The Developer Certificate of Origin (DCO)** is lighter. It is a short statement, copyright the Linux Foundation and its contributors, in which a contributor certifies one of three things: that they wrote the contribution and may submit it under the project’s licence, that it is based on earlier work under a suitable open-source licence they may submit with changes, or that it came to them from someone who certified one of those and they have not changed it. A fourth clause records that they understand the contribution and their sign-off are public and kept indefinitely.

Contributors agree to the DCO by adding a line like `Signed-off-by: Ana Ruiz <ana@example.org>` to each commit. Git adds it for you with `git commit --signoff` (or `-s`). Git’s own documentation is careful to say that the meaning of a sign-off depends on the project, so your CONTRIBUTING file must state that a sign-off means agreement to the DCO. Chapter 13 builds a checker that rejects unsigned commits.

## 1.5 Platform and brand terms

Every large game publishes rules for fan works and mods, and an expert should read them before building on the game. They differ a great deal. Minecraft’s usage guidelines are a useful example of what such rules contain. In December 2026 they said that a mod may be distributed only as the mod, not as a modded copy of the game; that a mod may not add play-to-earn features or tie in-game features to ownership outside the game, such as an NFT; and that material using the brand should carry a prominent disclaimer that it is not an official product and not approved by or associated with Mojang or Microsoft.

Other publishers allow paid mods through their own stores, as Chapter 14 describes. Still others say nothing at all, which does not mean anything is allowed. Make a short file for each game your platform supports, with links to its terms, what they allow, and the date you last read them.

## 1.6 Data you will hold

A platform collects data even if it does not mean to: crash reports contain user names in file paths, download logs contain IP addresses, and accounts contain email addresses. The second book (16.3) covered consent for crash reports. At platform scale add three habits.

1. **Collect less.** Strip home directory names from paths and hash machine identifiers before they leave the player’s computer. Chapter 10’s triage works on stack frames and needs neither.
2. **Keep it for a stated time.** Delete raw reports after the period your privacy notice gives, and keep only aggregated counts.
3. **Know your obligations.** Data protection laws apply to hobby projects too. If players in many countries use your platform, read the rules that apply to you or ask for advice.

## 1.7 A checklist before you start

- Is there an official SDK, modding API or documented format? Use it first.
- Is the analysis you plan needed for interoperability, and is it limited to what you need?
- Does the game’s licence agreement or modding policy restrict what you plan?
- Does your platform avoid shipping the game’s code and assets?
- Have you chosen a licence for code and a separate one for art?
- Does CONTRIBUTING say what a sign-off means?
- Do you know what personal data you collect and for how long?

## Exercises

1. A player asks you to add a feature to your loader that unlocks a game’s paid cosmetic items for free. Using section 1.2, write two or three sentences explaining why you will not, and suggest something you could build instead.
2. You maintain an MIT-licensed framework. A contributor offers a module copied from a GPL-3.0 project. What happens to your framework’s licence if you accept it, and what are your options?
3. Write a Python function `licence_report(root)` that walks a folder, reads the first five lines of every `.py`, `.lua` and `.cs` file, and returns a count of SPDX identifiers found, plus a list of files with none.
