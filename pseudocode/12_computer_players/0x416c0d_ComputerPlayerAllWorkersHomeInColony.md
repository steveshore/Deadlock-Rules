# 0x416c0d ComputerPlayerAllWorkersHomeInColony
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x416c0d |
| Name | ComputerPlayerAllWorkersHomeInColony |
| Range | 0x416c0d-0x416c2c 31 sha256:b68069d8da7639dab61bced7fdc5478fc341d3847f31c2337826291ea059709e |
| System | 12 |
| File | 12_computer_players/0x416c0d_ComputerPlayerAllWorkersHomeInColony.md |
| Status | written |
| Build order | 24 |
| Tracker | 554 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number, never read); list:ptr@[ebp+0xc] (first entry of the colony's territory list ring, 0x4b4d60 at every call site) |
| Returns | none (eax is left as SendAllWorkersHome 0x4459e0 left it) |
| Reads | list entry + 0x0 (ptr territory), + 0x4 (ptr next entry) |
| Writes | none |
| Random | none |
| Calls | 0x4459e0 SendAllWorkersHome |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | none |
| Tests | T3-0x416c0d-01 |

## What it does

Sends every territory of the colony's territory list, the first entry included, its workers home (SendAllWorkersHome 0x4459e0, command 27), so each turn the ministers staff every building again from idle workers.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x416c0d-0x416c11
ptr entry = argument 2     # argument 1 (the player) is never read ; 0x416c12
ptr first_entry = entry     # list: first entry of the colony's territory list ring (0x4b4d60 at every call site) ; 0x416c15
while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x416c17
    ptr territory = u32[entry + 0x0]                             ; 0x416c17
    SendAllWorkersHome 0x4459e0(territory)     # command 27     ; 0x416c19-0x416c1a
    entry = u32[entry + 0x4]     # next entry of the ring        ; 0x416c1f
end     # loop test entry != first_entry                         ; 0x416c22-0x416c24
frame pop esi; pop ebx; pop ebp; ret 8     # eax is left as 0x4459e0 left it ; 0x416c26-0x416c29
```
