# 0x445782 ReceiveBuildingStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445782 |
| Name | ReceiveBuildingStart |
| Range | 0x445782-0x4457ff 125 sha256:3ef7971facb1594ae57d835eee69a68c51ef105007868e511f86777e22711d46 |
| System | 3 |
| File | 03_territories/0x445782_ReceiveBuildingStart.md |
| Status | written |
| Build order | 13 |
| Tracker | 1503;114 |
| Rules | G12 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 21 record) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x4979a4:ptr building table name text (40-byte records, + 0); 0x480316:format text 'Id's didn't match for %s in NetStartConstruction, ID=%X, actual ID=%X'; command + 0x12 (u16 building type << 8 \| territory number), + 0x14 (u16 the building's number on the sending machine), + 0x16 (u16 anchor square); building + 0 (u16 building number) |
| Writes | none (0x429329 writes; the 256-byte text buffer is local) |
| Random | none |
| Calls | 0x429329 BuildingStart; 0x430287 DebugLogMessageWrite; 0x461e8c |
| Called by | 0x44717a ReceivedCommandApply |
| Data | buildings.csv |
| Tests |  |

## What it does

Receives command 21, starting a building (spec G12): it starts the building of the command's type on the command's square of the command's territory (0x429329). When that fails it writes 'Failed Create Building in NetStartConstruction' to the debug log (0x430287); when the new building's number differs from the one sent, it formats an 'Id's didn't match' text (sprintf 0x461e8c) and then drops it, so nothing is logged or corrected.

## How it is used

Called by the command receiver 0x44717a for command 21; the sender is 0x4457ff. The command's player (+ 0x10) is not read.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx; push esi ; 0x445782-0x44578c
# u8 message[256] at local_0x100 (ebp - 0x100)
ptr command = argument 1     # command 21 record               ; 0x44578d
i32 type = zx16(u16[command + 0x12]) >> 8     # high byte: building type (shifted right rounding toward minus infinity; the value is not negative) ; 0x445790-0x445794
i32 territory_number = u16[command + 0x12] & 0xff     # low byte: territory number ; 0x445797-0x44579b
u32 sent_number = zx16(u16[command + 0x14])     # the building's number on the sending machine ; 0x4457a1
i32 square = zx16(u16[command + 0x16])     # anchor square         ; 0x4457a5
ptr building = BuildingStart 0x429329(0x4f241e + territory_number * 0x6ce, type, square)     # territory record by number; product signed, lower 32 bits kept ; 0x4457a9-0x4457b8
if building == 0                                                 ; 0x4457bd-0x4457bf
    DebugLogMessageWrite 0x430287(0x4802e7 "Failed Create Building in NetStartConstruction")     # writes the line to the debug log ; 0x4457c1-0x4457cb
else
    if sent_number != zx16(u16[building])     # the numbers differ between the machines ; 0x4457cd-0x4457d2
        call 0x461e8c(address of message, 0x480316 "Id's didn't match for %s in NetStartConstruction, ID=%X, actual ID=%X", u32[0x4979a4 + type * 40], sent_number, zx16(u16[building]))     # sprintf; cdecl, the caller removes 0x14 bytes; the text is never written anywhere ; 0x4457d4-0x4457f4
    end
end
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4             ; 0x4457f7-0x4457fc
```
