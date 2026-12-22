# 0x448560 SkirineenScandalRoll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448560 |
| Name | SkirineenScandalRoll |
| Range | 0x448560-0x448774 532 sha256:877fb38abc887728356d01fd3928699ff079710d80676290c64461ad55532f44 |
| System | 10 |
| File | 10_missions_events/0x448560_SkirineenScandalRoll.md |
| Status | written |
| Build order | 8 |
| Tracker | 1604 |
| Rules | Formulas 14 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x574c5c:deal log (7 rows of 25 entries of 8 bytes; entry at 0x574c5c + 200 x colony + 8 x entry; the address is used as a number): + 0 (u16 player number, 0xffff free), + 2 (i16 territory number), + 4 (i16 kind of deal), + 6 (i16 credits, never written, 0); 0x4808b4:i16 base scandal chance % by kind of deal (4 bytes a kind); 0x4808b6:i16 severity by kind of deal; 0x4b8876:i16 race table row 45, scandal chance % by race (working table 0x4b8600 + 14 x 45); 0x4808c4:i16 morale lost here by severity (6 bytes a row, severity 0 to 4); 0x4808c6:i16 morale lost in each other territory of the colony by severity (0 = none); 0x4808c8:i16 riot chance % by severity; 0x47fb68:i16 territory count; 0x4ed50c:player records of 0x25e bytes (the address is used as a number): + 2 (i8 race), + 0xa (i8 scandal count, never written, 0); 0x4f241e:territory records of 0x6ce bytes (the address is used as a number): + 0x20 (i8 owner), + 0x27 (i8 morale), + 0x30 (i16 population) |
| Writes | territory + 0x27 (u8 morale) of the deal's territory (held at 0 or more) and of each other territory of the colony (no floor); through 0x437021 (messages 70 and 62), 0x440045 (population, building labor), 0x4281d3 (workers) and 0x448525 (the deal log cleared) |
| Random | second generator xN @0x44860c,0x448677,0x4486bd,0x4486d4,0x448728 loop |
| Calls | 0x440678 RandomBelowLimit; 0x437021 EventMessagePost; 0x440045 RiotEffectsOnTerritory; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x448525 SkirineenDealLogClear |
| Called by | 0x448774 RandomEventTurnStep |
| Data | events.json#tables.scandal_deals; events.json#tables.scandal_severity; races.csv |
| Tests | T3-0x448560-01 |

## What it does

Rolls the Skirineen scandals of last turn's logged deals (spec Formulas 14 .59302, .59443, .541747), then clears the log (0x448525). For each used entry of colony rows 0 to 6, entries 0 to 24, whose territory number is 1 to the territory count: chance = base % of the kind x the race's factor % / 100 (signed, rounds toward zero) + credits 16-bit value / 20 (always 0); on a draw below 100 under the chance, severity = the lower of 4 and (player + 0xa, always 0) + the kind's severity; the territory loses (draw below a) + a morale, 8-bit and wrapping, then held at 0 or more, and the colony gets message 70; a draw below 100 under the riot chance kills (draw below population + 3) / 4 colonists (unsigned shift), with message 62 to the territory's owner and the riot damage 0x440045; when b is not 0 each other territory of the colony (records 0 to the territory count) loses (draw below b) + b morale, 8-bit, no floor, and gets its workers reassigned (0x4281d3); last the scandal territory's workers are reassigned.

## How it is used

Draw order, per used entry with a valid territory, in log order: 'Scandal' below 100 (0x44860c); on a scandal 'Scandal2' below a (0x448677), then message 70 (0x437021), 'Scandal3' below 100 (0x4486bd); on a riot 'Scandal4' below population + 3 (0x4486d4), message 62, then the draws of RiotEffectsOnTerritory 0x440045 ('DoRiot' below 100 for each square that holds a building); then, when b is not 0, 'Scandal5' below b (0x448728) for each other territory of the colony in record order. TerritoryWorkersAssignAutomatically 0x4281d3 and SkirineenDealLogClear 0x448525 draw nothing; the message post 0x437021 runs a computer player's reaction on the host through the handler table 0x470b24 (an indirect call): messages 70 and 62 have no case there, and each message 61 that 0x440045 posts for a building (0x4400fc) gives the draws of PsychoPsusieMessageReaction 0x415138 (first generator, 0x415369 and, when that roll passes and the race has clips of the kind, 0x4153a3), between that routine's 'DoRiot' draws. Runs first in the event step 0x448774, every turn, in the tutorial and with Random Events off too.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi     # 0x28 bytes of locals ; 0x448560-0x448568
i32 colony = 0     # row of the deal log, 0 to 6                 ; 0x448569-0x44856b
while colony < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44875b-0x448762
{
    i32 entry_index = 0     # 0 to 24                            ; 0x44856e-0x448570
    while entry_index < 25 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44874e-0x448755
    {
        ptr entry = 0x574c5c + colony * 200 + entry_index * 8     # 0x574c5c deal log: 7 rows of 25 entries of 8 bytes ; 0x448573-0x448582
        if u16[entry + 0] != 0xffff     # + 0 player number; 0xffff = free entry ; 0x448588-0x44858c
        {
            ptr player = 0x4ed50c + sx16(i16[entry + 0]) * 0x25e     # player record of the logged colony ; 0x448592-0x4485a1
            i32 kind = sx16(i16[entry + 4])     # kind of deal: 0 information, 1 resources, 2 technology, 3 units ; 0x4485a4
            i32 base_chance = sx16(i16[0x4808b4 + kind * 4])     # scandal deal table: base chance % 15, 30, 40, 50 ; 0x4485a8
            i32 race_factor = sx16(i16[0x4b8876 + sx8(i8[player + 2]) * 2])     # race table row 45, scandal chance % by race (Human 150, others 100) ; 0x4485b0-0x4485b7
            i32 chance = (base_chance * race_factor) / 100     # signed product, lower 32 bits kept; signed division, rounds toward zero, quotient kept ; 0x4485bf-0x4485c9
            chance = chance + sx16(i16[entry + 6]) / 20     # + 6 credits 16-bit value: never written by the logger 0x448491, so 0 after the clear 0x448525; signed division, rounds toward zero ; 0x4485cb-0x4485d7
            if sx16(i16[entry + 2]) > 0 (signed) and sx16(i16[entry + 2]) <= sx16(i16[0x47fb68]) (signed)     # + 2 territory number, 1 to the territory count ; 0x4485d9-0x4485ef
            {
                ptr territory = 0x4f241e + sx16(i16[entry + 2]) * 0x6ce     # territory record of the deal ; 0x4485f5-0x4485ff
                if RandomBelowLimit 0x440678(100, "Scandal") < chance (unsigned)     # 0 to 99 ; 0x448605-0x448613
                {
                    i32 severity_sum = sx8(i8[player + 0xa]) + sx16(i16[0x4808b6 + kind * 4])     # player + 0xa (never written, 0) + the deal's severity 1 or 2 ; 0x448619-0x44862e
                    i32 severity_cap = 4                                         ; 0x448631
                    i32 severity = severity_sum     # the lower of the sum and 4 (signed compare) ; 0x448638-0x448648
                    if severity_cap < severity_sum (signed), severity = severity_cap     # read through a pointer to the chosen local ; 0x44863b-0x448643
                    i32 morale_loss_here = sx16(i16[0x4808c4 + severity * 6])     # severity table: first 16-bit value ; 0x44864a-0x44864d
                    i32 morale_loss_elsewhere = sx16(i16[0x4808c6 + severity * 6])     # middle 16-bit value, 0 = none ; 0x448655-0x448660
                    i32 riot_chance = sx16(i16[0x4808c8 + severity * 6])     # third 16-bit value, riot chance % ; 0x448663-0x44866e
                    i32 cut = RandomBelowLimit 0x440678(morale_loss_here, "Scandal2")     ; 0x448671-0x448677
                    u8[territory + 0x27] = trunc8(u8[territory + 0x27] - trunc8(cut + morale_loss_here))     # morale; the sum and the subtraction are 8-bit and wrap ; 0x44867c-0x448680
                    i32 morale = sx8(i8[territory + 0x27])                       ; 0x448683-0x448687
                    i32 zero = 0                                                 ; 0x44868a-0x44868c
                    i32 kept = morale     # the higher of 0 and the morale (signed compare) ; 0x44868f-0x44869f
                    if zero > morale (signed), kept = zero     # read through a pointer to the chosen local ; 0x448692-0x44869a
                    u8[territory + 0x27] = trunc8(kept)     # morale held at 0 or more ; 0x4486a1
                    EventMessagePost 0x437021(sx16(i16[entry + 0]), 70, territory, 0, 0, 0)     # post message 70 to the logged colony ; 0x4486a4-0x4486b1
                    if RandomBelowLimit 0x440678(100, "Scandal3") < riot_chance (unsigned)     # a riot ; 0x4486b6-0x4486c5
                    {
                        u32 killed = RandomBelowLimit 0x440678(sx16(i16[territory + 0x30]) + 3, "Scandal4") >> 2     # population + 3; the shift is unsigned, rounds down ; 0x4486c7-0x4486db
                        EventMessagePost 0x437021(sx8(i8[territory + 0x20]), 62, territory, killed, 0, 0)     # post message 62 to the territory's owner ; 0x4486de-0x4486eb
                        RiotEffectsOnTerritory 0x440045(territory, killed)     # colonists die, buildings may be damaged ; 0x4486f0-0x4486f2
                    }
                    if morale_loss_elsewhere != 0                                ; 0x4486f7-0x4486fb
                    {
                        i32 other_index = 0                                      ; 0x4486fd-0x4486ff
                        while sx16(i16[0x47fb68]) >= other_index (signed)     # territory records 0 to the territory count; tested before each pass ; 0x448702, 0x44873c-0x448746
                        {
                            ptr other = 0x4f241e + other_index * 0x6ce           ; 0x448704-0x44870b
                            if other != territory and sx8(i8[other + 0x20]) == sx16(i16[entry + 0])     # another territory of the logged colony ; 0x448711-0x44871e
                            {
                                i32 other_cut = RandomBelowLimit 0x440678(morale_loss_elsewhere, "Scandal5") ; 0x448720-0x448728
                                u8[other + 0x27] = trunc8(u8[other + 0x27] - trunc8(other_cut + morale_loss_elsewhere))     # morale; 8-bit, wraps, no floor ; 0x44872d-0x448730
                                TerritoryWorkersAssignAutomatically 0x4281d3(other)     ; 0x448733-0x448734
                            }
                            other_index = other_index + 1                        ; 0x448739
                        }
                    }
                    TerritoryWorkersAssignAutomatically 0x4281d3(territory)     ; 0x448748-0x448749
                }
            }
        }
        entry_index = entry_index + 1                                    ; 0x44874e
    }
    colony = colony + 1                                                  ; 0x44875b
}
SkirineenDealLogClear 0x448525()                                         ; 0x448768
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     # eax is left as the last step left it ; 0x44876d-0x448773
```
