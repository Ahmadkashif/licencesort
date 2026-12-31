# licencesort: spec

**For:** a developer who finds an unusual licence text in a package and wants to know what sort of thing it is before reading it closely.

**Done when:**
1. A licence text gets one of ten kinds and one of four broad answers: open use, share back, limits on use, other agreement.
2. It shows the sentences that led there, taken word for word from the text.
3. It names the closest known licence, and recognises a near copy.
4. It says "not sure" when it is not, and refuses a text too short to read.
5. `licencesort demo` works offline and writes one page.
6. It is measured on licences from owners it never saw, against copying the kind of the most similar licence.

**Out of scope:** legal advice, checking whether two licences fit together, finding licences inside code, languages other than English.
