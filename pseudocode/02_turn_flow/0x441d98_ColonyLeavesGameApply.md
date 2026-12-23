# 0x441d98 ColonyLeavesGameApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441d98 |
| Name | ColonyLeavesGameApply |
| Range | 0x441d98-0x441f8e 502 sha256:51e922486cd934b0505842b6f92029755d492daaf188c0ff28bdccccb92f7b82 |
| System | 2 |
| File | 02_turn_flow/0x441d98_ColonyLeavesGameApply.md |
| Status | written |
| Build order | 22 |
| Tracker | 1402 |
| Rules | T7; Assets: Videos + T8 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number of the leaving colony, 0 to 6) |
| Returns | none (eax as 0x4253ce leaves it) |
| Reads | 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c; 0 = out of the game, 3 or more computer); 0x4ed50e:i8 player records + 2 race; 0x4ed50c:player records of 0x25e bytes (the address is used as a number, for the record passed to 0x428caa); 0x56545e:unit records, 560 of 0x5c bytes (the address is used as a number); 0x565464:u8 unit records + 6 unit type (0 = record free); 0x565466:i8 unit records + 8 owner; 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, records 0 to the territory count (the address is used as a number); 0x4f243e:i8 territory records + 0x20 owner; 0x4f2572:u32 territory records + 0x154 + 32 x square, building anchored on square 0 to 35 (0 for none); 0x47fab0:u32 connection kind (-1 no network); 0x4dd920:u32 local player; 0x57e850:u32 game won flag; 0x4a1700:ptr text 'The %s colony has given up all claims to the planet.  Their colonists have left.'; 0x4a1068:ptr race name strings (one 32-bit pointer per race); 0x47fcc0:advisor box record for situation 27, 26 bytes (+4 situation 27, +0x10 picture value 5, the rest 0); 0x47fa78:ptr local player record (+ 2 i8 race); 0x4a1704:ptr text 'Opponent Surrenders'; 0x4a1058:ptr text 'OK'; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | 0x4f244e:u16 territory records + 0x30 population (set to 0) of every territory record the colony owns; 0x4f243e:i8 territory records + 0x20 owner (set to -1) of the same; 0x4ed50d:i8 player records + 1 player type of the colony (set to 0); units, buildings, treasury and stockpiles through 0x4227fb and 0x428caa |
| Random | none |
| Calls | 0x4227fb UnitRemoveWithCargo; 0x428caa BuildingDemolishWithRefund; 0x446dd6 NetworkSessionDropPlayer; 0x461e8c; 0x465ab5; 0x4333a0 HumanPlayersCount; 0x446d6c NetworkPlayEndForLastHuman; 0x4253ce MapAreaLayOutAgainAndRedraw |
| Called by | 0x445511 ReceiveColonyLeavesGame; 0x44552e SendColonyLeavesGame |
| Data | strings.json#tables.string_pointers; dialogs.json |
| Tests |  |

## What it does

Removes a colony from the game (command 13, spec T7): when its player type is not 0 it removes each of its units with their cargo (0x4227fb), and for each territory record 0 to the territory count that it owns sets the population to 0 and the owner to -1, then demolishes every building on the 36 squares with the refund of G9 (0x428caa, to the leaving colony's player record and the territory's stockpile); a human or unclaimed colony of another machine in a network game is dropped from the network session (0x446dd6), and the player type becomes 0. Then, unless the game is won or the colony is the local player's, the local player gets the advisor box 'Opponent Surrenders' (dialog 10200, situation 27, spoken by the local player's own race) naming the race; when the colony was another machine's, the game is networked, exactly one human is left and the game is not won, the game plays on locally (0x446d6c); last, always, the map area is laid out again and redrawn (0x4253ce), which draws from the first generator when the settlement view is open and, in the isometric world view, when its sound tick draws for the music (0x432f5a, 0x44e7fa, 0x44f5a3: the next track, or the wait after one, 0x44f62f).

## How it is used

Called by the sender 0x44552e (after it broadcasts command 13) and by the receiver 0x445511 on the other machines, so each machine removes the colony itself; a second removal of the same colony finds player type 0 and only redraws the map.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x11c; push ebx; push esi; push edi ; 0x441d98-0x441da3
i32 player = argument 1     # the leaving colony's player number, 0 to 6 ; 0x441da4
if u8[0x4ed50d + player * 0x25e] != 0     # player records + 1 player type; 0 = already out of the game (imul by 0x12f, scaled by 2) ; 0x441da7-0x441db5
{
    # remove every unit of the colony
    i32 unit_number = 0                                          ; 0x441dbb
    while unit_number < 0x230 (signed)     # 560 unit records; tested at the end of each pass; the first pass always runs ; 0x441de9-0x441def
    {
        if u8[0x565464 + unit_number * 0x5c] != 0     # unit records + 6 unit type, 0 = record free (imul by 0x17, scaled by 4) ; 0x441dbd-0x441dc8
        {
            if player == sx8(i8[0x565466 + unit_number * 0x5c])     # unit records + 8 owner ; 0x441dca-0x441dd7
                UnitRemoveWithCargo 0x4227fb(0x56545e + unit_number * 0x5c)     # the unit record ; 0x441dd9-0x441de3
        }
        unit_number = unit_number + 1                            ; 0x441de8
    }
    # free every territory of the colony: records 0 to the territory count, both included
    i32 territory_number = 0                                     ; 0x441df1
    while territory_number <= sx16(i16[0x47fb68]) (signed)     # territory count; tested before the first pass ; 0x441df3, 0x441e68-0x441e71
    {
        if player == sx8(i8[0x4f243e + territory_number * 0x6ce])     # territory records + 0x20 owner (imul by 0x367, scaled by 2) ; 0x441df5-0x441e05
        {
            u16[0x4f244e + territory_number * 0x6ce] = 0     # territory records + 0x30 population ; 0x441e07-0x441e0d
            u8[0x4f243e + territory_number * 0x6ce] = 0xff     # owner -1: neutral ; 0x441e17-0x441e1d
            i32 square = 0                                           ; 0x441e25
            while square < 0x24 (signed)     # squares 0 to 35; tested at the end of each pass; the first pass always runs ; 0x441e62-0x441e65
            {
                if u32[0x4f2572 + territory_number * 0x6ce + square * 32] != 0     # territory records + 0x154 + 32 x square: a building is anchored on the square ; 0x441e27-0x441e3d
                    BuildingDemolishWithRefund 0x428caa(0x4ed50c + player * 0x25e, 0x4f241e + territory_number * 0x6ce, square, 0)     # player record of the leaving colony, territory record ; 0x441e3f-0x441e5c
                square = square + 1                                  ; 0x441e61
            }
        }
        territory_number = territory_number + 1                  ; 0x441e67
    }
    # a human (or unclaimed) colony of another machine in a network game is dropped from the network session
    if u32[0x47fab0] != -1     # connection kind                 ; 0x441e73-0x441e7a
    {
        if sx8(i8[0x4ed50d + player * 0x25e]) < 3 (signed)     # player type 1, 2 or -1 ; 0x441e7c-0x441e8d
        {
            if player != u32[0x4dd920]     # not the local player   ; 0x441e8f-0x441e95
                NetworkSessionDropPlayer 0x446dd6(player, 0)     # drops the player from the network session; 0: not the local player leaving ; 0x441e97-0x441e9a
        }
    }
    u8[0x4ed50d + player * 0x25e] = 0     # player type 0: out of the game ; 0x441e9f-0x441ea5
    # tell the local player, unless the game is won or the colony is the local player's own
    if u32[0x57e850] == 0 and player != u32[0x4dd920]     # game won flag; local player ; 0x441ead-0x441ec0
    {
        # text: a 256-byte buffer at local_0x100; box: a 26-byte advisor box record at local_0x11c
        i32 race = sx8(i8[0x4ed50e + player * 0x25e])     # player records + 2 race of the leaving colony ; 0x441ec6-0x441ecc
        call 0x461e8c(address of text, u32[0x4a1700], u32[0x4a1068 + race * 4])     # C runtime sprintf: 'The %s colony has given up all claims to the planet.  Their colonists have left.' with the race name; cdecl, add esp 0xc ; 0x441ed4-0x441eed
        copy 26 bytes from 0x47fcc0 to box     # default record: situation 27 at + 4, picture 16-bit value 5 at + 0x10; edi (player) kept by push and pop ; 0x441ef0-0x441f05
        u32[box + 0] = sx8(i8[u32[0x47fa78] + 2])     # speaker: the local player's race (local player record + 2) ; 0x441f06-0x441f0f
        u32[box + 8] = u32[0x4a1704]     # title 'Opponent Surrenders' ; 0x441f15-0x441f1a
        u32[box + 0xc] = address of text     # the text         ; 0x441f20-0x441f26
        u32[box + 0x16] = u32[0x4a1058]     # button 2 text "OK" ; 0x441f2c-0x441f31
        DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x27d8, u32[0x4dd8c4], 0x43694d, address of box)     # program handle, template 10200, main window, advisor box procedure; the result is not used ; 0x441f37-0x441f54
    }
    # one human left: play on without the network
    if player != u32[0x4dd920] and u32[0x47fab0] != -1     # local player; connection kind ; 0x441f59-0x441f68
    {
        if HumanPlayersCount 0x4333a0() == 1     # dec eax; jne      ; 0x441f6a-0x441f70
        {
            if u32[0x57e850] == 0     # game won flag              ; 0x441f72-0x441f79
                NetworkPlayEndForLastHuman 0x446d6c()                  ; 0x441f7b
        }
    }
}
MapAreaLayOutAgainAndRedraw 0x4253ce()     # lay out the map area again and draw it; reached also when the colony was already out ; 0x441f80
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x441f85-0x441f8b
```
