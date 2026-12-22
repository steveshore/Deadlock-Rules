# 0x41d0d0 ComputerTaskForceFirstMemberFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d0d0 |
| Name | ComputerTaskForceFirstMemberFind |
| Range | 0x41d0d0-0x41d0f1 33 sha256:37816666f86aab52427cece23625663b50286309dfb025c90328e48d90c83bbc |
| System | 12 |
| File | 12_computer_players/0x41d0d0_ComputerTaskForceFirstMemberFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 654 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a task-force record, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | ptr@eax the first non-zero member unit pointer of slots 0 to 15; 0 when there is no member |
| Reads | task_force+0x44:ptr member unit pointers, 16 |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41e049 ComputerTaskForceExpandNewTargetFind; 0x41e307 ComputerTaskForceSoftenAction; 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x4506ff ComputerTaskForceAttackTargetChoose |
| Data | none |
| Tests | T3-0x41d0d0-01 |

## What it does

Gives the task force's first member unit (the first non-zero pointer of its 16 member pointers), or 0 when it has none.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x41d0d0-0x41d0d1
ptr task_force = argument 1                                      ; 0x41d0d3
i32 slot = 0                                                     ; 0x41d0d6
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d0e6-0x41d0e9
    if u32[task_force + 0x44 + slot * 4] != 0     # member pointer of the slot ; 0x41d0d8-0x41d0dd
        return u32[task_force + 0x44 + slot * 4]     # the first member; jumps to the frame exit ; 0x41d0df-0x41d0e3
    end
    slot = slot + 1                                              ; 0x41d0e5
end
return 0     # no member                                         ; 0x41d0eb
frame pop ebp; ret 4                                             ; 0x41d0ed-0x41d0ee
```
