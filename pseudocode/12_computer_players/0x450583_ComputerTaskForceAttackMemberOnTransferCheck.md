# 0x450583 ComputerTaskForceAttackMemberOnTransferCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x450583 |
| Name | ComputerTaskForceAttackMemberOnTransferCheck |
| Range | 0x450583-0x4505c0 61 sha256:64284b5a73453806ea4079dcc0a4bc984a19fbc864693fe404f1f95f9c6fa49e |
| System | 12 |
| File | 12_computer_players/0x450583_ComputerTaskForceAttackMemberOnTransferCheck.md |
| Status | written |
| Build order | 0 |
| Tracker | 1785 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (task-force record, 0x84 bytes) |
| Returns | i32@eax 1 when a member unit is on a Transfer mission (13 to 19), else 0 |
| Reads | task_force + 0x24 (16 i16 member values), + 0x44 (16 member pointers); unit + 0x25 (i8 mission) of each member |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | none |
| Tests | T3-0x450583-01 |

## What it does

Tells whether any member unit of the task force is on a Transfer mission, 13 + the receiving race (13 to 19), given to the members when the target routine 0x4506ff names an ally to hand them to.

## How it is used

Called by the Attack and Ghosts step 0x450d1b after the target is chosen: a member on Transfer sends the task force to the target at once.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x450583-0x450584
ptr task_force = argument 1     # task-force record (0x84 bytes) ; 0x450586
i32 slot = 0                                                     ; 0x450589
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4505b5-0x4505b8
{
    if i16[task_force + 0x24 + slot * 2] > 0 (signed)     # member 16-bit value: a unit's number ; 0x45058b-0x450591
        i32 mission = sx8(i8[u32[task_force + 0x44 + slot * 4] + 0x25])     # member pointer, unit + 0x25 mission ; 0x450593-0x450597, 0x4505a0-0x4505a4
        if mission >= 13 (signed) and mission <= 19 (signed)     # Transfer, 13 + the receiving race ; 0x45059b-0x45059e, 0x4505a8-0x4505ab
            return 1                                             ; 0x4505ad-0x4505b2
        end
    end
    slot = slot + 1                                              ; 0x4505b4
}
return 0                                                         ; 0x4505ba
frame pop ebp; ret 4                                             ; 0x4505bc-0x4505bd
```
