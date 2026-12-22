# 0x445487 BuildingFindByNumber
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445487 |
| Name | BuildingFindByNumber |
| Range | 0x445487-0x4454cd 70 sha256:5a5c12a65b91ac4eb9a6046f86061caba1c39ac3396ab1b50609368722eb7a1a |
| System | 2 |
| File | 02_turn_flow/0x445487_BuildingFindByNumber.md |
| Status | written |
| Build order | 2 |
| Tracker | 1490 |
| Rules | Appendix: All actions are commands |
| Arguments | stdcall ret 4; number:u32@[ebp+8] (building number looked for, compared in all 32 bits) |
| Returns | ptr@eax the first building record whose number (+ 0) equals the argument, or 0 when none does |
| Reads | 0x521e3e:building record 0 (the address is used as a number; 1,000 records of 0x114 bytes); 0x56545e:end of the building records, unit record 0 (the address is used as a number); building + 0 (u16 building number); 0x48020b:text DEBUG.TXT format 'NULL building from FindBuildingByGlobalID, looking for: %X' |
| Writes | a 128-byte line buffer on the stack; DEBUG.TXT through 0x430287 when nothing is found |
| Random | none |
| Calls | 0x461e8c; 0x430287 DebugLogMessageWrite |
| Called by | 0x437b3c SaveFileBuildingsBlockRead; 0x437ea3 SaveFileTerritoriesBlockRead; 0x4458c0 ReceiveMoveOneWorkerBetweenBuildings; 0x445a07 ReceivePutIdleColonistsToWork; 0x445af8 ReceiveQueueUnit; 0x445bb1 ReceiveRemoveUnitFromQueue; 0x445c3f ReceiveBuildingBarShares; 0x445cf5 ReceiveBuildingSettings |
| Data | none |
| Tests |  |

## What it does

Finds a building record by its building number: walks the 1,000 records from 0x521e3e in steps of 0x114 bytes and returns the first whose 16-bit number at + 0 equals the argument. When none does, it writes 'NULL building from FindBuildingByGlobalID, looking for: <number in hexadecimal>' to DEBUG.TXT (0x430287) and returns 0.

## How it is used

Command receivers turn a command's building number into a record with it (spec .175729); the saved-game reader 0x437b3c, 0x437ea3 turns each saved building number back into a pointer with it. The search does not skip unused records.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80 (room for a 128-byte line buffer) ; 0x445487-0x44548a
u32 number = argument 1     # the building number looked for      ; 0x44548d
ptr building = 0x521e3e     # building record 0                   ; 0x445490
while building < 0x56545e (unsigned)     # tested first: jumps to the test; 1,000 records of 0x114 bytes, ending where the unit records start ; 0x445495, 0x4454a3-0x4454a8
{
    if number == zx16(u16[building + 0]) building number, return building     # the first record with that number ; 0x445497-0x44549c
    building = building + 0x114                                   ; 0x44549e
}
sprintf 0x461e8c(address of u8 buffer[128] at local_0x80, 0x48020b, number)     # 'NULL building from FindBuildingByGlobalID, looking for: %X' ; 0x4454aa-0x4454b9
DebugLogMessageWrite 0x430287(address of buffer)     # writes the buffer as one DEBUG.TXT line ; 0x4454bc-0x4454c0
return 0                                                          ; 0x4454c5
frame mov esp, ebp; pop ebp; ret 4                                ; 0x4454c7-0x4454ca
```
