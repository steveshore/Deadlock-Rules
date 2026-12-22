# 0x439b2c PaletteRebuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439b2c |
| Name | PaletteRebuild |
| Range | 0x439b2c-0x439bac 128 sha256:2eff50606a1fc0403c805de3315ba7c6c34d375a71f301c3136a90f1628452f7 |
| System | 14 |
| File | 14_graphics/0x439b2c_PaletteRebuild.md |
| Status | written |
| Build order | 1 |
| Tracker | 1233 |
| Rules | UI U10.1 |
| Arguments | cdecl; none |
| Returns | none (eax as 0x439990 leaves it; no caller uses it) |
| Reads | 0x47d924:ptr game palette handle (0 when none is made yet); 0x47d928:ptr the main window device context's palette from before the game palette was selected; 0x4dd8d8:ptr main window device context; 0x47d520:address logical palette (passed to CreatePalette by address) |
| Writes | 0x47d924:ptr game palette handle (the new palette; 0 for a moment after the old one is deleted); 0x47d928:ptr the main window device context's previous palette (returned by SelectPalette); the main window device context's selected and realized palette |
| Random | none |
| Calls | 0x465b09; 0x4305b5 GraphicsObjectDelete; 0x439a14 PaletteLogicalBuild; 0x465ad3; 0x465b21; 0x465863; 0x439990 PaletteSetAsSurfaceColorTables |
| Called by | 0x439bac PaletteRebuildAndRealizeInDeviceContext; 0x440ce2 MainWindowCreate; 0x4444a4 MainWindowPaletteRealizeAndRedraw |
| Data | palette.csv |
| Tests |  |

## What it does

When a game palette exists, selects the main window device context's earlier palette back, deletes the old game palette and clears both handles; then builds the logical palette from the live table (0x439a14), creates the new game palette, selects it into the main window device context (keeping the previous palette in 0x47d928), realizes it, and gives the live table to every made surface as its color table (0x439990).

## How it is used

Called at start-up (0x440d56), by 0x4444a4 when the main window must realize its palette again, and by 0x439bac, which then realizes the new palette in another device context.

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x439b2c-0x439b2d
if u32[0x47d924] != 0     # 0x47d924 game palette handle: a palette was made before ; 0x439b2f-0x439b36
{
    SelectPalette 0x465b09(u32[0x4dd8d8], u32[0x47d928], 0)     # 0x4dd8d8 main window device context; 0x47d928 the device context's palette from before the game palette: put back; result not used ; 0x439b38-0x439b46
    GraphicsObjectDelete 0x4305b5(u32[0x47d924])     # DeleteObject of the old game palette; result not used ; 0x439b4b-0x439b51
    u32[0x47d924] = 0                                           ; 0x439b56-0x439b58
    u32[0x47d928] = 0                                           ; 0x439b5d-0x439b5f
}
PaletteLogicalBuild 0x439a14()     # the live table 0x4afbf0 into the logical palette 0x47d520, with the system's static colors ; 0x439b64
u32[0x47d924] = CreatePalette 0x465ad3(0x47d520)     # the new game palette; not checked for 0 ; 0x439b69-0x439b73
u32[0x47d928] = SelectPalette 0x465b09(u32[0x4dd8d8], u32[0x47d924], 0)     # not forced into the background; the device context's previous palette kept ; 0x439b78-0x439b8b
i32 realized = RealizePalette 0x465b21(u32[0x4dd8d8])          ; 0x439b90-0x439b96
if realized == -1     # GDI_ERROR ; 0x439b9b-0x439b9e
{
    GetLastError 0x465863()     # result not used ; 0x439ba0
}
PaletteSetAsSurfaceColorTables 0x439990()     # the live table becomes every made surface's color table ; 0x439ba5
frame pop ebp; ret                                              ; 0x439baa-0x439bab
```
