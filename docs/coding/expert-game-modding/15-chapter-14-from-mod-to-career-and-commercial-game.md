# Chapter 14: From Mod to Career and Commercial Game


Some of the most important games of the last thirty years started as mods, and many professional game developers started as modders. This chapter looks at how that happened in three well-documented cases, at the official programmes that now pay creators for mod-like work, at who owns what you make, and at how to turn modding experience into a job. Programmes and terms change, so every figure here is dated, and you should read the current terms before relying on any of them.

## 14.1 Three mods that became games

**Counter-Strike.** Minh Le and Jess Cliffe built Counter-Strike as a mod for Half-Life. It circulated in beta from June 1999 (a Valve press release gives fall 1999), Valve acquired the intellectual property and brought both creators in-house in 2000, and Counter-Strike 1.0 was officially released on November 9, 2000.

**Defense of the Ancients.** DotA was made with the World Editor of Warcraft III: Reign of Chaos and its expansion The Frozen Throne. The modder Eul created the first version in 2003, inspired by the StarCraft custom map Aeon of Strife. DotA-Allstars combined popular heroes into one map, and Steve “Guinsoo” Feak took over its development in March 2004, followed later by the pseudonymous designer IceFrog. Valve acquired the DotA intellectual property in 2009, hired IceFrog in October 2009 to lead a standalone sequel, and released Dota 2 in July 2013.

**DayZ.** Dean Hall, a former New Zealand Army soldier, designed DayZ as a multiplayer zombie survival mod for Arma 2 and its expansion Operation Arrowhead. In 2012 it was credited with more than 300,000 sales of Arma 2 within two months and put the three-year-old game at the top of Steam’s sales charts for over seven weeks. On August 7, 2012, Hall announced that DayZ would become a standalone game developed by Bohemia Interactive, Arma’s developer, with Hall as project leader.

Three lessons recur.

1. **The mod found a game nobody had made yet.** Each one invented or crystallised a kind of play: team-based tactical shooting, a three-lane hero battle, open-world survival among other players.
2. **The platform holder became the partner.** In every case the company that made the base game, or one close to it, took the mod commercial. A mod’s natural first buyer is the owner of its game.
3. **The community came first.** Each mod had a large, engaged player base before any deal. That base was the proof of demand that made the deal possible.

## 14.2 Programmes that pay creators

Since those early cases, several platforms have built formal ways to pay people who make content inside their games. They differ a great deal, and each has eligibility rules.

| Programme | What creators make | How they are paid | Key conditions (as read in December 2026) |
| --- | --- | --- | --- |
| Roblox Developer Exchange (DevEx) | Experiences and items on Roblox | Earned Robux exchanged for real money | At least 13 years old, at least 30,000 Earned Robux, a verified email address, accepted DevEx terms and a tax form; standard rate 0.0038 US dollars per Earned Robux |
| Fortnite Creator Economy 2.0 | Islands in Fortnite, including with Unreal Editor for Fortnite | Monthly engagement payouts from a pool of 40% of net revenue from the Item Shop and related purchases | Announced March 22, 2023; legal entities, or creators aged 18 or older with accounts at least 90 days old, enrolled in the Island Creator Program |
| Bethesda Creations, Verified Creators | Mods for Skyrim Special Edition and other Bethesda games | Verified creators can charge for their creations and receive royalties | Relaunched with a December 2023 update; creators apply to the Verified program and follow its content rules |

These programmes are real income for some creators, but they are not the same as owning a game. The platform sets the rules, the share, and the rate, and can change them. Roblox’s own page notes that rates may change and that eligibility is reviewed on each request. Treat any programme as one channel among several, and keep your own community channels, such as a website, a mailing list or a Discord server, that the platform does not control.

Other publishers forbid selling mods outright or allow only donations, and some, like Minecraft’s usage guidelines described in Chapter 1, set specific rules about how mods may be distributed and what they may sell. Always read the specific game’s rules.

## 14.3 Who owns what you make

Ownership of mod content is less obvious than it looks.

- **Your original work is yours,** subject to the licence agreements you accepted. Many games’ terms grant the publisher a licence to content made with their tools or for their game, and some go further. Read the clause before you invest years.
- **Anything derived from the game is not only yours.** A mod that uses the game’s characters, setting or assets depends on the publisher’s permission, whatever its quality.
- **Contributions belong to their contributors** unless they assigned them. This is another reason for the DCO or a CLA (Chapter 1): if a commercial opportunity comes, you need to know you can offer what the team made.
- **A team needs an agreement before money appears.** Decide early, in writing, how the team would share income and decisions if the project ever earns money. That conversation is much easier before there is money to argue over.

## 14.4 Going standalone

Turning a mod into its own game means replacing everything that came from the base game, which the second book (15.8) introduced. At the expert level, plan for these.

1. **Engine and licence.** Choose a commercial or open engine and budget for its licence terms, or license the original engine from its owner if that is offered.
2. **New intellectual property.** Replace every asset, name and story element that belongs to the original game. Players will notice anything you miss, and so will lawyers.
3. **The platform you built.** Everything in Parts II and III of this book transfers. A standalone game that ships with a resolver, a VFS, patching and budgets is a modding platform from day one, and modders are often its best marketing.
4. **The community.** Keep the mod available and supported during the transition. Players who feel abandoned do not follow you to a paid product.

## 14.5 Modding as a path into the industry

Many studios hire people with strong modding portfolios, because a shipped mod demonstrates things that coursework does not: finishing, working within someone else’s engine, supporting real users, and collaborating with strangers. Present your work the way a hiring lead reads it.

- **Lead with shipped work.** Name the mod, link it, give its audience size, and say exactly what you did on it.
- **Show the hard parts.** A resolver that explains its failures, a crash triage pipeline, a porting tool that saved a community weeks: these are senior engineering stories.
- **Write post-mortems.** A short honest write-up of what went well and what did not shows judgement better than any feature list.
- **Keep your code readable and public,** where licences allow, with tests and a README.
- **Respect the rules in public.** A portfolio full of cheats, DRM workarounds or ripped assets ends conversations with studios, which are exactly the companies whose rules those tools break.

## Exercises

1. Choose a game you know that has an active modding scene. Find its current rules for selling mods, accepting donations and using its assets, and summarise them in five bullet points with the date you read them and links to the pages.
2. Write a one-page team agreement for a four-person mod team covering credit, decision making, what happens to the project if someone leaves, and how income would be shared if the project ever earned money.
3. Write a portfolio entry, of at most 200 words, for an imaginary large mod you led, using the advice in 14.5.
