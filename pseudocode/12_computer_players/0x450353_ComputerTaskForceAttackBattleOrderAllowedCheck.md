# 0x450353 ComputerTaskForceAttackBattleOrderAllowedCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x450353 |
| Name | ComputerTaskForceAttackBattleOrderAllowedCheck |
| Range | 0x450353-0x4503bf 108 sha256:22ac404c5195c1c5c698629d021d97b633117d95449751fa2cf7b83933803ac8 |
| System | 12 |
| File | 12_computer_players/0x450353_ComputerTaskForceAttackBattleOrderAllowedCheck.md |
| Status | written |
| Build order | 0 |
| Tracker | 1782 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (unit record); order:i32@[ebp+0xc] (battle order: 1 Berserk, 2 Juggernaut) |
| Returns | i32@eax 1 when the unit may take the order, 0 when not; 1 for any order but 1 and 2 |
| Reads | unit + 7 (i8 class), + 8 (i8 owner); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b877a:i16 race table row 27 Berserk switch (working table 0x4b8600 + 14 x 27, 16-bit value per race); 0x4b8788:i16 race table row 28 Juggernaut switch (working table 0x4b8600 + 14 x 28, 16-bit value per race) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x450634 ComputerTaskForceAttackCommittedBattleOrdersSet |
| Data | races.csv |
| Tests | T3-0x450353-01 |

## What it does

Tells whether a unit may take the Berserk (1) or Juggernaut (2) battle order: only an infantry unit (class 1) whose owner's race has race table row 27 (Berserk, Human) or row 28 (Juggernaut, Tarth) not 0; any other order is allowed.

## How it is used

Called by the committed Attack step 0x450634 for each member not on Transfer, first with 2 (Juggernaut) and then with 1 (Berserk, used only for slots 4 to 15, counted from 0).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x450353-0x450354
i32 order = argument 2     # battle order asked for: 1 Berserk, 2 Juggernaut ; 0x450356
ptr unit = argument 1     # unit record                          ; 0x450359
if order == 1                                                    ; 0x45035c-0x45035f
    if sx8(i8[unit + 7]) != 1, return 0     # class not infantry ; 0x450361-0x450366, 0x450385-0x450387
    i32 race = sx8(i8[0x4ed50e + sx8(i8[unit + 8]) * 0x25e])     # player record + 2 race of the unit's owner (unit + 8) ; 0x450368-0x450372
    if u16[0x4b877a + race * 2] == 0, return 0     # race table row 27 Berserk switch (Human) not set ; 0x45037a-0x450383
end
if order == 2                                                    ; 0x450389-0x45038c
    if sx8(i8[unit + 7]) != 1, return 0     # class not infantry ; 0x45038e-0x450393, 0x4503b2-0x4503b4
    race = sx8(i8[0x4ed50e + sx8(i8[unit + 8]) * 0x25e])     # player record + 2 race of the unit's owner ; 0x450395-0x45039f
    if u16[0x4b8788 + race * 2] == 0, return 0     # race table row 28 Juggernaut switch (Tarth) not set ; 0x4503a7-0x4503b0
end
return 1     # allowed, and any order other than 1 and 2 is always allowed ; 0x4503b6
frame pop ebp; ret 8                                             ; 0x4503bb-0x4503bc
```
