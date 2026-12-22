# 0x4463b1 ReceiveUnitName
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4463b1 |
| Name | ReceiveUnitName |
| Range | 0x4463b1-0x4463e1 48 sha256:c9d5ff0f221c5348d9e9c40ed08fd79a6695c027fa10a2b0a623be0c058e9e80 |
| System | 8 |
| File | 08_units_movement/0x4463b1_ReceiveUnitName.md |
| Status | written |
| Build order | 3 |
| Tracker | 1546;111 |
| Rules | U10 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 18 record) |
| Returns | none (eax is left as its last callee left it) |
| Reads | command + 0x12 (u16 unit number), + 0x14 (24 bytes name text) |
| Writes | unit + 0xb (name text, 24 bytes) |
| Random | none |
| Calls | 0x4454cd UnitFindByNumber; 0x45f4c4 |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 18, a unit's new name (spec U10): it finds the unit by its number (0x4454cd) and copies the name text from the command into the unit's name (+ 0xb), at most 24 bytes, the rest of the 24 filled with 0 (0x45f4c4). With no such unit only 0x4454cd's DEBUG.TXT line is written.

## How it is used

Its only caller is the command receiver 0x44717a (command 18).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4463b1-0x4463b4
ptr command = argument 1     # command 18 record                 ; 0x4463b5
u32 unit_number = zx16(u16[command + 0x12])                      ; 0x4463b8
ptr new_name = command + 0x14     # the name text, 24 bytes      ; 0x4463bc
ptr unit = call 0x4454cd(unit_number)     # unit record with this number; 0 (and a DEBUG.TXT line) when none has it ; 0x4463bf-0x4463c0
if unit != 0 and new_name != 0     # new_name is never 0         ; 0x4463c5-0x4463cb
    call 0x45f4c4(unit + 0xb, new_name, 0x18)     # copy the name text, at most 24 bytes, the rest of the 24 filled with 0; cdecl ; 0x4463cd-0x4463d9
end
frame pop ebx; pop ebp; ret 4                                    ; 0x4463dc-0x4463de
```
