# Chapter 16: Sustaining a Large Mod for Years


The best-loved mods are maintained for years, through dozens of game updates, by people whose lives change around them. This last chapter covers the long run: a support policy players can rely on, communication that prevents support overload, crash reporting that respects consent, governance for projects with several maintainers, funding within the rules, and handing a project on or ending it well.

## 16.1 A support policy

State plainly which versions you support, and keep to it. A policy for a large mod might read:

| Line | Game versions | Receives |
| --- | --- | --- |
| 4.x (current) | 1.5 and later | Features and fixes |
| 3.x (long-term support) | 1.4 | Fixes for crashes and save problems for six months after 4.0 |
| 2.x and earlier | 1.3 and earlier | Nothing; still downloadable, clearly marked unsupported |

A long-term support line lets players on an older game version keep playing safely while you move on. Its cost is cherry-picking fixes between branches (first book, 13.2), so keep it short and finite.

## 16.2 Communication that scales

Every question you answer once in public saves you answering it a hundred times in private.

- **Changelogs written for players:** what changed for them, what to do, and any save compatibility notes, before the technical detail.
- **A known issues list**, pinned where players report bugs, so duplicates drop.
- **A status line during game updates:** “Game 1.6 broke the economy panel; a fix is in testing; expected within days.” Silence produces floods of “is this dead?”.
- **A roadmap with honest uncertainty**, if you publish one at all. Promise directions, not dates.
- **One front door for reports**, such as an issue tracker with a template that asks for the mod list, logs and steps (first book, 11.7).

## 16.3 Crash reports with consent

Automatic crash reports help find bugs that players never report, but they send data from players’ machines, so they need explicit consent:

1. **Off by default.** Ask once, in plain words, saying exactly what is sent and where.
2. **Collect the minimum:** mod version, game version, loader version, mod list, the error and stack trace. Strip user names from file paths. Never collect saves, chat or anything personal without a separate, specific request.
3. **Show the report** before it is sent, or let the player choose to send it manually.
4. **Say how long you keep reports** and who can see them, and honour requests to delete them.

Many players will be happier pasting a log into an issue themselves. Make that easy too: a command that writes a ready-to-paste report, with the patch report from Chapter 5 (5.10) included.

## 16.4 Governance

When a mod has several maintainers, decide how decisions are made before the first disagreement.

- **Maintainers and areas.** Write down who maintains what. Git hosting services let you list required reviewers per folder, often in a `CODEOWNERS` file.
- **A decision process.** For example: anyone may propose; the area maintainer decides; disputes go to a vote of maintainers; decisions are recorded.
- **A code of conduct** for the project’s spaces, with someone named to enforce it.
- **Access hygiene.** Publishing rights, signing keys and site accounts are held by at least two trusted people, with two-factor sign-in, and reviewed when people leave.

## 16.5 Funding within the rules

The first book set out the rules on money (first book, 2.5): donations and memberships are usually allowed for free mods; selling mods or paywalling features usually needs the publisher’s permission, except through official programmes. For a large project, add:

- **Be transparent** about what donations fund (hosting, tools, time).
- **Never trade features for money** unless the publisher’s terms and the platform allow it.
- **Split fairly** when a team receives money, by an agreement made in advance.
- **Mind taxes and platform rules** where you live once amounts become significant.

## 16.6 Handing on, or ending well

Every maintainer eventually stops. Plan for it while you still care:

1. **Keep the project transferable:** documented build, environment file (Chapter 1, 1.6), contribution guide, and no knowledge that lives only in your head.
2. **State your permissions** on the mod page: may others continue it, fork it, port it? A clear licence (first book, 2.6) answers most questions.
3. **Hand over deliberately.** Announce a successor, transfer access and keys in a planned way, and stay available for a few weeks.
4. **Or end clearly.** Mark the mod as discontinued, say which game version is the last supported, leave the final release downloadable, and point to alternatives if there are any.

## 16.7 From maintainer to professional

The skills in this book are professional skills: reading formats, writing tools, patching live systems safely, designing APIs, managing determinism, migrating data, testing, securing a supply chain, and leading volunteers. Present them that way. A portfolio that links to your repositories, shows a before-and-after performance fix, explains an API you designed and how dependants survived a major version, or describes a desync you tracked down, tells an employer more than any certificate. Many studios hire from modding communities because the work is real and public.

## Exercises

1. Write a support policy for one of your mods, in the form of the table in 16.1, with the reasoning for each line.
2. Write the consent prompt for an optional crash reporter in under 80 words, then list exactly which fields the report contains.
3. Draft a `GOVERNANCE.md` for a mod with three maintainers covering areas, decisions, conduct and access.
4. Write the discontinuation notice for a mod you are ending: what players should know, what still works, and where to go next.

# Appendices
