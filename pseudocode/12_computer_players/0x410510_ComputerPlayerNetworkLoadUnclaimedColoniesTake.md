# 0x410510 ComputerPlayerNetworkLoadUnclaimedColoniesTake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410510 |
| Name | ComputerPlayerNetworkLoadUnclaimedColoniesTake |
| Range | 0x410510-0x410565 85 sha256:34ae890aa00e75ae90629953ce0e1e54fa075f79129c1cfa61806946b93b5a8a |
| System | 12 |
| File | 12_computer_players/0x410510_ComputerPlayerNetworkLoadUnclaimedColoniesTake.md |
| Status | written |
| Build order | 1 |
| Tracker | 424 |
| Rules | F33.16 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4ed50c:player records, 0x25e bytes each, slots 0 to 6 (the address is used as a number); player + 0x1 (i8 player type, -1 unclaimed) |
| Writes | player + 0x1 (u8 player type: 3 + (slot mod 4) for a slot still unclaimed); player + 0x0 (u8 player number = slot, all 7 slots) |
| Random | none |
| Calls | 0x4120a4 ComputerPlayerPersonalitySetup |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony |
| Data | none |
| Tests |  |

## What it does

At the end of a network load, makes every slot still unclaimed (player type -1) a computer colony of type 3 + (slot mod 4): Senator Bob in slots 0 and 4, William the Cool in 1 and 5, Psycho Psusie in 2 and 6, Techademus in 3. Then, for slots 0 to 6 in order, sets the player number byte to the slot and runs ComputerPlayerPersonalitySetup 0x4120a4, which does nothing for a slot below type 3.

## How it is used

Draw order: it draws nothing itself; for each computer slot in slot order 0 to 6, 0x4120a4 runs that personality's setup routine, whose draws (Senator Bob's 0x4115ba and Techademus's 0x411ea8 draw with FirstGeneratorNext 0x440696, and the opening-script choice 0x417774 that the setups call draws too) come in that slot's turn.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x410510-0x410514
ptr players = 0x4ed50c     # player records, 0x25e bytes each, slots 0 to 6 ; 0x410515
i32 slot = 0                                                    ; 0x41051a
while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x410545-0x410548
    i32 player_type = sx8(i8[players + slot * 0x12f * 2 + 0x1])     # player type; -1 = unclaimed (signed product, lower 32 bits kept) ; 0x41051c-0x410522
    if player_type + 1 == 0     # unclaimed ; 0x410527-0x410528
        i32 remainder = slot & 0x80000003     # signed remainder of slot / 4, taken with the sign of slot ; 0x41052a-0x41052c
        if remainder < 0 (signed)     # never: slot is 0 to 6 ; 0x410531
            remainder = ((remainder - 1) | 0xfffffffc) + 1      ; 0x410533-0x410537
        end
        u8[players + slot * 0x12f * 2 + 0x1] = trunc8(remainder + 3)     # type 3 + (slot mod 4): 3 Senator Bob, 4 William the Cool, 5 Psycho Psusie, 6 Techademus ; 0x410538-0x410540
    end
    slot = slot + 1                                              ; 0x410544
end
slot = 0                                                         ; 0x41054a
while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41055c-0x41055f
    u8[players + slot * 0x12f * 2] = trunc8(slot)     # player number byte (player + 0x0) = its slot ; 0x41054c-0x410552
    ComputerPlayerPersonalitySetup 0x4120a4(slot)     # returns at once for a type below 3 ; 0x410555-0x410556
    slot = slot + 1                                              ; 0x41055b
end
frame pop esi; pop ebx; pop ebp; ret                             ; 0x410561-0x410564
```
