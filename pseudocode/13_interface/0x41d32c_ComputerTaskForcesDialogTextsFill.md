# 0x41d32c ComputerTaskForcesDialogTextsFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d32c |
| Name | ComputerTaskForcesDialogTextsFill |
| Range | 0x41d32c-0x41d54e 546 sha256:585ed4e90cb4bd42a6331b13cbe93a2a9934190da36f23178c1ab36a204b8fa4 |
| System | 13 |
| File | 13_interface/0x41d32c_ComputerTaskForcesDialogTextsFill.md |
| Status | written |
| Build order | 0 |
| Tracker | 660 |
| Rules | F33.8 |
| Arguments | stdcall ret 4; window:u32@[ebp+8] (the window of the AI Task Forces dialog 9050) |
| Returns | none |
| Reads | 0x470ce4:i32 player shown in the AI Task Forces dialog; 0x4b6904 task-force records, 7 players x 8 records of 0x84 bytes, record i of player p at 0x4b6904 + 0x420 x p + 0x84 x i: record + 0 (u32 kind), + 0x8 (i16 enemy player, -1 none), + 0x10 (ptr destination territory, 0 none), + 0x24 (16 i16 member values); 0x4b6948:ptr member unit pointers (record + 0x44, 16 per record; 0x4b6948 + 0x420 x p + 0x84 x i + 4 x slot); 0x476fa0:ptr task-force kind names (16, None to Unknown Goal); 0x476fe0:ptr unit class names (11, NO CLASS to FORT; by minus a wanted-unit member 16-bit value); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4a1068:ptr race name strings (one 32-bit pointer per race); 0x498540:u32 unit table bytes 0-3 name pointer (24-byte records by unit type); territory + 0x0 (name text); unit + 0x6 (i8 unit type); 0x47716b:text line feed (one byte 10 and its end byte) |
| Writes | none (the texts are built in stack buffers of 1,024 and 64 bytes and set into the dialog's texts 10 to 17 and its title) |
| Random | none |
| Calls | 0x45f37c; 0x461e8c; 0x465a55; 0x465aaf |
| Called by | 0x41d54e ComputerTaskForcesDebugDialogInitialize; 0x41d566 ComputerTaskForcesDebugDialogCommand |
| Data | strings.json#tables.pointer_tables; races.csv; units.csv; dialogs.json |
| Tests |  |

## What it does

Fills the AI Task Forces debug dialog (9050) for the shown player 0x470ce4: for each of the player's 8 task forces, text 10 + n gets the kind name, the destination territory's name or 'No Destination' and the enemy player's race name or 'No Enemy', four spaces apart, then a line feed and, for each nonzero member 16-bit value of the 16, '(CLASS) ' for a wanted unit class (negative 16-bit value), the member unit's type name and a space, or 'Dead Unit  ' when the member's unit pointer is 0. The title becomes 'Task Forces for player #n, the <race>'.

## How it is used

Called when the dialog opens (0x41d54e, before it is centered) and by Next Player in its command handler (0x41d566) after the shown player changes.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffbc0; push ebx; push esi; push edi ; 0x41d32c-0x41d337
u8[buffer + 0] = 0     # buffer: 1,024 bytes at [ebp-0x400]; item: 64 bytes at [ebp-0x440]; the first copy below overwrites this byte ; 0x41d338
i32 task_force_index = 0                                         ; 0x41d33f
while task_force_index < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d4fa-0x41d4fd
    ptr record = 0x4b6904 + i32[0x470ce4] * 0x420 + task_force_index * 0x84     # task force of the shown player; signed products, lower 32 bits kept ; 0x41d341-0x41d353
    ptr kind_name = u32[0x476fa0 + u32[record + 0] * 4]     # task-force kind name ; 0x41d359-0x41d35b
    string copy into buffer from kind_name     # inline strcpy: length by repne scasb, then rep movsd of length / 4 and rep movsb of length & 3; edi and esi kept on the stack meanwhile ; 0x41d362-0x41d38a
    call 0x45f37c(buffer, 0x47714e)     # C runtime strcat: four spaces ; 0x41d38b-0x41d39c
    if u32[record + 0x10] != 0     # destination territory record ; 0x41d39f-0x41d3a3
        call 0x45f37c(buffer, u32[record + 0x10])     # strcat: the territory's name (territory + 0x0) ; 0x41d3a5-0x41d3b7
    else
        call 0x45f37c(buffer, 0x477153)     # strcat: 'No Destination' ; 0x41d3b9-0x41d3ca
    end
    call 0x45f37c(buffer, 0x47714e)     # strcat: four spaces       ; 0x41d3cd-0x41d3de
    if u16[record + 0x8] != 0xffff     # enemy player, -1 none   ; 0x41d3e1-0x41d3e6
        call 0x45f37c(buffer, u32[0x4a1068 + sx8(i8[0x4ed50e + sx16(i16[record + 0x8]) * 0x25e]) * 4])     # strcat: the enemy player's race name; signed product, lower 32 bits kept ; 0x41d3e8-0x41d410
    else
        call 0x45f37c(buffer, 0x477162)     # strcat: 'No Enemy'    ; 0x41d412-0x41d423
    end
    call 0x45f37c(buffer, 0x47716b)     # strcat: a line feed (byte 10): the members go on a second line ; 0x41d426-0x41d437
    i32 slot = 0                                                 ; 0x41d43a
    while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d4dd-0x41d4e0
        i32 member = sx16(i16[record + 0x24 + slot * 2])     # member 16-bit value: 0 empty, below 0 minus the unit class still wanted, above 0 a member ; 0x41d43c
        if member != 0     # an empty slot adds nothing           ; 0x41d441-0x41d443
            if member < 0 (signed)                               ; 0x41d449-0x41d44b
                call 0x461e8c(item, 0x47716d, u32[0x476fe0 + (0 - member) * 4])     # C runtime sprintf '(%s) ': the wanted unit class name ; 0x41d44d-0x41d46a
            else
                ptr unit = u32[0x4b6948 + i32[0x470ce4] * 0x420 + task_force_index * 0x84 + slot * 4]     # record + 0x44 + slot * 4: the member's map unit pointer; the index is task_force_index * 33 * 4 ; 0x41d46c-0x41d487
                if unit != 0                                     ; 0x41d48a-0x41d48c
                    call 0x461e8c(item, 0x477173, u32[0x498540 + sx8(i8[unit + 0x6]) * 24])     # sprintf '%s ': the unit type's name ; 0x41d48e-0x41d4b0
                else
                    call 0x461e8c(item, 0x477177)     # sprintf 'Dead Unit  ' (two spaces) ; 0x41d4b2-0x41d4c3
                end
            end
            call 0x45f37c(buffer, item)     # strcat              ; 0x41d4c6-0x41d4d9
        end
        slot = slot + 1                                          ; 0x41d4dc
    end
    SetDlgItemTextA 0x465a55(argument 1, task_force_index + 10, buffer)     # texts 10 to 17 ; 0x41d4e6-0x41d4f4
    task_force_index = task_force_index + 1                      ; 0x41d4f9
end
call 0x461e8c(buffer, 0x477183, i32[0x470ce4], u32[0x4a1068 + sx8(i8[0x4ed50e + i32[0x470ce4] * 0x25e]) * 4])     # sprintf 'Task Forces for player #%d, the %s' with the shown player and its race name ; 0x41d503-0x41d533
SetWindowTextA 0x465aaf(argument 1, buffer)     # the dialog's title ; 0x41d536-0x41d540
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x41d545-0x41d54b
```
