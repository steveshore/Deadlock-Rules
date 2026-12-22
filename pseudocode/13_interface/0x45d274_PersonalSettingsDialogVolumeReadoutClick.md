# 0x45d274 PersonalSettingsDialogVolumeReadoutClick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d274 |
| Name | PersonalSettingsDialogVolumeReadoutClick |
| Range | 0x45d274-0x45d30b 151 sha256:fecf182d4f56c9404be9bd6b7439706cb75c7a064ae7c60ddf276ac3dbb68dce |
| System | 13 |
| File | 13_interface/0x45d274_PersonalSettingsDialogVolumeReadoutClick.md |
| Status | written |
| Build order | 0 |
| Tracker | 2021 |
| Rules | F37.10 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the volume readout control, 29 music or 30 sound effects of dialog 13100); mouse_position:u32@[ebp+0xc] (the mouse message's lParam; only its low 16 bits, the x position in the control, are read, as u16) |
| Returns | none |
| Reads | 0x47fb3c:u32 music volume (0 to 127); 0x47fb40:u32 sound effects volume (0 to 127); the control's id (GetWindowLongA index -12) and client width (GetClientRect) |
| Writes | 0x47fb3c:u32 music volume (0 to 127) when control 29 is clicked; 0x47fb40:u32 sound effects volume (0 to 127) when any other readout is clicked |
| Random | none |
| Calls | 0x465935; 0x465989; 0x465929 |
| Called by | 0x45d30b PersonalSettingsDialogVolumeReadoutWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Sets the volume of the readout under the mouse at once: percent = x x 100 / (client width - 1), at most 100, then volume = percent x 127 / 100 (each division signed, rounding toward zero); control 29 sets the music volume, any other the sound effects volume. When the value changed it is stored and the readout is repainted.

## How it is used

Called by the readout procedure 0x45d30b on a left button press and on a mouse move with the left button held (no mouse capture, so x stays inside the control).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi ; 0x45d274-0x45d27b
u32 window = argument 1     # the volume readout control under the mouse ; 0x45d27c
i32 control_id = GetWindowLongA 0x465935(window, -12)     # GWL_ID: 29 music readout, 30 sound effects readout ; 0x45d27f-0x45d287
GetClientRect 0x465989(window, address of rectangle)     # rectangle: 16 bytes at local_0x18 (left, top, right, bottom); right is local_0x10 ; 0x45d289-0x45d28e
# x position: low 16 bits of the mouse message's lParam (argument 2), zero-extended
i32 percent = (zx16(u16 argument 2) * 100) / (i32 local_0x10 - 1)     # product signed, lower 32 bits kept; signed division rounds toward zero, quotient kept; local_0x4 ; 0x45d293-0x45d2a3
i32 hundred = 100     # local_0x8 ; 0x45d2a6
if hundred < percent (signed), percent = hundred     # chosen through a pointer to one of the two locals ; 0x45d2ad-0x45d2bd
i32 volume = (percent * 127) / 100     # percent << 7 - percent; signed division rounds toward zero, quotient kept; 0 to 127 ; 0x45d2bf-0x45d2cc
if control_id == 0x1d     # music readout ; 0x45d2ce-0x45d2d1
{
    if volume != u32[0x47fb3c]     # music volume ; 0x45d2d3-0x45d2d9
    {
        u32[0x47fb3c] = volume                                   ; 0x45d2db
        InvalidateRect 0x465929(window, 0, 0)     # repaint the readout ; 0x45d2e0-0x45d2e5
    }
    go to the frame exit     # skips the else ; 0x45d2ea
}
else
{
    if volume != u32[0x47fb40]     # sound effects volume ; 0x45d2ec-0x45d2f2
    {
        u32[0x47fb40] = volume                                   ; 0x45d2f4
        InvalidateRect 0x465929(window, 0, 0)     # repaint the readout ; 0x45d2f9-0x45d2fe
    }
}
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8              ; 0x45d303-0x45d308
```
