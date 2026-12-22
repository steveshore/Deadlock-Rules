# 0x415084 ComputerPlayerSeaTransportResearchListOverride
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415084 |
| Name | ComputerPlayerSeaTransportResearchListOverride |
| Range | 0x415084-0x415137 179 sha256:368dd7f9b30369802936cd14608ab57c3ac3a44b5f8dead1a7b8bfcf30eaf66b |
| System | 12 |
| File | 12_computer_players/0x415084_ComputerPlayerSeaTransportResearchListOverride.md |
| Status | written |
| Build order | 0 |
| Tracker | 522 |
| Rules | F33.1 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | ptr@eax 0x470c00, the override research list (Shockwave Projector, Nuclear Fusion), when the player wants a Sea Transport and does not know Shockwave Projector; else 0 |
| Reads | 0x4b6904 task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x420 x p + 0x84 x i (the address is used as a number): record + 0x24 + 2 x slot (u16 slot value, 0xfffc (-4) asks for a Sea Transport), + 0x44 + 4 x slot (ptr unit in the slot, 0 none), 16 slots; unit + 0x7 (i8 unit class, 4 Sea Transport); 0x498cd4:i16 Shockwave Projector known-by bits (technology 6); 0x470c00:override research list (Shockwave Projector, Nuclear Fusion; the address is returned, not read) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | computer_players.json#tables.research_list_override; technologies.csv |
| Tests | T3-0x415084-01 |

## What it does

Looks through the player's 8 task forces, 16 slots each, for a slot whose 16-bit value is -4 (asks for a Sea Transport) or that holds a unit of class 4; when one is found and the player does not know Shockwave Projector it returns the list 0x470c00, else 0.

## How it is used

Each of the five turn routines stores a non-zero result at the player's research list pointer 0x4b5218 for the turn and puts the setup's list back at its end (F33.1 .291722).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x415084-0x41508a
i32 player = argument 1                                      ; 0x41508b
ptr records = 0x4b6904     # task-force records, 8 of 0x84 bytes per player, player p's at 0x420 x p ; 0x41508e
i32 wants_transport = 0                                      ; 0x415093-0x415095
i32 force = 0                                                ; 0x415098
while force < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x415107-0x41510a
{
    i32 slot = 0                                             ; 0x41509a
    while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4150fb-0x4150fe
    {
        if u16[records + player * 0x420 + 0x24 + force * 0x84 + slot * 2] == 0xfffc     # slot 16-bit value -4: the slot asks for a Sea Transport ; 0x41509c-0x4150b5
            or (u32[records + player * 0x420 + 0x44 + force * 0x84 + slot * 4] != 0     # a unit in the slot ; 0x4150b7-0x4150cf
                and sx8(i8[u32[records + player * 0x420 + 0x44 + force * 0x84 + slot * 4] + 0x7]) == 4)     # unit class 4, Sea Transport ; 0x4150d1-0x4150ef
        {
            wants_transport = 1                              ; 0x4150f1
            break     # out of the slot loop                  ; 0x4150f8
        }
        slot = slot + 1                                      ; 0x4150fa
    }
    if wants_transport != 0, break     # out of the task-force loop ; 0x415100-0x415104
    force = force + 1                                        ; 0x415106
}
if wants_transport != 0 and (1 << player) & sx16(i16[0x498cd4]) == 0, return 0x470c00     # Shockwave Projector (technology 6) not known: list Shockwave Projector, Nuclear Fusion ; 0x41510c-0x41512b
return 0                                                     ; 0x41512d
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4     ; 0x41512f-0x415134
```
