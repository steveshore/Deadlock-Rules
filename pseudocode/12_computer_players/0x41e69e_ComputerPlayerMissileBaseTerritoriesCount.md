# 0x41e69e ComputerPlayerMissileBaseTerritoriesCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e69e |
| Name | ComputerPlayerMissileBaseTerritoriesCount |
| Range | 0x41e69e-0x41e6cf 49 sha256:02b24c2c8a9590bfe43fc8f7f3981a95f50a0810df336d139c6c72eb92f30d7f |
| System | 12 |
| File | 12_computer_players/0x41e69e_ComputerPlayerMissileBaseTerritoriesCount.md |
| Status | written |
| Build order | 1 |
| Tracker | 688 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number, the task force's owner + 0xa; never read); list:ptr@[ebp+0xc] (first entry of the colony's territory list ring, 0x4b4d60 at the only call site: entry + 0 territory record, entry + 4 next entry) |
| Returns | i32@eax the number of listed territories that have a missile building (family 10, Missile Base), finished or not, 0 or more |
| Reads | entry+0x0:ptr territory record; entry+0x4:ptr next entry |
| Writes | none |
| Random | none |
| Calls | 0x428d62 BuildingOfFamilyFind |
| Called by | 0x41e6cf ComputerTaskForcePummelAction |
| Data | none |
| Tests | T3-0x41e69e-01 |

## What it does

Walks the territory list ring once from the entry passed and counts the territories in which BuildingOfFamilyFind 0x428d62(territory, 10, 0) finds a missile building (Missile Base), finished or not.

## How it is used

The Pummel step 0x41e6cf (phase 0, kind 12) looks for a target when it has 4 or more members and the count is exactly 1 (spec .329598).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x41e69e-0x41e6a4
# argument 1 (the player number) is never read
ptr entry = argument 2     # the first entry of the territory list ring ; 0x41e6a5
ptr first_entry = entry     # kept at [ebp-0x4]                  ; 0x41e6a8
i32 count = 0                                                    ; 0x41e6ab
while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x41e6c0-0x41e6c3
    ptr territory = u32[entry + 0]     # entry + 0 territory record ; 0x41e6ad
    if BuildingOfFamilyFind 0x428d62(territory, 10, 0) != -1     # a missile building (Missile Base), finished or not ; 0x41e6af-0x41e6ba
        count = count + 1                                        ; 0x41e6bc
    end
    entry = u32[entry + 4]     # entry + 4 next entry            ; 0x41e6bd
end
return count                                                     ; 0x41e6c5
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8         ; 0x41e6c7-0x41e6cc
```
