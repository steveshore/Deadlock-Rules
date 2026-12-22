# 0x412555 ComputerPlayerMinisterGrantsAndRequestsSum
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412555 |
| Name | ComputerPlayerMinisterGrantsAndRequestsSum |
| Range | 0x412555-0x4125bb 102 sha256:ec219658db3222eacbc6bb8c63c09eb2779862b9bed98bc47ad03923a6049927 |
| System | 12 |
| File | 12_computer_players/0x412555_ComputerPlayerMinisterGrantsAndRequestsSum.md |
| Status | written |
| Build order | 0 |
| Tracker | 478 |
| Rules | F33.6 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); granted_totals:ptr@[ebp+0xc] (12 x 32-bit to fill); requested_totals:ptr@[ebp+0x10] (12 x 32-bit to fill) |
| Returns | none |
| Reads | 0x4ed566:player records + 0x5a minister slots (0x4ed50c + 0x25e x player + 0x56 x minister, address used as a number); slot + 0xe (i16 x 12 granted), + 0x26 (i16 x 12 requested) |
| Writes | granted_totals + 0 to + 0x2f (i32 x 12); requested_totals + 0 to + 0x2f (i32 x 12) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x412aa2 ComputerPlayerBudgetAllocate; 0x415a84 ComputerPlayerBlackMarketNeedsSet |
| Data | none |
| Tests | T3-0x412555-01 |

## What it does

Clears both 12-amount buffers, then adds up over the player's six minister slots the granted 16-bit values (+ 0xe) into the first and the requested 16-bit values (+ 0x26) into the second: the eleven resources and, as amount 11, energy upkeep.

## How it is used

The allocator 0x412aa2 (twice, into its own buffers) and the black-market trading 0x415a84 (into 0x4b53e4 and 0x4b5414).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi       ; 0x412555-0x41255a
ptr requested_totals = argument 3     # 12 32-bit amounts        ; 0x41255b
ptr granted_totals = argument 2     # 12 32-bit amounts          ; 0x41255e
call 0x45f34c(granted_totals, 0, 0x30)     # memset             ; 0x412561-0x41256b
call 0x45f34c(requested_totals, 0, 0x30)     # memset           ; 0x41256e-0x412578
i32 minister = 0     # local_0x4                                 ; 0x41257b-0x41257d
while minister < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412580
    ptr slot = 0x4ed566 + argument 1 * 0x25e + minister * 0x56     # 0x4ed566 player records + 0x5a minister slots; signed multiplies, lower 32 bits kept ; 0x412580-0x41258d
    i32 amount = 0                                               ; 0x412593
    while amount < 12 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412595
        i32[granted_totals + amount * 4] = i32[granted_totals + amount * 4] + sx16(i16[slot + 0xe + amount * 2])     # granted 16-bit value ; 0x412595-0x41259a
        i32[requested_totals + amount * 4] = i32[requested_totals + amount * 4] + sx16(i16[slot + 0x26 + amount * 2])     # requested 16-bit value ; 0x41259d-0x4125a2
        amount = amount + 1                                      ; 0x4125a5
    end     # loop test amount < 12 (signed)                     ; 0x4125a6-0x4125a9
    minister = minister + 1                                      ; 0x4125ab
end     # loop test minister < 6 (signed)                        ; 0x4125ae-0x4125b2
frame pop esi; pop ebx; pop ecx; pop ebp; ret 0xc                ; 0x4125b4-0x4125b8
```
