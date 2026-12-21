# Appendix A. Checklists


## A.1 Before collecting

- [ ] Task, unit of data, and target population written down
- [ ] Provenance fields defined (source, time, license or consent basis, collector version)
- [ ] Legal basis checked for copyright, contract, personal data and acquisition
- [ ] Exclusions defined (opted-out sources, minors’ data, illegal content)
- [ ] Budget and volume targets set, with a coverage plan for key slices

## A.2 Before training

- [ ] Extraction, normalization and exact plus near-duplicate removal done, with removal logs
- [ ] Quality and content filters applied, and a sample of removed data read by a person
- [ ] Personal data masked or removed where there is no basis to keep it
- [ ] Labels audited: agreement reported, likely errors reviewed
- [ ] Coverage and bias audit done by slice
- [ ] Decontaminated against every evaluation set to be reported
- [ ] Dataset version ID recorded; dataset card written

## A.3 Before release

- [ ] Licenses and terms of every source permit the release
- [ ] Memorization and verbatim-reproduction tests run on the trained model
- [ ] Deletion and opt-out process documented and tested through lineage
- [ ] Training-content summary prepared where regulation requires one
