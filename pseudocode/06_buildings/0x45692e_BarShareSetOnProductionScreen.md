# 0x45692e BarShareSetOnProductionScreen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45692e |
| Name | BarShareSetOnProductionScreen |
| Range | 0x45692e-0x456aaa 380 sha256:cf8a9c4a8552fd608cc2acbf40b99fd669c41e29bb36d88d14cf42b76a3fe005 |
| System | 6 |
| File | 06_buildings/0x45692e_BarShareSetOnProductionScreen.md |
| Status | written |
| Build order | 3 |
| Tracker | 1916 |
| Rules | B3 |
| Arguments | stdcall ret 0xc; window:u32@[ebp+8] (window handle of the bar control or the dialog; not read); bar:i32@[ebp+0xc] (bar 0 to 4); new_share:i32@[ebp+0x10] (the share asked for, in %) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x57eb40:ptr building record of the Building Production screen; 0x57eb44:i32 shares of bars 0 to 4 before the change (5 x i32, written by the screen before the call); 0x57eb20:u32 window handles of the bar controls 0 to 4 (5 x u32); 0x57eb3c:ptr territory record of that building; 0x57eb38:i32 square of that building; 0x47fa78:ptr local player record; building + 2 (i16 flags, bit 0x100 << bar = bar locked), + 0x19 (5 x i8 bar shares), + 0x1e (5 x u8 bar codes, 0 = no bar) |
| Writes | building + 0x19 + bar (i8 share) for each unlocked bar with a code whose share changes; 0x57eb0c:i32 outputs of bars 0 to 4 (5 x i32, written by 0x429d62) |
| Random | none |
| Calls | 0x465929; 0x429d62 BarOutputsOfBuilding; 0x456810 BuildingProductionDialogBarReadoutSet |
| Called by | 0x456aaa BuildingProductionDialogBarShareSetFromPoint; 0x457318 BuildingProductionDialogCommand |
| Data | none |
| Tests |  |

## What it does

Sets one bar's share on the Building Production screen (spec B3): nothing happens when the bar is locked, when no other bar with a code is unlocked, or when the other locked bars already hold 100 or more. Otherwise the new share is capped at 100 minus the locked total (no lower bound), and the rest (100 - locked total - new share) is split among the other unlocked bars in proportion to their shares before the change (0x57eb44; evenly when those add up to 0), each part signed and rounded toward zero, the last such bar in bar order taking the remainder; every bar whose share changed is repainted, then the outputs are worked out again (0x429d62) and 0x456810 shows each changed bar.

## How it is used

Called with the share from the bar drag (0x456aaa; the old shares at 0x57eb44 are copied when the mouse button goes down, so a whole drag shares from them), from the + and - buttons (0x457318, the share from 0x456fac, which copies them first) and with bar 4 and share 50 after a unit is queued when the fifth bar is below 50 (0x457318, B8, copied first).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x45692e-0x456936
ptr building_slot = 0x57eb40     # u32[0x57eb40] building record of the Building Production screen ; 0x456937
i32 locked_total = 0     # shares of the other locked bars    ; 0x45693c
i32 unlocked_old_total = 0     # local_0x4: old shares of the other unlocked bars ; 0x45693e-0x456940
# argument 1 (a window handle) is not read; i32 bar = argument 2 (0 to 4); i32 new_share = argument 3
if ((0x100 << bar) & sx16(i16[u32[building_slot] + 0x2])) != 0, go to done     # the bar itself is locked; the shift count is the low byte of bar ; 0x456943-0x456955
i32 unlocked_count = 0                                       ; 0x45695b
i32 index = 0                                                ; 0x45695d
# i32 shares_now[5] at local_0x28 (ebp - 0x28): the shares as they are before this routine changes them
while index < 5 (signed)     # tested at the end of each pass; the first test would always pass ; 0x4569a2-0x4569a5
{
    if u8[u32[building_slot] + index + 0x1e] != 0 and index != bar     # the bar has a code and is not the one being set ; 0x45695f-0x45696b
    {
        if ((0x100 << index) & sx16(i16[u32[building_slot] + 0x2])) == 0     # not locked ; 0x45696d-0x45697e
        {
            unlocked_count = unlocked_count + 1              ; 0x456980
            unlocked_old_total = unlocked_old_total + i32[0x57eb44 + index * 4]     # shares of bars 0 to 4 before the change; then jumps over the else ; 0x456981-0x45698b
        }
        else
        {
            locked_total = locked_total + sx8(i8[u32[building_slot] + index + 0x19]) ; 0x45698d-0x456994
        }
    }
    i32 shares_now[index] = sx8(i8[u32[building_slot] + index + 0x19])     # i32[ebp + index * 4 - 0x28] ; 0x456996-0x45699d
    index = index + 1                                        ; 0x4569a1
}
if unlocked_count == 0, go to done     # no other unlocked bar ; 0x4569a7-0x4569a9
if locked_total >= 100 (signed), go to done                  ; 0x4569af-0x4569b2
i32 room = 100 - locked_total     # local_0x8                ; 0x4569b8-0x4569bf
if new_share >= room (signed), new_share = room     # through a pointer to argument 3 or to local_0x8; there is no lower bound ; 0x4569c2-0x4569d4
i32 rest = 100 - locked_total - new_share     # local_0xc, for the other unlocked bars ; 0x4569d7-0x4569e1
i32 rest_left = rest     # local_0x10                         ; 0x4569e4-0x4569e7
i32 shared_count = 0     # local_0x14                         ; 0x4569ea-0x4569ec
index = 0                                                    ; 0x4569ef
while index < 5 (signed)     # tested at the end of each pass; the first test would always pass ; 0x456a63-0x456a66
{
    if u8[u32[building_slot] + index + 0x1e] == 0, go to next     # no code ; 0x4569f1-0x4569f8
    if ((0x100 << index) & sx16(i16[u32[building_slot] + 0x2])) != 0, go to next     # locked ; 0x4569fa-0x456a0b
    if index == bar                                          ; 0x456a0d-0x456a10
    {
        i32 share = new_share     # then jumps to compare    ; 0x456a12-0x456a15
    }
    else
    {
        if unlocked_old_total != 0                           ; 0x456a17-0x456a1b
        {
            share = (i32[0x57eb44 + index * 4] * rest) / unlocked_old_total     # signed product, lower 32 bits kept; the quotient rounds toward zero; then jumps over the else ; 0x456a1d-0x456a2b
        }
        else
        {
            share = rest / unlocked_count     # evenly: signed, rounds toward zero ; 0x456a2d-0x456a31
        }
        shared_count = shared_count + 1                      ; 0x456a33
        rest_left = rest_left - share                        ; 0x456a36
        if unlocked_count == shared_count, share = share + rest_left     # the last unlocked bar takes the remainder ; 0x456a39-0x456a3e
    }
    compare: if share != sx8(i8[u32[building_slot] + index + 0x19])     # label: the bar's own branch jumps here ; 0x456a41-0x456a4a
    {
        u8[u32[building_slot] + index + 0x19] = trunc8(share) ; 0x456a4c-0x456a4e
        InvalidateRect 0x465929(u32[0x57eb20 + index * 4] bar control handle, 0, 0)     # repaint the bar ; 0x456a52-0x456a5d
    }
    next: index = index + 1                                  ; 0x456a62
}
BarOutputsOfBuilding 0x429d62(u32[0x47fa78] local player record, u32[0x57eb3c] territory record of that building, u32[0x57eb38] square of that building, 0x57eb0c outputs of bars 0 to 4, 0) ; 0x456a68-0x456a81
index = 0                                                    ; 0x456a86
while index < 5 (signed)     # tested at the end of each pass; the first test would always pass ; 0x456a9c-0x456a9f
{
    if sx8(i8[u32[building_slot] + index + 0x19]) != shares_now[index]     # the share changed ; 0x456a88-0x456a93
    {
        BuildingProductionDialogBarReadoutSet 0x456810(index)     # shows the bar's output and, for bar 0, the turns left ; 0x456a95-0x456a96
    }
    index = index + 1                                        ; 0x456a9b
}
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x456aa1-0x456aa7
```
