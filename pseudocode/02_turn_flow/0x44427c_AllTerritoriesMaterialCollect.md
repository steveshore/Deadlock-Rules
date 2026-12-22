# 0x44427c AllTerritoriesMaterialCollect
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44427c |
| Name | AllTerritoriesMaterialCollect |
| Range | 0x44427c-0x444316 154 sha256:c472d9fae117ee749cc2602801df8f06ca680229b693d7b320a2fe77b7d6c0a0 |
| System | 2 |
| File | 02_turn_flow/0x44427c_AllTerritoriesMaterialCollect.md |
| Status | written |
| Build order | 9 |
| Tracker | 1459;227 |
| Rules | F23.5 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number for the loop end); 0x4f2aec:territory record 1, the loop start (the address is used as a number); territory + 0x20 (i8 owner, -1 for none), + 0x3a + 4 x resource (i32 stock), + 0x670 + 4 x resource (i32 wanted level) |
| Writes | none (the supplier choices, stocks and treasuries are written by the callees 0x443f61 and 0x4440a0) |
| Random | none |
| Calls | 0x443f61 ShipmentSupplierChoicesClear; 0x4440a0 MaterialCollectByShipping |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | none |
| Tests |  |

## What it does

Automatic shipping L-6 (F23.5 .208341): for each resource 1 to 10 in turn it clears the supplier choices once (ShipmentSupplierChoicesClear 0x443f61), then runs rounds over territory records 1 through the territory count, in which each owned territory whose wanted level is above its stock ships in and pays for the smaller of 10 and the shortfall through MaterialCollectByShipping 0x4440a0 (move 1). A round is run again, without clearing the choices, while at least one territory got its whole batch (0x4440a0 did not return -1).

## How it is used

Called by the end-of-turn routine 0x4404a9 at 0x440577 (economy call 7, L-6); no random draws, here or in its callees.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx, esi, edi    ; 0x44427c-0x444284
i32 resource = 1                                                 ; 0x444285
# resources 1 to 10
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x444306-0x444309
    ShipmentSupplierChoicesClear 0x443f61()     # once per resource, before its first round ; 0x44428a
    # a round; it is repeated (jump back to round, 0x444303) while anything moved, without clearing the supplier choices again
    round: i32 moved = 0                                         ; 0x44428f
    ptr territory = 0x4f2aec     # territory record 1 (records 0x6ce bytes each from 0x4f241e) ; 0x444291
    while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # through the record of the last territory (territory count); the jump at 0x444296 enters at this test ; 0x444296, 0x4442ea-0x4442ff
        if sx8(i8[territory + 0x20]) != -1     # owned territory (inc gives 0 for owner -1) ; 0x444298-0x44429d
            if i32[territory + 0x670 + resource * 4] > i32[territory + 0x3a + resource * 4] (signed)     # wanted level above the stock ; 0x44429f-0x4442aa
                i32 missing = i32[territory + 0x670 + resource * 4] - i32[territory + 0x3a + resource * 4]     # local [ebp-4] ; 0x4442ac-0x4442b9
                i32 most = 10     # local [ebp-8]                ; 0x4442bc
                i32 amount = missing when most >= missing (signed), else most     # the smaller of the two, read through a pointer to the chosen local ; 0x4442c3-0x4442d0
                i32 fee = MaterialCollectByShipping 0x4440a0(territory, resource, amount, 1)     # ship and pay; the push of 1 is at 0x4442ac ; 0x4442d3-0x4442d7
                if fee != -1, moved = 1     # the whole amount was shipped (inc gives 0 for -1) ; 0x4442dc-0x4442df
            end
        end
        territory = territory + 0x6ce     # next territory record     ; 0x4442e4
    end
    if moved != 0, go to round                                   ; 0x444301-0x444303
    resource = resource + 1                                      ; 0x444305
end
frame pop edi, esi, ebx; pop ecx, ecx; pop ebp; ret              ; 0x44430f-0x444315
```
