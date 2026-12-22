# 0x430477 SystemInformationDebugLogWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430477 |
| Name | SystemInformationDebugLogWrite |
| Range | 0x430477-0x430561 234 sha256:ac331d914f43feba5fc0fde7c6fe95e3cdae84f297c4343462448a0d75738036 |
| System | 13 |
| File | 13_interface/0x430477_SystemInformationDebugLogWrite.md |
| Status | written |
| Build order | 1 |
| Tracker | 1032;152 |
| Rules | UI U6.6 |
| Arguments | cdecl; none |
| Returns | none (eax is left as 0x430140 left it) |
| Reads | 0x4b8f74:i32 number of allocations held in the allocation table 0x4b88f4; 0x47a244:ptr two texts by index, 0 'NO' and 1 'YES'; 0x47a3f2 the format text of the figures (the address is passed) |
| Writes | the 512-byte local text (ebp-0x218); the 32-byte local memory record (ebp-0x238, filled by GlobalMemoryStatus) |
| Random | none |
| Calls | 0x46597d; 0x465b4b; 0x465a7f; 0x4658d5; 0x4303ce WindowsVersionReadAndDescribe; 0x461e8c; 0x430140 DebugLogLineWrite |
| Called by | 0x442dd1 MainRoutineAndTurnLoop; 0x444b09 MainWindowCommand |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

Writes the display and memory figures to DEBUG.TXT (0x430140): the screen's palette size, colors, reserved colors, color planes, bits per pixel, bits per color and whether it has a palette, the Windows version text, the total and the available physical memory (the latter labeled 'Largest Physical Block') and the number of allocations.

## How it is used

Called once at startup right after the log is created (0x442e18), and by command 990 (F10).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x238; push ebx; push esi; push edi ; 0x430477-0x430482
# local_0x218 is the 512-byte text; local_0x238 is the 32-byte memory record of GlobalMemoryStatus: + 0 its size, + 8 total physical memory, + 0xc available physical memory
ptr device_context = GetDC 0x46597d(0)     # 0 = the whole screen ; 0x430483-0x43048a
i32 number_of_colors = GetDeviceCaps 0x465b4b(device_context, 24)     # NUMCOLORS; local_0x10 ; 0x43048c-0x430494
i32 palette_size = GetDeviceCaps 0x465b4b(device_context, 104)     # SIZEPALETTE ; 0x430497-0x43049f
i32 reserved_colors = GetDeviceCaps 0x465b4b(device_context, 106)     # NUMRESERVED ; 0x4304a1-0x4304a9
i32 bits_per_pixel = GetDeviceCaps 0x465b4b(device_context, 12)     # BITSPIXEL; local_0x4 ; 0x4304ab-0x4304b3
i32 color_planes = GetDeviceCaps 0x465b4b(device_context, 14)     # PLANES; local_0x8 ; 0x4304b6-0x4304be
i32 bits_per_color = GetDeviceCaps 0x465b4b(device_context, 108)     # COLORRES; local_0xc ; 0x4304c1-0x4304c9
u32 raster_abilities = GetDeviceCaps 0x465b4b(device_context, 38)     # RASTERCAPS ; 0x4304cc-0x4304cf
u32 palette_device = 1 if (raster_abilities & 0x100) != 0, else 0     # 0x100 (RC_PALETTE): a display with a palette; local_0x14 ; 0x4304d4-0x4304e2
ReleaseDC 0x465a7f(0, device_context)                        ; 0x4304e5-0x4304e8
u32[address of local_0x238] = 0x20     # the memory record's size ; 0x4304ed
GlobalMemoryStatus 0x4658d5(address of local_0x238)          ; 0x4304f7-0x4304fe
u32 total_physical_memory = u32[address of local_0x238 + 8]     # local_0x230, bytes ; 0x430503
u32 available_physical_memory = u32[address of local_0x238 + 0xc]     # local_0x22c, bytes; kept in local_0x18 ; 0x430509-0x43050f
ptr version_text = WindowsVersionReadAndDescribe 0x4303ce()  ; 0x43051c
# the format 0x47a3f2: "Palette Size:\t\t%d\nNumber of Colors:\t\t%d\nReserved Colors:\t\t%d\nColor Planes:\t\t%d\nBits per Pixel:\t\t%d\nBits per color:\t\t%d\nPalette Device:\t\t%s\n\n%s\n\nTotal Physical Memory:\t\t%ld\nLargest Physical Block:\t\t%ld\nNum Allocations %ld\n"
call 0x461e8c(address of local_0x218, 0x47a3f2, palette_size, number_of_colors, reserved_colors, color_planes, bits_per_pixel, bits_per_color, u32[0x47a244 + palette_device * 4] "NO" or "YES", version_text, total_physical_memory, available_physical_memory, i32[0x4b8f74] allocation_count)     # C runtime sprintf; cdecl, the caller removes 52 bytes ; 0x430512-0x43051b, 0x430521-0x43054b
DebugLogLineWrite 0x430140(address of local_0x218)           ; 0x43054e-0x430555
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret  ; 0x43055a-0x430560
```
