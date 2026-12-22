# 0x441d70 EndTurnOfAllComputerColonies
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441d70 |
| Name | EndTurnOfAllComputerColonies |
| Range | 0x441d70-0x441d98 40 sha256:fe01e45d2140965047cc0bf2b0885b558e778ddb0e810750a5b9a907975c8343 |
| System | 2 |
| File | 02_turn_flow/0x441d70_EndTurnOfAllComputerColonies.md |
| Status | written |
| Build order | 22 |
| Tracker | 1401 |
| Rules | T8 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, slots 0 to 6; 3 or more = computer) |
| Writes | none (the End Turn sender 0x4464b1 writes) |
| Random | none |
| Calls | 0x4464b1 SendEndTurn |
| Called by | 0x446d6c NetworkPlayEndForLastHuman; 0x446dd6 NetworkSessionDropPlayer; 0x45318c ColonyEliminationRemoveEverything |
| Data | none |
| Tests |  |

## What it does

For each player slot 0 to 6 whose player type is 3 or more (a computer colony), ends that colony's turn through the End Turn sender 0x4464b1, in slot order; human, unclaimed (-1) and empty slots are skipped.

## How it is used

Called when a network game falls back to local play (0x446d6c), when a new host has taken over after the old host dropped (0x446dd6), and when an eliminated colony leaves exactly one human (0x45318c), so that the computer colonies end their turns again under the new host (spec T8 .150875).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x441d70-0x441d73
i32 player = 0                                                   ; 0x441d74
while player < 7 (signed)     # slots 0 to 6; tested at the end of each pass; the first pass always runs ; 0x441d90-0x441d93
{
    i32 player_type = sx8(i8[0x4ed50d + player * 0x25e])     # player records + 1 player type; imul by 0x12f, scaled by 2 ; 0x441d76-0x441d7c
    if player_type >= 3 (signed)     # a computer colony (3 or more); unclaimed (-1), empty (0) and humans (1, 2) are skipped ; 0x441d84-0x441d87
        SendEndTurn 0x4464b1(player)     # the End Turn sender: ends that colony's turn ; 0x441d89-0x441d8a
    player = player + 1                                          ; 0x441d8f
}
frame pop ebx; pop ebp; ret                                      ; 0x441d95-0x441d97
```
