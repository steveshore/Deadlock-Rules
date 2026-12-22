# 0x41885d GovernmentMinisterBarSharesWorkOutUnused
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41885d |
| Name | GovernmentMinisterBarSharesWorkOutUnused |
| Range | 0x41885d-0x4188f5 152 sha256:7f1a877529136f47c66c00a689880ea967440674f8bed5973e5e6f94c48daefd |
| System | 12 |
| File | 12_computer_players/0x41885d_GovernmentMinisterBarSharesWorkOutUnused.md |
| Status | written |
| Build order | 1 |
| Tracker | 586 |
| Rules | F33.11 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number; never read) |
| Returns | none (eax holds 0x4b4d60; the caller 0x418a41 does not read it) |
| Reads | 0x4b4d60:the colony's territory list ring, first entry (10-byte entries: + 0 territory pointer, + 4 next entry; filled by 0x412200; the address is used as a number, the start and end of the walk); entry + 0 (ptr territory), + 4 (ptr next entry); territory+0x154+32 x square:ptr building on each of the 36 squares (0 for none); building + 0xe (i8 owning minister number, 2 Government) |
| Writes | none (only its own stack: a 4-entry array of 32-bit bar shares at [ebp-0x18], cleared by 0x45f34c and never read) |
| Random | none |
| Calls | 0x412e57 ComputerPlayerBuildingBarIndexOfKind; 0x45f34c |
| Called by | 0x418a41 GovernmentMinisterFollowUp |
| Data | none |
| Tests |  |

## What it does

For every building of the colony's territories that belongs to the Government minister (+0xe = 2), works out a bar setting in a local 4-entry array: 100 for its construction bar (code 2), else 100 for its trade bar (code 14). The array is never read, sent or stored, so the routine has no effect (F33.11 .305243).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi ; 0x41885d-0x418865
# argument 1 (player number) is never read
ptr entry = 0x4b4d60     # first entry of the colony's territory list ring (10-byte entries: + 0 territory, + 4 next entry) ; 0x418866
while entry != 0x4b4d60     # tested at the end of each pass; the first pass always runs ; 0x4188e2-0x4188ea
    ptr territory = u32[entry + 0]                               ; 0x41886d-0x418872
    i32 square = 0                                               ; 0x418875
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4188d4-0x4188d7
        ptr building = u32[territory + 0x154 + square * 32]     # building on the square, 0 for none (shift by 5 wraps) ; 0x418877-0x41887f
        if building != 0 and sx8(i8[building + 0xe]) == 2     # owned by the Government minister (minister number 2) ; 0x418886-0x418891
            i32 trade_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 14)     # bar code 14 trade; -1 for none ; 0x418893-0x41889b
            i32 construction_bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, 2)     # bar code 2 construction; -1 for none ; 0x41889d-0x4188a5
            call 0x45f34c(address of bar_shares, 0, 16)     # C runtime memset: u32 bar_shares[4] at [ebp - 0x18] cleared; cdecl ; 0x4188a7-0x4188b4
            if construction_bar != -1                            ; 0x4188b7-0x4188ba
                u32[ebp - 0x18 + construction_bar * 4] = 100     # bar_shares[construction_bar]; index 4 would land on territory at [ebp - 8] ; 0x4188bc-0x4188c4
            else
                if trade_bar != -1, u32[ebp - 0x18 + trade_bar * 4] = 100     # bar_shares[trade_bar]; index 4 would land on territory at [ebp - 8] ; 0x4188c6-0x4188cb
            end
            # bar_shares is never read: nothing is sent or stored
        end
        square = square + 1                                      ; 0x4188d3
    end
    entry = u32[entry + 4]     # next entry                      ; 0x4188d9-0x4188df
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4     # eax holds 0x4b4d60; no caller reads it ; 0x4188ec-0x4188f2
```
