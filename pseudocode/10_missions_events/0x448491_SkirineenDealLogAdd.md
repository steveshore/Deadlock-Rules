# 0x448491 SkirineenDealLogAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448491 |
| Name | SkirineenDealLogAdd |
| Range | 0x448491-0x448525 148 sha256:21a8cb4adcc66642cbd3be8d58132e49618cdabf136d00b44bdf93af8e24435c |
| System | 10 |
| File | 10_missions_events/0x448491_SkirineenDealLogAdd.md |
| Status | written |
| Build order | 2 |
| Tracker | 1602 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 0x10; player:i32@[ebp+8] (player number 0 to 6, the row of the log); territory:i32@[ebp+0xc] (territory number); kind:i32@[ebp+0x10] (kind of deal: 0 information, 1 resources, 2 technology, 3 units); credits:i32@[ebp+0x14] (money of the deal, never read) |
| Returns | none (eax is left as the last step left it: the entry index, or what 0x430287 left; no caller reads it) |
| Reads | 0x574c5c:deal log (7 rows of 25 entries of 8 bytes, 0x578 bytes; entry e of player p at 0x574c5c + 200 x p + 8 x e; the address is used as a number): + 0 (u16 player number, 0xffff free), + 2 (i16 territory number), + 4 (i16 kind of deal) |
| Writes | 0x574c5c deal log entry of the player's row: + 0 (u16 player number), + 2 (u16 territory number), + 4 (u16 kind of deal) |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite |
| Called by | 0x426620 SkirineenResourceTradeApply; 0x4275ed SkirineenTechnologyPurchaseApply; 0x427fc0 SkirineenMercenaryPurchaseApply; 0x45dbb8 SkirineenInformationPurchaseApply |
| Data | events.json#tables.constants |
| Tests |  |

## What it does

Logs one Skirineen deal for the scandal roll (spec Formulas 14 .59302): when an entry of the player's row (25 entries of 8 bytes at 0x574c5c + 200 x player) already holds this territory (+ 2) and kind (+ 4), it does nothing; otherwise it fills the first free entry (+ 0 = 0xffff) with the player number, territory and kind, the low 16 bits of each. With no free entry it writes 'Not enough room to Log skirineen event.' to DEBUG.TXT (0x430287). The credits argument is never read.

## How it is used

Called with kind 0 by the information deal 0x45dbb8, 1 by the resource trade 0x426620, 2 by the technology purchase 0x4275ed and 3 by the mercenary purchase 0x427fc0; the log is rolled and cleared by 0x448560.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi           ; 0x448491-0x448495
i32 territory = argument 2                                   ; 0x448496
i32 player = argument 1                                      ; 0x448499
ptr log = 0x574c5c     # deal log: 7 rows (one per player) of 25 entries of 8 bytes; row = log + player x 200 ; 0x44849c
i32 entry = 0                                                ; 0x4484a1
while entry < 25 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4484c8-0x4484cc
{
    # an entry already holding this territory and kind (free entries included: they hold 0 and 0 after the clear 0x448525)
    if territory == sx16(i16[log + player * 200 + 2 + entry * 8]) ; 0x4484a3-0x4484b3
    {
        if sx16(i16[log + player * 200 + 4 + entry * 8]) == argument 3, go to done     # kind; already logged, eax = entry ; 0x4484b5-0x4484c6
    }
    entry = entry + 1                                        ; 0x4484c8
}
entry = 0                                                    ; 0x4484ce
while entry < 25 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44850f-0x448513
{
    if u16[log + player * 200 + entry * 8] == 0xffff     # a free entry ; 0x4484d0-0x4484de
    {
        u16[log + player * 200 + entry * 8] = trunc16(player) ; 0x4484e0-0x4484e9
        u16[log + player * 200 + 2 + entry * 8] = trunc16(territory) ; 0x4484ed-0x4484f7
        u16[log + player * 200 + 4 + entry * 8] = u16 argument 3     # kind ; 0x4484fb-0x448509
        go to done     # eax = entry                         ; 0x44850d
    }
    entry = entry + 1                                        ; 0x44850f
}
DebugLogMessageWrite 0x430287(0x4809ba "Not enough room to Log skirineen event.")     # DEBUG.TXT line; the row is full ; 0x448515-0x44851a
done: frame pop esi; pop ebx; pop ebp; ret 0x10     # argument 4 (credits) is never read ; 0x44851f-0x448522
```
