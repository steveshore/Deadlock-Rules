# 0x41242e ComputerPlayerBudgetCoversCostCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41242e |
| Name | ComputerPlayerBudgetCoversCostCheck |
| Range | 0x41242e-0x4124cc 158 sha256:c05e29e533eff2d2707a3755266c51593d79f5a23cbea3a26e412d44ed55a6f8 |
| System | 12 |
| File | 12_computer_players/0x41242e_ComputerPlayerBudgetCoversCostCheck.md |
| Status | written |
| Build order | 0 |
| Tracker | 476 |
| Rules | F33.8; F33.15 (.319346) |
| Arguments | stdcall ret 0x14; player:ptr@[ebp+8] (player record); slot:ptr@[ebp+0xc] (minister slot, or 0); territory:ptr@[ebp+0x10] (not read); cost:ptr@[ebp+0x14] (price record from 0x4295cd or 0x429547: + 4 + 4 x r amount of resource r, + 0x30 technology needed); upkeep:i32@[ebp+0x18] (energy upkeep, building table byte + 0xc, or 0 for a unit) |
| Returns | i32@eax 0 when affordable; 0x1000 when the technology is not known; 1 << r for the first resource r (0 to 10) that is short; 0x800 when the slot's power share is below the upkeep |
| Reads | player + 0x0 (u8 player number); 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records); 0x4b51c4:i32 shared budget pool, 11 amounts; slot + 0xe (i16 x 11 granted amounts), + 0x3e (i16 power share); player + 0xc (i32 x 11, only when slot is 0: treasury, then 40 bytes the save layout calls unused); cost + 0x4 (i32 x 11), + 0x30 (i32 technology needed) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x413583 ComputerPlayerMinisterBuildingSiteFind; 0x41a430 WarMinisterUnitsQueueInBuildings |
| Data | none |
| Tests |  |

## What it does

Checks whether a minister can pay a building or unit: first the technology (cost + 0x30, when not 0) must be known by the player, else 0x1000; then for each resource 0 to 10 the slot's grant plus the shared pool must reach the cost (with no slot, the player record's numbers from + 0xc instead), else 1 << that resource; last the slot's power share (+ 0x3e) must reach the upkeep, else 0x800; otherwise 0.

## How it is used

The site finder 0x413583 (F33.8 .300247) and War's unit orders 0x41a430 (.319346); the unit orders test the 0x1000 bit (ah & 0xf0) apart from the others. Every call passes a minister's slot (0x413583 from 0x41372f, which reads slot + 0x44 first, and from 0x413bae with player + 0x5a; 0x41a430 with War's slot), so the branch for slot 0 (the player record's amounts, and the power-share read at address 0x3e) is never taken.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi       ; 0x41242e-0x412433
ptr cost = argument 4     # price record: + 4 + 4 x r amount of resource r (r 0 to 10), + 0x30 technology needed ; 0x412434
ptr slot = argument 2     # minister slot, or 0                  ; 0x412437
ptr player = argument 1     # player record                      ; 0x41243a
i32 result_none = 0     # local at [ebp-4]                       ; 0x41243d-0x41243f
i32 player_bit = 1 << u8[player + 0x0]     # player number      ; 0x412442-0x41244b
i32 technology = i32[cost + 0x30]                                ; 0x41244d
if technology != 0                                               ; 0x412450-0x412452
    if (sx16(i16[0x498be4 + technology * 40]) & player_bit) == 0     # 0x498be4 technology table, 40-byte records: + 0 known-by-player bits ; 0x412454-0x412461
        return 0x1000     # the technology is not known          ; 0x412463-0x412468
    end
end
if slot != 0                                                     ; 0x41246a-0x41246c
    i32 resource = 0                                             ; 0x41246e
    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412470
        if sx16(i16[slot + 0xe + resource * 2]) + i32[0x4b51c4 + resource * 4] < i32[cost + 0x4 + resource * 4] (signed)     # slot grant + 0x4b51c4 shared pool below the cost ; 0x412470-0x412480
            return 1 << resource                                 ; 0x412482-0x41248b
        end
        resource = resource + 1                                  ; 0x41248d
    end     # loop test resource < 11 (signed)                   ; 0x41248e-0x412491
    jump past the else branch to the upkeep check                ; 0x412493
else
    resource = 0                                                 ; 0x412495
    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412497
        if i32[player + 0xc + resource * 4] < i32[cost + 0x4 + resource * 4] (signed)     # player + 0xc treasury, then the 40 bytes the save layout calls unused ; 0x412497-0x41249f
            return 1 << resource                                 ; 0x4124a1-0x4124aa
        end
        resource = resource + 1                                  ; 0x4124ac
    end     # loop test resource < 11 (signed)                   ; 0x4124ad-0x4124b0
end
if sx16(i16[slot + 0x3e]) < argument 5 (signed)     # slot power share below the energy upkeep; with slot 0 this reads address 0x3e ; 0x4124b2-0x4124b9
    return 0x800                                                 ; 0x4124bb-0x4124c0
end
return result_none     # 0: affordable                           ; 0x4124c2
frame pop esi; pop ebx; pop ecx; pop ebp; ret 0x14     # the returns above all jump here ; 0x4124c5-0x4124c9
```
