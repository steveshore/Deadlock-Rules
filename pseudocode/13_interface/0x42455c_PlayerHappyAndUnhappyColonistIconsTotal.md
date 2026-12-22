# 0x42455c PlayerHappyAndUnhappyColonistIconsTotal
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42455c |
| Name | PlayerHappyAndUnhappyColonistIconsTotal |
| Range | 0x42455c-0x4245b5 89 sha256:5fe8995f3792ea0d8be86a8d1decef7e875e24dc5fabd93706d004c70f527a05 |
| System | 13 |
| File | 13_interface/0x42455c_PlayerHappyAndUnhappyColonistIconsTotal.md |
| Status | written |
| Build order | 1 |
| Tracker | 811 |
| Rules |  |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); happy_out:ptr@[ebp+0xc] (32-bit number that receives the happy total); unhappy_out:ptr@[ebp+0x10] (32-bit number that receives the unhappy total) |
| Returns | none (the totals go through happy_out and unhappy_out) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); territory +0x20:i8 owner |
| Writes | happy_out:i32 happy icons of all the territories of the player; unhappy_out:i32 unhappy icons |
| Random | none |
| Calls | 0x440114 HappyAndUnhappyColonistIcons |
| Called by | 0x4245b5 StatsBarMoraleDraw; 0x42545f BalloonHelpScreenPartTextAtPoint |
| Data | none |
| Tests |  |

## What it does

Adds up the happy and unhappy colonist icons (0x440114) of every territory the player owns, over territory numbers 0 to the territory count, and stores the two totals through its second and third arguments.

## How it is used

The stats bar's Morale part (0x4245b5) shows both totals of the local player; balloon help (0x42545f) only asks whether the unhappy total is 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi     # locals: happy ([ebp-4]), unhappy ([ebp-8]) ; 0x42455c-0x424564
i32 happy_total = 0                                          ; 0x424565
i32 unhappy_total = 0                                        ; 0x424567
i32 territory_number = 0                                     ; 0x424569
while territory_number <= sx16(i16[0x47fb68] territory_count) (signed)     # tested before each pass; the jump at 0x42456b enters the loop at this test ; 0x42456b, 0x424597-0x4245a0
    ptr territory = 0x4f241e + territory_number * 0x6ce      ; 0x42456d-0x424573
    if sx8(i8[territory + 0x20]) == argument 1     # the player is the owner ; 0x424579-0x424580
        HappyAndUnhappyColonistIcons 0x440114(territory, address of happy, address of unhappy)     # fills both locals ; 0x424582-0x42458b
        happy_total = happy_total + happy                    ; 0x424590
        unhappy_total = unhappy_total + unhappy              ; 0x424593
    end
    territory_number = territory_number + 1                  ; 0x424596
end
ptr happy_out = argument 2                                   ; 0x4245a2
i32[happy_out] = happy_total                                 ; 0x4245a5
ptr unhappy_out = argument 3                                 ; 0x4245a7
i32[unhappy_out] = unhappy_total                             ; 0x4245aa
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc     # the two pop ecx remove the locals ; 0x4245ac-0x4245b2
```
