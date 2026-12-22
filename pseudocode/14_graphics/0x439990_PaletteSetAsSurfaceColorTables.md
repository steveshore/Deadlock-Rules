# 0x439990 PaletteSetAsSurfaceColorTables
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439990 |
| Name | PaletteSetAsSurfaceColorTables |
| Range | 0x439990-0x4399d1 65 sha256:758e7a70b97142c709bb79000892d56ddced40979b5f9b43d3f654346888573f |
| System | 14 |
| File | 14_graphics/0x439990_PaletteSetAsSurfaceColorTables.md |
| Status | written |
| Build order | 0 |
| Tracker | 1230 |
| Rules | UI U10.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4dcd84+0x18:u32 surface records (10 of 28 bytes from 0x4dcd84), +0x18 the surface's device context (0 when the surface is not made); 0x47fc94:ptr WinGSetDIBColorTable entry point (the stub 0x4409c9 when WING32.DLL or the entry is missing); 0x4afbf0:address live palette table, 256 entries of blue, green, red, 0 (passed by address) |
| Writes | none (the color table of each made surface's WinG bitmap, through WinGSetDIBColorTable) |
| Random | none |
| Calls | indirect@0x4399c1 |
| Called by | 0x439b2c PaletteRebuild |
| Data | palette.csv |
| Tests |  |

## What it does

For each of the 10 drawing surfaces 0 to 9 that has a device context (record + 0x18 not 0), sets all 256 entries of its WinG bitmap's color table from the live palette table 0x4afbf0, through the pointer 0x47fc94 (WinGSetDIBColorTable(device context, 0, 256, 0x4afbf0)); the results are not used.

## How it is used

Called at the end of the palette rebuild 0x439b2c (0x439ba5), after the logical palette is made, selected into the main window's device context and realized.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x439990-0x439994
ptr surfaces = 0x4dcd84     # 0x4dcd84 surface records, 28 bytes each, +0x18 device context ; 0x439995
i32 surface = 0                                                 ; 0x43999a
while surface < 10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4399c8-0x4399cb
{
    if u32[surfaces + surface * 28 + 0x18] != 0     # the surface has a device context; surface * 28 as (surface << 3) - surface, times 4 ; 0x43999c-0x4399a8
    {
        # WinGSetDIBColorTable through the pointer 0x47fc94 (the stub 0x4409c9 when WING32.DLL is missing): start 0, 256 entries, the live table
        call through u32[0x47fc94](u32[surfaces + surface * 28 + 0x18], 0, 0x100, 0x4afbf0)     # 0x4afbf0 live palette table, 4-byte entries blue, green, red, 0; result not used ; 0x4399aa-0x4399c1
    }
    surface = surface + 1                                       ; 0x4399c7
}
frame pop esi; pop ebx; pop ebp; ret                            ; 0x4399cd-0x4399d0
```
