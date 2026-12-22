# 0x4273be SkirineenTechnologyOffersChooseForTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4273be |
| Name | SkirineenTechnologyOffersChooseForTurn |
| Range | 0x4273be-0x4274fb 317 sha256:33131e70c4f271b2f75fd1f0c4d14b3a6572f20e56bbc1ea6160c9a589ccbe58 |
| System | 10 |
| File | 10_missions_events/0x4273be_SkirineenTechnologyOffersChooseForTurn.md |
| Status | written |
| Build order | 1 |
| Tracker | 878 |
| Rules | Formulas 14 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x47fa78:ptr local player record, + 0 (u8 player number); 0x47823c:u32 turn the offer list was last drawn; 0x4ed500:u32 turn number; 0x4bf85c:u32 offer count; 0x498be4:technology table (40-byte records, technology t at 0x498be4 + 40 x t; the address is used as a number): + 0 (i16 known-by bits, bit p = player p), + 0x1c (i16 level), + 0x1e (i16 research cost) |
| Writes | 0x47823c:u32 turn the offer list was last drawn (set to the turn number); 0x4bf85c:u32 offer count (0 to 16); 0x4bf7dc:u32 offered technology number (8-byte entries, entry i at 0x4bf7dc + 8 x i, 16 entries); 0x4bf7e0:u32 price shown for the offer (entry i at 0x4bf7e0 + 8 x i) |
| Random | first generator x1 @0x427412 loop |
| Calls | 0x440696 FirstGeneratorNext |
| Called by | 0x42777d SkirineenTechnologyDialogInitialize |
| Data | technologies.csv |
| Tests |  |

## What it does

Draws the Skirineen technology offer list once per turn (spec Formulas 14 .425031): when 0x47823c differs from the turn number, it sets 0x47823c to the turn, empties the list and goes through technologies 1 to 35 in order; each one the local player does not know uses one draw of the first generator and is offered when the draw's low 2 bits are 0 (1 in 4) and its level allows it this turn (level 1 before turn 40, 2 from turn 10, 3 from turn 20, 4 from turn 40, 5 and 6 from turn 60; 0 and 7 and above never). An offer stores the technology and the shown price 4 x research cost + 250; the walk stops once 16 are offered.

## How it is used

Called by the Skirineen technology dialog set-up 0x42777d, so the draws happen only when the local player opens that dialog, the first time in each turn. Draw order (this routine's own draws; it calls no other drawing routine): one first-generator draw per technology not known, in technology order from 1, made before the level test, until 35 is passed or the 16th offer is stored.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x4273be-0x4273c3
ptr player = u32[0x47fa78] local_player_record              ; 0x4273c4
u32 player_bit = 1 << u8[player + 0]     # bit of the player number (shift count taken mod 32) ; 0x4273c9-0x4273d0
if u32[0x47823c] list_turn == u32[0x4ed500] turn_number, go to done     # the list is already drawn this turn ; 0x4273d2-0x4273dd
u32[0x47823c] = u32[0x4ed500]                                ; 0x4273e3-0x4273e8
u32[0x4bf85c] offer_count = 0                                ; 0x4273ed-0x4273ef
i32 technology = 1                                           ; 0x4273f4
while technology < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4274ec-0x4274f0
{
    ptr record = 0x498be4 + technology * 40     # technology table, 40-byte records ; 0x4273f9-0x427401
    if (sx16(i16[record + 0]) & player_bit) == 0     # known-by bits: not known ; 0x427407-0x42740c
    {
        i32 draw = FirstGeneratorNext 0x440696()             ; 0x427412
        if (draw & 3) == 0     # low 2 bits of the draw: 1 in 4 ; 0x427417-0x427419
        {
            i32 allowed = 0                                  ; 0x42741f
            i32 level = sx16(i16[record + 0x1c])     # technology level ; 0x427421
            if level > 6 (unsigned), go to decided     # also every negative level: not offered ; 0x427425-0x427428
            switch on level through jump table 0x427435     # cases from d.sh func; case 0 jumps straight to decided (not offered) ; 0x42742e
                case 1: allowed = 1 if u32[0x4ed500] < 40 (signed), else 0     # level 1: before turn 40 ; 0x427451-0x427461
                go to decided                                ; 0x427463
                case 2: allowed = 1 if u32[0x4ed500] >= 10 (signed), else 0     # level 2: from turn 10 ; 0x427465-0x427475
                go to decided                                ; 0x427477
                case 3: allowed = 1 if u32[0x4ed500] >= 20 (signed), else 0     # level 3: from turn 20 ; 0x427479-0x427489
                go to decided                                ; 0x42748b
                case 4: allowed = 1 if u32[0x4ed500] >= 40 (signed), else 0     # level 4: from turn 40 ; 0x42748d-0x42749d
                go to decided                                ; 0x42749f
                case 5, 6: allowed = 1 if u32[0x4ed500] >= 60 (signed), else 0     # levels 5 and 6: from turn 60 ; 0x4274a1-0x4274b1
            end
            # table 0x427435, 28 bytes (jump, 7 entries)
            decided: if allowed != 0                         ; 0x4274b3-0x4274b5
            {
                u32[0x4bf7dc + u32[0x4bf85c] * 8] offer_technology = technology ; 0x4274b7-0x4274bc
                u32[0x4bf7e0 + u32[0x4bf85c] * 8] offer_price = sx16(i16[record + 0x1e]) * 4 + 250     # research cost x 4 + 250 ; 0x4274c3-0x4274d5
                u32[0x4bf85c] = u32[0x4bf85c] + 1            ; 0x4274dc
                if u32[0x4bf85c] >= 16 (signed), go to done     # the list is full ; 0x4274e2-0x4274ea
            }
        }
    }
    technology = technology + 1                              ; 0x4274ec
}
done: frame pop edi; pop esi; pop ebx; pop ebp; ret     # eax is left as the last step left it ; 0x4274f6-0x4274fa
```
