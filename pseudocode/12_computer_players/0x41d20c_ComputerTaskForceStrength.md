# 0x41d20c ComputerTaskForceStrength
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d20c |
| Name | ComputerTaskForceStrength |
| Range | 0x41d20c-0x41d281 117 sha256:0357cbd7c1e2f562576569d2adfaf646508760b1b36b7f83518686b8b70a2269 |
| System | 12 |
| File | 12_computer_players/0x41d20c_ComputerTaskForceStrength.md |
| Status | written |
| Build order | 5 |
| Tracker | 658 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; task_force:ptr@[ebp+8] (task-force record, 0x84 bytes, in 0x4b6904); wanted_strength_out:ptr@[ebp+0xc] (u32 that receives the strength of the units still wanted) |
| Returns | i32@eax the sum of the members' strengths (StrengthOfMapUnit 0x4239ff), 32-bit, wraps |
| Reads | task_force + 0xa (i16 owner), + 0x24 + 2 x slot (i16 member value, -class for a unit still wanted), + 0x44 + 4 x slot (ptr member unit, 0 none), 16 slots; 0x476b08:u32 unit type of each wanted class (10 entries, index = wanted class 0 to 9) |
| Writes | wanted_strength_out + 0 (u32 the sum of StrengthOfNewUnitOfType 0x423a76 over the wanted slots); local 0x5c-byte record on the stack set to 0 and never read |
| Random | none |
| Calls | 0x45f34c; 0x4239ff StrengthOfMapUnit; 0x423a76 StrengthOfNewUnitOfType |
| Called by | 0x4166b4 SenatorBobSpyTaskForcesStrengthSum; 0x4166f5 SenatorBobSpyTaskForcesGather; 0x41e307 ComputerTaskForceSoftenAction; 0x41eaf4 ComputerTaskForceOwnSeasAction |
| Data | computer_players.json#tables.wanted_unit_types; units.csv |
| Tests | T3-0x41d20c-01 |

## What it does

Gives a task force's strength (spec F33.8 .302196): over its 16 slots, a slot holding a unit pointer adds that unit's strength (0x4239ff) to the result; a slot without one whose member 16-bit value is -k (k above 0, a unit still wanted) adds the strength of a new unit of type 0x476b08[k] for the task force's owner (0x423a76) to a second sum, which is stored through the second argument. Both sums are 32-bit and wrap.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x60; push ebx; push esi; push edi ; 0x41d20c-0x41d214
ptr task_force = argument 1     # task-force record          ; 0x41d215
i32 member_strength = 0                                      ; 0x41d218
i32 wanted_strength = 0                                      ; 0x41d21a-0x41d21c
call 0x45f34c(address of local_0x60, 0, 0x5c)     # C runtime memset (cdecl): clears a 0x5c-byte local record that is never read; cdecl, the caller removes the arguments ; 0x41d21f-0x41d22c
i32 slot = 0                                                 ; 0x41d22f
while slot < 0x10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d269-0x41d26c
    if u32[task_force + 0x44 + slot * 4] != 0     # member unit pointer ; 0x41d231-0x41d236
        member_strength = member_strength + StrengthOfMapUnit 0x4239ff(u32[task_force + 0x44 + slot * 4]) ; 0x41d238-0x41d243
    else if sx16(i16[task_force + 0x24 + slot * 2]) < 0 (signed)     # member 16-bit value -class: a unit still wanted ; 0x41d245-0x41d24b
        i32 wanted_class = 0 - sx16(i16[task_force + 0x24 + slot * 2]) ; 0x41d24d-0x41d252
        wanted_strength = wanted_strength + StrengthOfNewUnitOfType 0x423a76(sx16(i16[task_force + 0xa]), u32[0x476b08 + wanted_class * 4])     # owner; unit type of the wanted class ; 0x41d254-0x41d265
    end
    slot = slot + 1                                          ; 0x41d268
end
u32[argument 2] = wanted_strength     # argument 2: where the wanted units' strength goes ; 0x41d26e-0x41d274
return member_strength                                       ; 0x41d276
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x41d278-0x41d27e
```
