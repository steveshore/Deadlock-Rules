# 0x420567 ComputerPlayerSeenColonistStrengthsCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x420567 |
| Name | ComputerPlayerSeenColonistStrengthsCount |
| Range | 0x420567-0x4205fb 148 sha256:de61a5eb740f594757e38b881a0b4958762c45dfb0ea1feddb41bc9b4215c9f5 |
| System | 12 |
| File | 12_computer_players/0x420567_ComputerPlayerSeenColonistStrengthsCount.md |
| Status | written |
| Build order | 5 |
| Tracker | 720 |
| Rules | F33.15 (.344005) |
| Arguments | stdcall ret 4; viewer:i32@[ebp+8] (player number of the computer player whose view is counted, 0 to 6) |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number for the loop end); 0x4f2aec:territory record 1 (the address is used as a number for the loop start); territory+0x20:i8 owner (-1 none); territory+0x30:u16 colonists; territory+0x66:i8 seen level per player (7 bytes, 0 to 4); and the fields in Writes, which are added to |
| Writes | territory+0x60e:i32 the viewer's defense and colonist strength; territory+0x640:i32 other players' defense and colonist strength |
| Random | none |
| Calls | 0x440114 HappyAndUnhappyColonistIcons; 0x423a76 StrengthOfNewUnitOfType; 0x43f2bc WholeSquareRoot |
| Called by | 0x4206f5 ComputerPlayerTerritoryCountsUpdate |
| Data | none |
| Tests |  |

## What it does

The colonist strength step of the territory counts 0x4206f5 (spec .344005): each owned territory with colonists that the viewer has seen at level 3 or more adds h x (strength of a Militia, unit type 22, of its owner, 0x423a76) x whole square root of h (0x43f2bc: rounded down, except that 2 gives 2), with h its happy colonist icons (0x440114, icons of 100 colonists), to the viewer's defense and colonist strength when the viewer owns it, else to the other players'. Both products are signed with the lower 32 bits kept.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx, esi, edi     ; 0x420567-0x42056f
i32 viewer = argument 1     # player number of the computer player whose view is counted ; 0x420570
ptr territory = 0x4f2aec     # territory record 1 ; 0x420573
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count; tested before each pass ; 0x420578, 0x4205db-0x4205f0
{
    if sx8(i8[territory + 0x20]) == -1, go to next_territory     # no owner ; 0x42057a-0x42057f
    if u16[territory + 0x30] == 0, go to next_territory     # no colonists ; 0x420581-0x420586
    if sx8(i8[territory + 0x66 + viewer]) < 3 (signed), go to next_territory     # seen level of the viewer below 3 ; 0x420588-0x420590
    HappyAndUnhappyColonistIcons 0x440114(territory, address of i32 happy_icons, address of i32 unhappy_icons)     # icons of 100 colonists; unhappy_icons is not used ; 0x420592-0x42059b
    i32 militia_strength = StrengthOfNewUnitOfType 0x423a76(sx8(i8[territory + 0x20]), 22)     # a Militia (unit type 22) of the territory's owner ; 0x4205a0-0x4205ac
    i32 colonist_strength = militia_strength * happy_icons     # signed, lower 32 bits kept ; 0x4205ae
    colonist_strength = WholeSquareRoot 0x43f2bc(happy_icons) * colonist_strength     # signed, lower 32 bits kept ; 0x4205b2-0x4205bd
    if viewer == sx8(i8[territory + 0x20])                       ; 0x4205bf-0x4205c5
    {
        i32[territory + 0x60e] = i32[territory + 0x60e] + colonist_strength     # the viewer's defense and colonist strength ; 0x4205c7-0x4205cd
    }
    else
    {
        i32[territory + 0x640] = i32[territory + 0x640] + colonist_strength     # other players' defense and colonist strength ; 0x4205cf
    }
    next_territory: territory = territory + 0x6ce                                ; 0x4205d5
}
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x4205f2-0x4205f8
```
