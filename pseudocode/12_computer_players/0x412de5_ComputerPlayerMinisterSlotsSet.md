# 0x412de5 ComputerPlayerMinisterSlotsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412de5 |
| Name | ComputerPlayerMinisterSlotsSet |
| Range | 0x412de5-0x412e57 114 sha256:c36185826270be3701f6d528a6caba7d7a97be92d99b774b4bb66a237638b378 |
| System | 12 |
| File | 12_computer_players/0x412de5_ComputerPlayerMinisterSlotsSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 488 |
| Rules | Formulas 33 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); list:ptr@[ebp+0xc] (minister list: 6 entries of 8 bytes, minister id then weight); clear:i32@[ebp+0x10] (not 0: each slot is set to 0 first) |
| Returns | none |
| Reads | list + 8 x i:u32 minister id, + 8 x i + 4:u8 weight; 0x470b88 minister table, 16 bytes per id: + 0x4:u32 score routine, + 0x8:u32 orders routine, + 0xc:u32 follow-up routine; 0x4ed50c player records, 0x25e bytes each (the address is used as a number) |
| Writes | 0x4ed50c player record + 0x5a minister slots, 6 of 0x56 bytes: slot + 0x0:u8 position, + 0x1:u8 weight, + 0x2:u32 score routine, + 0x6:u32 orders routine, + 0xa:u32 follow-up routine; the whole 0x56-byte slot set to 0 first when clear is not 0 (0x45f34c) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x411420 SenatorBobMinisterWeightsSet; 0x4115ba SenatorBobSetup; 0x4117b0 WilliamTheCoolSetup; 0x4117f7 WilliamTheCoolMinisterWeightsSet; 0x411c9d PsychoPsusieSetup; 0x411ce8 SpyderTheSpoilerSetup; 0x411d33 SpyderTheSpoilerTurn; 0x411ea8 TechademusSetup; 0x411f14 TechademusTurn |
| Data | computer_players.json#tables.ministers; computer_players.json#tables.minister_weight_lists |
| Tests | T3-0x412de5-01 |

## What it does

Fills the six minister slots of a computer player from a minister list: slot i gets its position i, the weight of list entry i and the score, orders and follow-up routines of that entry's minister (table 0x470b88), after setting the slot to 0 when clear is not 0.

## How it is used

Every call passes clear 0 except Psycho Psusie's setup (0x411cce, clear 1); the setups and the per-turn weight changes (F33.5) use it.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x412de5-0x412deb
ptr player_record = argument 1 * 0x25e + 0x4ed50c     # player record (signed product, lower 32 bits kept); kept at [ebp-4] ; 0x412dec-0x412df9
i32 position = 0                                                 ; 0x412dfc
while position < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412e4a-0x412e4d
    ptr slot = position * 0x56 + player_record + 0x5a     # minister slot ; 0x412dfe-0x412e04
    ptr list = argument 2     # 6 entries of 8 bytes: minister id (32-bit), weight (low byte of the next 32-bit number) ; 0x412e07
    ptr minister = (u32[list + position * 8] << 4) + 0x470b88     # minister table, 16 bytes per id (shift wraps) ; 0x412e0a-0x412e10
    if argument 3 != 0     # clear the slot first                ; 0x412e16-0x412e1a
        call 0x45f34c(slot, 0, 0x56)     # memset: the whole slot to 0; cdecl, the caller removes the arguments ; 0x412e1c-0x412e26
    end
    u8[slot + 0x1] = u8[list + position * 8 + 0x4]     # weight  ; 0x412e29-0x412e30
    u8[slot + 0x0] = trunc8(position)     # position, not the minister id ; 0x412e33-0x412e35
    u32[slot + 0x2] = u32[minister + 0x4]     # score routine    ; 0x412e37-0x412e3a
    u32[slot + 0x6] = u32[minister + 0x8]     # orders routine   ; 0x412e3d-0x412e40
    u32[slot + 0xa] = u32[minister + 0xc]     # follow-up routine ; 0x412e43-0x412e46
    position = position + 1                                      ; 0x412e49
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0xc       ; 0x412e4f-0x412e54
```
