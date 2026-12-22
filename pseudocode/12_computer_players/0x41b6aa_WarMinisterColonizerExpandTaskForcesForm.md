# 0x41b6aa WarMinisterColonizerExpandTaskForcesForm
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41b6aa |
| Name | WarMinisterColonizerExpandTaskForcesForm |
| Range | 0x41b6aa-0x41b773 201 sha256:a37233256c2d1656474397a26ffa6c60e232062391e4656f4f7d49f09bc7d823 |
| System | 12 |
| File | 12_computer_players/0x41b6aa_WarMinisterColonizerExpandTaskForcesForm.md |
| Status | written |
| Build order | 5 |
| Tracker | 624 |
| Rules | F33.10 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x4bb938:region records, 32 x 0x6a bytes (the address is used as a number): region + 0x2 (i16 region number), + 0x4 (i16 owner), + 0xa (i16 plains territories), + 0xc (u16 forest territories), + 0xe (u16 swamp territories), + 0x10 (u16 mountains territories), + 0x12 (i16 unowned land territories bordering the group); 0x4bc678:end of the region records (the address is used as a number, the loop end) |
| Writes | task_force + 0x4 (u32 purpose) of each new task force |
| Random | first generator xN @0x41b72a loop |
| Calls | 0x41cec4 ComputerTaskForceCreate; 0x440696 FirstGeneratorNext; 0x41b659 WarMinisterUnassignedUnitCountInRegion |
| Called by | 0x41b97b WarMinisterScore |
| Data | none |
| Tests |  |

## What it does

For each region record (connected group of land territories) the player owns, forms Expand task forces (0x41cec4: region, no enemy, no destination, kind 1, weight 100) while fewer than the group's unowned bordering land territories (+0x12) have been asked for in this call and the group has a colonizer in no task force (0x41b659 class 8) (spec F33.10 .314877). The fill 0x41c2f8 takes for each new one the colony's first colonizer in unit order that is in no task force or in a Reserve, from any group (no target territory, 0x41c2bc), so the group's count falls only when that colonizer stands in the group and was in no task force. Each new one gets a purpose: 2 farm for wood if the group has no forest territory, else 3 mine for iron if no mountains, else 4 Nuclear Plant if no swamp, else 1 farm for food if fewer than 3 plains, else a first-generator draw mod 5 (unsigned remainder, 0 to 4).

## How it is used

Draw order: one first-generator draw (0x41b72a) for each task force that reaches the random purpose, in region order; 0x41cec4 draws none of its own, nor do its callees 0x41bf98 and 0x41c2f8 (routines.tsv, Random none).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x41b6aa-0x41b6b0
i32 player = argument 1                                      ; 0x41b6b1
ptr region = 0x4bb938     # region records, 32 x 0x6a bytes  ; 0x41b6b4
while region < 0x4bc678 (unsigned)     # tested before each pass (the jump at 0x41b6b9 goes to the test) ; 0x41b6b9, 0x41b75f-0x41b765
    if player == sx16(i16[region + 0x4])     # region + 4: owner ; 0x41b6be-0x41b6c4
        i32 formed = 0     # task forces asked for in this region ; 0x41b6ca-0x41b6cc
        # the jump at 0x41b6cf goes to the test of the loop below
        while formed < sx16(i16[region + 0x12]) (signed) and WarMinisterUnassignedUnitCountInRegion 0x41b659(player, sx16(i16[region + 0x2]), 8) != 0     # region + 0x12: unowned land territories bordering the group; region + 2: region number; unit class 8 Colonizer; tested before each pass ; 0x41b6cf, 0x41b73e-0x41b756
            ptr task_force = ComputerTaskForceCreate 0x41cec4(player, sx16(i16[region + 0x2]), -1, 0, 1, 100)     # region, no enemy, no destination yet, kind 1 Expand, weight 100; 0 when none is formed ; 0x41b6d1-0x41b6e4
            if task_force != 0                               ; 0x41b6e6-0x41b6e8
                if u16[region + 0xc] == 0     # no forest territory in the group ; 0x41b6ea-0x41b6ef
                    u32[task_force + 0x4] = 2     # purpose: farm for wood ; 0x41b6f1-0x41b6f8
                else
                    if u16[region + 0x10] == 0     # no mountains territory ; 0x41b6fa-0x41b6ff
                        u32[task_force + 0x4] = 3     # purpose: mine for iron ; 0x41b701-0x41b708
                    else
                        if u16[region + 0xe] == 0     # no swamp territory ; 0x41b70a-0x41b70f
                            u32[task_force + 0x4] = 4     # purpose: Nuclear Plant for energy ; 0x41b711-0x41b718
                        else
                            if i16[region + 0xa] < 3 (signed)     # fewer than 3 plains territories ; 0x41b71a-0x41b71f
                                u32[task_force + 0x4] = 1     # purpose: farm for food ; 0x41b721-0x41b728
                            else
                                u32 draw = FirstGeneratorNext 0x440696()     # first generator ; 0x41b72a
                                u32[task_force + 0x4] = draw mod 5     # unsigned remainder: purpose 0 to 4 ; 0x41b72f-0x41b738
                            end
                        end
                    end
                end
            end
            formed = formed + 1     # counted also when no task force was formed ; 0x41b73b
        end
    end
    region = region + 0x6a                                   ; 0x41b75c
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4     ; 0x41b76b-0x41b770
```
