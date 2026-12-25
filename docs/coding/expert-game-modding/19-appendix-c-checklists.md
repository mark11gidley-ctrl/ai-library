# Appendix C: Checklists


## Before building on a game

- [ ] Official SDK, API or documented formats checked first
- [ ] Analysis limited to what interoperability needs, and recorded
- [ ] The game’s licence and modding policy read, with the date
- [ ] No game code or assets shipped
- [ ] Code licence and art licence chosen separately

## A mod platform release

- [ ] Resolver explains every failure in words a player understands
- [ ] VFS conflict report visible to players
- [ ] Data patches checked for overlaps; conflicts reported with the winner
- [ ] Script budgets enforced and per-mod costs shown
- [ ] Manifests and index signed; keys pinned by the launcher
- [ ] Crash reporting asks consent and strips personal data

## A game update

- [ ] Data and API diffs published to mod authors
- [ ] Rename mapping reviewed by a person and published as a file
- [ ] Data mods ported automatically; unresolved references flagged
- [ ] Codemods run and pull requests opened, not silent changes
- [ ] Smoke tests run on popular packs
- [ ] Compatibility recorded in the index

## Leading a team

- [ ] Public roadmap with small, playable milestones
- [ ] CODEOWNERS and a review checklist in place
- [ ] Sign-off, licence and size checks automated in CI
- [ ] Release checklist kept in the repository
- [ ] Two people able to do every critical job
