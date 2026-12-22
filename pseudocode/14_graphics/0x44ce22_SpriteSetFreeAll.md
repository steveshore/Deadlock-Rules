# 0x44ce22 SpriteSetFreeAll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ce22 |
| Name | SpriteSetFreeAll |
| Range | 0x44ce22-0x44ce34 18 sha256:f6f2da3e3dd17790fc16be509da2df26b771b3dadec805ad752b2ae96b79488f |
| System | 14 |
| File | 14_graphics/0x44ce22_SpriteSetFreeAll.md |
| Status | written |
| Build order | 4 |
| Tracker | 1700 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; unused:u32@[ebp+8] (not read; every caller passes 1) |
| Returns | none (eax holds 0, the last result of 0x44cdb9) |
| Reads | none |
| Writes | none (through 0x44cdb9: the ring's oldest index, the groups' loaded bits and frame record pictures) |
| Random | none |
| Calls | 0x44cdb9 SpriteSetFreeOldest |
| Called by | 0x4357dc CombatReportCommand; 0x44ce34 SpriteSetGlobalAndPhaseSetsFree; 0x44cff9 |
| Data | sprite_groups.json#loading |
| Tests |  |

## What it does

Frees the oldest sprite set (0x44cdb9) again and again until the ring is empty, so every phase set's groups are marked unloaded and their blocks freed.

## How it is used

Called with 1 on the Combat Report path (0x435899, 0x4358f9 in 0x4357dc), by the release of all sprites 0x44ce34 (program exit and the global set reload) and by 0x44cff9, which nothing calls.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44ce22-0x44ce23
# argument 1 is not read (every caller passes 1)
while SpriteSetFreeOldest 0x44cdb9(1) != 0     # tested at the end of each pass; the first pass always runs; one set freed per pass until the ring is empty ; 0x44ce25-0x44ce2e
end
frame pop ebp; ret 4                                             ; 0x44ce30-0x44ce31
```
