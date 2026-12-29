# Rules documents (local copies)

The working documents of the rules work, as local files. Each file name gives the document's revision; the copies were made by the work's own merges of every document change (session 185 read back its own edit: the flood ring limit of O038 in F20.2) and match it at that revision.

| File | Document | Revision | Form |
| --- | --- | --- | --- |
| rules_spec_rev2867.txt | Deadlock Remake — Starter Rules Spec (the rules of the game as DEADLOCK.exe v1.31 implements them) | 2867 | Text. First line `rev 2867`; then one line per block: `[block id] text`; a heading line starts with `#`, `##` or `###` before its block id, a list item has `- ` after its block id, a table row is `[block id] \| cell \| cell \|`, one row per line. |
| rules_spec_rev2867.xml | the same document in its full structure (paragraphs, lists, tables, inline marks), as the document service gives it | 2867 | XML, one element per block, `id` attributes `mrht1k1bnvz.N` |
| rules_spec_rev2867_index.tsv | index of the rules spec: rule id, section, block id, the code addresses it cites, keywords, tag (Exe = confirmed from the code) | 2867 | tab-separated |
| ui_doc_rev1065.txt | Deadlock Remake — Original UI Spec (how the original looks and behaves on screen: dialogs, menus, keys, drawing) | 1065 | Text, as the rules spec text, block ids `mghqw6rscwp.N` |
| tracker_rev310_inventory.tsv | the tracker's Inventory sheet: one row per item of the exe (2,539 rows: data tables, functions, dialogs, strings...; status Documented 1,344, Not a rule 1,195), with its status, class, address, spec reference, notes and system (0-16) | 310 | tab-separated; columns row, id, layer, item, status, class, address, specref, notes, system |
| remake_decisions_rev305.md | Deadlock Remake — Decisions (the choices for the web remake, kept out of the rules spec: the Remake notes table, the decisions of the design chat, the list of the original's errors and what the remake does instead, and the Decision log) | 305 | Markdown, exported from claude.ai on 2026-12-19; the changes of revisions 6 to 14 made on 2026-12-22, those of revisions 15 to 85 on 2026-12-23, those of revisions 86 to 283 on 2026-12-24, those of revisions 284 to 300 on 2026-12-26, those of revisions 301 to 305 on 2026-12-29 |
| original_errors.md | Errors of the original: for each error of the decisions document's list what the code does, what it looks like in play, the exact steps of the correction, and what it changes in the random draws | with decisions 305 | Markdown, by error number (BAT-1, AI-1, ...) |

## Ids

- Rules spec: rule ids F<section>.<n>; a reference such as `.24650` or `(.24650)` is the block id `mrht1k1bnvz.24650` (the number in brackets at the start of a line of the text file). "Formulas N" names a numbered paragraph of the section Formulas from the game's code; "Appendix" is the save-file layout and the other appendices at the end.
- UI doc: ids U<section>.<n>; the tracker's Spec ref writes them as `UI U<section>.<n>`.
- Addresses `0x4.....` are virtual addresses in DEADLOCK.exe (image base 0x400000); the same address names the routine's pseudocode file (pseudocode\<system>\0xADDR_Name.md) and its row in pseudocode\routines.tsv.

## On claude.ai

- The live documents stay on claude.ai: rules spec https://claude.ai/artifact/6UJ8DpDLcpr44WRJFme2aa, UI doc https://claude.ai/artifact/JsPLFTehbuNo1EhEhAQ8jg, tracker https://claude.ai/artifact/WcqnRCPoRrkKwaU12L9BnX (its Summary sheet holds only counts of the Inventory statuses). A formatted export of each (Markdown or Word) can join these files in the same way.
