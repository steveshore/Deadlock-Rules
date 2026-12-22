# 0x442c84 MemoryAvailableCheckAndSmallSpritesApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442c84 |
| Name | MemoryAvailableCheckAndSmallSpritesApply |
| Range | 0x442c84-0x442da8 292 sha256:a6ff87668e187379269f7a30311bf9e972b699931e00460a6ec980f3a0e261ce |
| System | 14 |
| File | 14_graphics/0x442c84_MemoryAvailableCheckAndSmallSpritesApply.md |
| Status | written |
| Build order | 4 |
| Tracker | 1430;167 |
| Rules | F37.10 (.409912); Appendix: Developer labels |
| Arguments | cdecl, none |
| Returns | none |
| Reads | memory_status at [ebp-0x20]+8:u32 total physical memory in bytes (filled by GlobalMemoryStatus); 0x4b4cac:u32 MPLAYER mode; 0x47fabc:u32 TEN mode; 0x47fac8:u32 Force Small Sprites; 0x489d10:i16 width of frame 1 of sprite group 031 (frame list 0x489cfc); 0x4af718-0x4afac8 menu colors (236 entries of 4 bytes, copied); 0x4a169c:ptr text "This machine has %d megabytes of memory. ... Shall we use the reduced sprite set?" (sprintf format); 0x4a1698:ptr text "Possible memory shortage" (message box title); 0x481adc:ptr frame record 0 of the 64 x 64 frame table of sprite group 014 (the message box picture, passed on); 0x47fb8c-0x47fc5c:ptr the 52 frame-list pointers of Force Small Sprites; frame +0x4:i16 width |
| Writes | 0x47fa84:u32 lowMem (DEBUG.TXT label), set to 1 only; 0x47fac8:u32 Force Small Sprites (the answer of the offer); 0x47fa80:u32 Small Spr. (DEBUG.TXT label), set to 1 only; 0x4afc18-0x4affc8 live palette entries 10 to 245 (the menu colors, before the offer); frame +0x4:u16 width, +0x6:u16 height (set to 0 in frames 1 onward of each of the 52 lists) |
| Random | none |
| Calls | 0x4658d5; 0x45f2dc; 0x439bc0 PaletteRebuildAndMainWindowInvalidate; 0x461e8c; 0x45a5fc MessageBoxShow |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | palette.csv; strings.json#tables.string_pointers; dialogs.json; sprite_groups.json#record_tables |
| Tests |  |

## What it does

Works out the megabytes of physical memory as (total bytes >> 20) + 1 and sets lowMem when it is below 12 (20 with MPLAYER or TEN mode); when Force Small Sprites is off, the megabytes are below 12 and frame 1 of group 031 is wider than 1 pixel, it shows the menu colors and the Yes / No box "Possible memory shortage" and sets Force Small Sprites to the answer (Yes 1, No 0). When Force Small Sprites is then on it makes every frame after frame 0 of the 52 lists at 0x47fb8c 0 x 0, and when frame 1 of group 031 is 0 pixels wide it sets Small Spr.

## How it is used

The TestMemory step of the main routine (call at 0x443070, Appendix: Developer labels .203407), run at program start and again each time a game ends and the flow returns to the start menu (UI U1.5 .3804).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x420; push ebx         ; 0x442c84-0x442c8d
u32[ebp - 0x20] = 0x20     # length of the MEMORYSTATUS record memory_status at [ebp - 0x20] ; 0x442c8e
GlobalMemoryStatus 0x4658d5(address of memory_status)        ; 0x442c95-0x442c99
i32 megabytes = (u32[ebp - 0x18] >> 20) + 1     # memory_status total physical memory in bytes, in megabytes; shift unsigned, rounds down ; 0x442c9e-0x442ca4
i32 limit_megabytes = 8                                      ; 0x442ca5
if u32[0x4b4cac] == 0 and u32[0x47fabc] == 0     # neither MPLAYER mode nor TEN mode ; 0x442caa-0x442cba
{
    limit_megabytes = limit_megabytes - 8                    ; 0x442cbc
}
limit_megabytes = limit_megabytes + 12     # 12, or 20 with MPLAYER or TEN ; 0x442cbf
if megabytes < limit_megabytes (signed)                      ; 0x442cc2-0x442cc4
{
    u32[0x47fa84] = 1     # lowMem (DEBUG.TXT label): low memory ; 0x442cc6
}
# the offer is made only when Force Small Sprites is off, the memory is below 12 megabytes and frame 1 of sprite group 031 is wider than 1 pixel
if u32[0x47fac8] != 0 or (megabytes < 12 (signed) and i16[0x489d10] > 1 (signed))     # 0x47fac8 Force Small Sprites; 0x489d10 width 16-bit value of frame 1 of group 031 (frame list 0x489cfc) ; 0x442cd0-0x442cea
{
    if u32[0x47fac8] == 0     # the offer                    ; 0x442cf0-0x442cf7
    {
        call 0x45f2dc(0x4afc18, 0x4af718, 0x3b0)     # C runtime memory copy: the menu colors 0x4af718 to live palette entries 10 to 245 (0x4afc18); cdecl, caller removes 12 bytes ; 0x442cf9-0x442d0d
        PaletteRebuildAndMainWindowInvalidate 0x439bc0()     # palette refresh and repaint of the main window ; 0x442d10
        call 0x461e8c(text at ebp - 0x420, u32[0x4a169c] "This machine has %d megabytes of memory. ... Shall we use the reduced sprite set?", megabytes)     # sprintf; cdecl, caller removes 12 bytes ; 0x442d15-0x442d16, 0x442d1c-0x442d28
        i32 answer = MessageBoxShow 0x45a5fc(u32[0x4a1698] "Possible memory shortage", text at ebp - 0x420, 0x18, 0, 0x481adc)     # message box, style 0x18 the Yes / No box (Yes gives 1, No 2); picture frame record 0 of table 0x481adc; stdcall ret 0x14 ; 0x442d2b-0x442d41
        if answer - 1 == 0     # Yes                         ; 0x442d46-0x442d47
        {
            u32[0x47fac8] = 1     # Force Small Sprites on; jumps on to the emptying test ; 0x442d49-0x442d53
        }
        else
        {
            u32[0x47fac8] = 0     # Force Small Sprites off  ; 0x442d55-0x442d57
        }
    }
    if u32[0x47fac8] != 0     # empty the frames of the 52 lists ; 0x442d5c-0x442d63
    {
        i32 list = 0                                         ; 0x442d65
        while list < 0x34 (signed)     # tested at the end of each pass; the first pass always runs ; 0x442d8a-0x442d8d
        {
            ptr frame = u32[0x47fb8c + list * 4] + 0x10     # the list's frame 1 (16-byte frame records; frame 0 is kept) ; 0x442d67-0x442d6e
            while i16[frame + 0x4] != 0     # width; a record of width 0 ends the list; tested first (jump to the test) ; 0x442d71, 0x442d82-0x442d87
            {
                u16[frame + 0x4] = 0     # width                 ; 0x442d73
                u16[frame + 0x6] = 0     # height                ; 0x442d79
                frame = frame + 0x10                         ; 0x442d7f
            }
            list = list + 1                                  ; 0x442d89
        }
    }
}
if u16[0x489d10] == 0     # frame 1 of group 031 emptied     ; 0x442d8f-0x442d97
{
    u32[0x47fa80] = 1     # Small Spr. (DEBUG.TXT label)      ; 0x442d99
}
frame pop ebx; mov esp, ebp; pop ebp; ret                    ; 0x442da3-0x442da7
```
