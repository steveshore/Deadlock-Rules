# 0x41bc04 ComputerTaskForceExpandForPurposeRequest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41bc04 |
| Name | ComputerTaskForceExpandForPurposeRequest |
| Range | 0x41bc04-0x41bccf 203 sha256:4e0a5d18287710339311ad23e500083fc7d094ec57ac8712567e30aa30b283af |
| System | 12 |
| File | 12_computer_players/0x41bc04_ComputerTaskForceExpandForPurposeRequest.md |
| Status | written |
| Build order | 5 |
| Tracker | 632 |
| Rules | F33.8; Appendix Save file layout |
| Arguments | stdcall ret 0x10; player:i32@[ebp+8] (player number); minister:i32@[ebp+0xc] (minister number whose weight the task force gets; every caller passes 1 War); purpose:i32@[ebp+0x10] (Expand purpose 0 to 5); value_to_beat:i32@[ebp+0x14] (the current site's value, or the opening script's lowest score) |
| Returns | i32@eax 1 when an Expand task force for the purpose already exists or one was formed; 0 when no target was found or no slot was free |
| Reads | 0x4b6904:u32 task-force records (0x4b6904 + 0x420 x player + 0x84 x slot, 8 per player) + 0x0 kind; 0x4b6908:u32 the same records + 0x4 purpose; 0x4ed512:i16 player records + 6 home territory (0x25e-byte records from 0x4ed50c); 0x4f29f6:i8 territory records + 0x5d8 region (0x6ce-byte records from 0x4f241e); 0x4ed567:i8 player records + 0x5a + 0x56 x minister + 1: the minister slot's weight |
| Writes | task_force + 0x4 (u32 purpose), + 0x18 (u32 value to beat) of the new task force |
| Random | none |
| Calls | 0x41df7a ComputerTaskForceExpandTargetFind; 0x41cec4 ComputerTaskForceCreate |
| Called by | 0x41372f ComputerPlayerMinisterBuildingPlace; 0x417800 ComputerPlayerOpeningScriptRun |
| Data | none |
| Tests |  |

## What it does

Makes sure the player has an Expand task force for the purpose (spec F33.8 .301634): if one of its 8 task forces is of kind 1 with that purpose it returns 1 at once. Else it looks for a target in the region of the colony's home territory (0x41df7a with value_to_beat); with one, it forms a kind 1 task force there through 0x41cec4 (region, no enemy, destination the target, the minister's weight), stores the purpose and value_to_beat in it, and returns 1 when it was formed.

## How it is used

Called by the building placement 0x41372f (housing when a site is poor or missing, and the resource purposes) with the current site's value, and by the opening script runner 0x417800 (operation 4, .366860), both with minister 1 War.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x41bc04-0x41bc0c
i32 purpose = argument 3     # Expand purpose 0 to 5         ; 0x41bc0d
i32 player = argument 1                                      ; 0x41bc10
ptr task_force = 0                                           ; 0x41bc13
i32 slot = 0                                                 ; 0x41bc15
while slot < 8 (signed)     # the player's 8 task-force slots; tested at the end of each pass; the first pass always runs ; 0x41bc52-0x41bc55
    # slot record = 0x4b6904 + player * 0x420 + slot * 0x84 (player * 0x84 * 8 + slot * 33 * 4)
    if u32[0x4b6904 + player * 0x420 + slot * 0x84] == 1     # kind 1 Expand ; 0x41bc17-0x41bc2f
        if purpose == u32[0x4b6908 + player * 0x420 + slot * 0x84]     # slot + 4: the task force's purpose ; 0x41bc31-0x41bc48
            return 1     # an Expand task force for this purpose already exists; jumps to the frame exit ; 0x41bc4a-0x41bc4f
        end
    end
    slot = slot + 1                                          ; 0x41bc51
end
i32 home_territory = sx16(i16[0x4ed512 + player * 0x25e])     # player record + 6: home territory number; product signed, lower 32 bits kept ; 0x41bc57-0x41bc5d
i32 region = sx8(i8[0x4f29f6 + home_territory * 0x6ce])     # territory + 0x5d8: its region (connected group of the colony's land territories, -1 none) ; 0x41bc65-0x41bc73
ptr target = ComputerTaskForceExpandTargetFind 0x41df7a(region, purpose, argument 4)     # argument 4: the value to beat ; 0x41bc76-0x41bc82
if target != 0                                               ; 0x41bc85-0x41bc87
    i32 weight = sx8(i8[0x4ed567 + player * 0x25e + argument 2 * 0x56])     # player record + 0x5a + 0x56 x minister: the minister slot's weight (+1); argument 2 is the minister number ; 0x41bc89-0x41bc9a
    task_force = ComputerTaskForceCreate 0x41cec4(player, region, -1, target, 1, weight)     # new task force: region, no enemy, destination target, kind 1 Expand; 0 when none is formed ; 0x41bc9e-0x41bcaf
    if task_force != 0                                       ; 0x41bcb1-0x41bcb3
        u32[task_force + 0x4] = purpose                      ; 0x41bcb5
        u32[task_force + 0x18] = argument 4     # the value to beat, kept for later target searches ; 0x41bcb8-0x41bcbb
    end
end
return 1 if task_force != 0, else 0                          ; 0x41bcbe-0x41bcc3
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x10 ; 0x41bcc6-0x41bccc
```
