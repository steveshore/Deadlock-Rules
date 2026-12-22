# 0x451067 UnitExperienceGain
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x451067 |
| Name | UnitExperienceGain |
| Range | 0x451067-0x4510df 120 sha256:a71d8a8ff600236368227fa907b52c97ef4a7f21db9aa15039e9e0a62e61d136 |
| System | 8 |
| File | 08_units_movement/0x451067_UnitExperienceGain.md |
| Status | written |
| Build order | 7 |
| Tracker | 1798 |
| Rules | U9; F20.4 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (unit record) |
| Returns | none (eax is left as the last callee left it) |
| Reads | 0x4a72a4:text debug label 'Give Experience' (passed to 0x440678, never read); unit + 8 (i8 owner), + 0xb (name text), + 0x28 (i16 experience), + 0x2a (i16 rank) |
| Writes | unit + 0x28 (u16 experience), + 0x2a (u16 rank); messages 2 and 3 through 0x437021 |
| Random | second generator x1 @0x45107d |
| Calls | 0x440678 RandomBelowLimit; 0x4239d9 UnitRankFromExperience; 0x437021 EventMessagePost |
| Called by | 0x42c88a BattleTicksRunAndAfterEffectsApply; 0x451365 MissionPassResultsApply |
| Data | none |
| Tests | T3-0x451067-01 |

## What it does

Gives a unit experience (spec U9, F20.4): while its experience (+0x28) is below 500 (signed) it gains 30 + RandomBelowLimit(70), 30 to 99, 16-bit, so it ends at most 598. When the rank from the new experience (0x4239d9: below 100 0, 100 to 400 1, else 2) differs from + 0x2a, the rank is stored and the unit's colony gets message 2 (rank 1, veteran) or 3 (rank 2, elite) with the unit's name (0x437021).

## How it is used

One draw per call, of the second generator (0x440678 through 0x4636fc), made only when the experience is below 500; this covers the routine's own draw only (0x4239d9 draws none; 0x437021, posting the message, has its own file). Called for each surviving unit after a battle (0x42c88a) and for units acting on a mission in the second pass (0x451365).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x451067-0x45106a
ptr unit = argument 1                                            ; 0x45106b
if sx16(i16[unit + 0x28]) < 500 (signed)     # experience        ; 0x45106e-0x451074
    i32 gain = RandomBelowLimit 0x440678(70, 0x4a72a4)     # second generator, 0 to 69; the label 'Give Experience' is never read ; 0x451076-0x45107d
    gain = trunc16(gain + 30)                                    ; 0x451082
    u16[unit + 0x28] = trunc16(u16[unit + 0x28] + gain)     # experience, now at most 598 ; 0x451086
    i32 rank = call 0x4239d9(sx16(i16[unit + 0x28]))     # rank from experience: below 100 0, to 400 1, else 2 ; 0x45108a-0x45108f
    if rank != sx16(i16[unit + 0x2a])     # the rank changed     ; 0x451094-0x45109a
        u16[unit + 0x2a] = trunc16(rank)                         ; 0x45109c
        if rank == 1     # veteran; rank 0 and ranks above 2 post nothing ; 0x4510a0-0x4510a5
            EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 2, unit + 0xb, 0, 0, 0)     # message 2 to the unit's colony, with the unit's name ; 0x4510ac-0x4510bd
            return     # jumps to the frame exit                 ; 0x4510c2
        else if rank == 2     # elite                            ; 0x4510a7-0x4510a8
            EventMessagePost 0x437021(sx8(i8[unit + 0x8]), 3, unit + 0xb, 0, 0, 0)     # message 3 to the unit's colony, with the unit's name ; 0x4510c4-0x4510d5
        else
            return     # any other rank: jumps to the frame exit ; 0x4510aa
        end
    end
end
frame pop ebx; pop ebp; ret 4                                    ; 0x4510da-0x4510dc
```
