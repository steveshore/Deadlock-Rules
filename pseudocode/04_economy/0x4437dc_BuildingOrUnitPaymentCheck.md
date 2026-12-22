# 0x4437dc BuildingOrUnitPaymentCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4437dc |
| Name | BuildingOrUnitPaymentCheck |
| Range | 0x4437dc-0x443828 76 sha256:67c427f46073ec9a205e814ce613a53089bb5f98f335f0db45117b0c087745b2 |
| System | 4 |
| File | 04_economy/0x4437dc_BuildingOrUnitPaymentCheck.md |
| Status | written |
| Build order | 0 |
| Tracker | 1442 |
| Rules | F22.1; F23.5 |
| Arguments | stdcall ret 12; player:ptr@[ebp+8] (player record); territory:i32@[ebp+0xc] (not read); cost:ptr@[ebp+0x10] (cost record filled by 0x4295cd) |
| Returns | u32@eax 0 when payable; bit 0x1000 when the technology is not known, the value 1 (bit 0) when the credits are short (both can be set) |
| Reads | 0x498be4:i16 technology table known-by bits (table 0x498be4 + 0, 40-byte records), indexed by cost + 0x30; player + 0 (u8 player number), + 0xc (i32 treasury); cost + 4 (i32 credits), + 0x30 (i32 technology needed, 0 for none) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x411544 SenatorBobCityCenterUnaffordableOrRoomFoundCheck; 0x411849 WilliamTheCoolColonizersQueue; 0x443828 BuildingTypeInTerritoryPaymentCheck; 0x443aec BuildingOrUnitPay; 0x4479df BuildUnitDialogListFill |
| Data | technologies.csv |
| Tests | T3-0x4437dc-01 |

## What it does

Checks whether a colony can pay for a building or a unit, without taking anything (spec F22.1, B8). The result is a set of bits: 0x1000 when the cost record names a technology (cost + 0x30 not 0) whose known-by bits in the technology table do not hold the colony's bit (1 shifted left by the player number); 1 when the credit cost (cost + 4) is more than the colony's treasury (player + 0xc, signed compare). 0 means both checks pass. The territory argument is not read, and the materials are not checked here.

## How it is used

Called by the payment 0x443aec, which refuses on the value 1 (bit 0) or any bit of 0xf000 (test 0xf001, 0x443b04) and then takes the credits; by the Build Unit list 0x4479df, which hides a unit whose result has a bit of 0xf000; and by computer-player code: the can-build check 0x443828 (F33.15) and 0x411544, 0x411849 (F33.16).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx, ebx, esi, edi            ; 0x4437dc-0x4437e2
ptr cost = argument 3                                            ; 0x4437e3
ptr player = argument 1                                          ; 0x4437e6
u32 result = 0                                                   ; 0x4437e9
i32 total = 0                                                    ; 0x4437eb
u32 player_bit = 1 << u8[player + 0]     # player number; the shift count is taken mod 32 ; 0x4437ed-0x4437f6
i32 technology = i32[cost + 0x30]                                ; 0x4437f9
if technology != 0                                               ; 0x4437fc-0x4437fe
    if sx16(i16[0x498be4 + technology * 40]) & player_bit == 0     # known-by bits of the technology ; 0x443800-0x44380e
        result = result | 0x1000     # technology not known      ; 0x443810
    end
end
total = total + i32[cost + 4]     # the credit cost              ; 0x443815
if total > i32[player + 0xc] (signed)     # more than the treasury ; 0x443818-0x44381b
    result = result | 1                                          ; 0x44381d
end
return result                                                    ; 0x443825
frame pop edi, esi, ebx, ecx; pop ebp; ret 12     # returns result in eax ; 0x443820-0x443825
```
