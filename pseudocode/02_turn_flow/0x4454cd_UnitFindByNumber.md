# 0x4454cd UnitFindByNumber
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4454cd |
| Name | UnitFindByNumber |
| Range | 0x4454cd-0x445511 68 sha256:358e0ca7798a098453c73d837ac0fb5f639967fcc4adb941f887a6321d7a2a29 |
| System | 2 |
| File | 02_turn_flow/0x4454cd_UnitFindByNumber.md |
| Status | written |
| Build order | 2 |
| Tracker | 1491 |
| Rules | Appendix: All actions are commands |
| Arguments | stdcall ret 4; number:u32@[ebp+8] (unit number looked for, compared in all 32 bits) |
| Returns | ptr@eax the first unit record whose number (+ 0) equals the argument, or 0 when none does |
| Reads | 0x56545e:unit record 0 (the address is used as a number; 560 records of 0x5c bytes); 0x571d9e:end of the unit records (the address is used as a number); unit + 0 (u16 unit number); 0x480246:text DEBUG.TXT format 'NULL army from FindArmyByGlobalID, looking for %X' |
| Writes | a 128-byte line buffer on the stack; DEBUG.TXT through 0x430287 when nothing is found |
| Random | none |
| Calls | 0x461e8c; 0x430287 DebugLogMessageWrite |
| Called by | 0x434bed WorldMapViewPointerLeftButtonDown; 0x434fc5 WorldMapViewPointerDoubleClick; 0x437d05 SaveFileUnitsBlockRead; 0x437ea3 SaveFileTerritoriesBlockRead; 0x43817a SaveFileComputerPlayersBlockRead; 0x44562e ReceiveUnitMove; 0x44572c ReceiveUnitDisband; 0x446356 ReceiveUnitOrderField; 0x4463b1 ReceiveUnitName; 0x4584b5 StatisticsDialogListEntryOpen; 0x4586fe StatisticsDialogListRowDraw |
| Data | none |
| Tests |  |

## What it does

Finds a unit record by its unit number: walks the 560 records from 0x56545e in steps of 0x5c bytes and returns the first whose 16-bit number at + 0 equals the argument. When none does, it writes 'NULL army from FindArmyByGlobalID, looking for <number in hexadecimal>' to DEBUG.TXT (0x430287) and returns 0.

## How it is used

Command receivers turn a command's unit number into a record with it (spec .175729); a caller that passes a sign-extended number of 0x8000 or more never finds the unit, since the record's number is compared unsigned (ReceiveUnitMove, ReceiveUnitDisband). The search does not skip unused records.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80 (room for a 128-byte line buffer) ; 0x4454cd-0x4454d0
u32 number = argument 1     # the unit number looked for          ; 0x4454d3
ptr unit = 0x56545e     # unit record 0                           ; 0x4454d6
while unit < 0x571d9e (unsigned)     # tested first: jumps to the test; 560 records of 0x5c bytes ; 0x4454db, 0x4454e7-0x4454ec
{
    if number == zx16(u16[unit + 0]) unit number, return unit     # the first record with that number ; 0x4454dd-0x4454e2
    unit = unit + 0x5c                                            ; 0x4454e4
}
sprintf 0x461e8c(address of u8 buffer[128] at local_0x80, 0x480246, number)     # 'NULL army from FindArmyByGlobalID, looking for %X' ; 0x4454ee-0x4454fd
DebugLogMessageWrite 0x430287(address of buffer)     # writes the buffer as one DEBUG.TXT line ; 0x445500-0x445504
return 0                                                          ; 0x445509
frame mov esp, ebp; pop ebp; ret 4                                ; 0x44550b-0x44550e
```
