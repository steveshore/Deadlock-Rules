# 0x446356 ReceiveUnitOrderField
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446356 |
| Name | ReceiveUnitOrderField |
| Range | 0x446356-0x4463b1 91 sha256:2b9d84dc94af90fc0ccde527e8de767ba5c43c94bf5f40692a8e275349ca1a01 |
| System | 8 |
| File | 08_units_movement/0x446356_ReceiveUnitOrderField.md |
| Status | written |
| Build order | 3 |
| Tracker | 1545;110 |
| Rules | U10 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 17 record) |
| Returns | none (eax is left as it was: the unit record, or 0x44540c's result) |
| Reads | 0x4804af:text DEBUG.TXT line 'Null Army in Net Army Stats.'; command + 0x12 (u16 unit number), + 0x14 (u16 field 0 to 3), + 0x16 (u16 value) |
| Writes | unit + 0x24 (u8 battle order, field 0), + 0x25 (u8 mission, field 1), + 0x26 (u8 retreat %, field 2), + 0x36 (u16 task force, field 3); DEBUG.TXT through 0x44540c |
| Random | none |
| Calls | 0x4454cd UnitFindByNumber; 0x44540c CommandFailureDebugLineWrite |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 17, one of a unit's orders (spec U10): it finds the unit by its number (0x4454cd) and writes the value into the field the command names: 0 battle order (+ 0x24), 1 mission (+ 0x25), 2 retreat % (+ 0x26), each as its low 8 bits, or 3 task force (16-bit value + 0x36); any other field changes nothing. With no such unit it writes 'Null Army in Net Army Stats.' with the command's fields to DEBUG.TXT (0x44540c).

## How it is used

Its only caller is the command receiver 0x44717a (command 17).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x446356-0x44635b
ptr command = argument 1     # command 17 record                 ; 0x44635c
u32 unit_number = zx16(u16[command + 0x12])                      ; 0x44635f
u32 field = zx16(u16[command + 0x14])     # 0 order, 1 mission, 2 retreat, 3 task force ; 0x446363
u32 value = zx16(u16[command + 0x16])                            ; 0x446367
ptr unit = call 0x4454cd(unit_number)     # unit record with this number; 0 (and a DEBUG.TXT line) when none has it ; 0x44636b-0x44636c
if unit != 0                                                     ; 0x446371-0x446373
    if field == 0     # sub 1 borrows                            ; 0x446375-0x446378
        u8[unit + 0x24] = trunc8(value)     # battle order       ; 0x446384-0x446389
    else if field == 1                                           ; 0x44637a
        u8[unit + 0x25] = trunc8(value)     # mission            ; 0x44638b-0x446390
    else if field == 2                                           ; 0x44637c-0x44637d
        u8[unit + 0x26] = trunc8(value)     # retreat %          ; 0x446392-0x446397
    else if field == 3                                           ; 0x44637f-0x446380
        u16[unit + 0x36] = trunc16(value)     # task force       ; 0x446399-0x44639d
    else
        return     # any other field changes nothing; jumps to the frame exit ; 0x446382
    end
else
    call 0x44540c(0x4804af, command)     # DEBUG.TXT line 'Null Army in Net Army Stats.' with the command's player, item, data 1 and data 2 ; 0x44639f-0x4463a5
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x4463aa-0x4463ae
```
