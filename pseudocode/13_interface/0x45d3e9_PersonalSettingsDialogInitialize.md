# 0x45d3e9 PersonalSettingsDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d3e9 |
| Name | PersonalSettingsDialogInitialize |
| Range | 0x45d3e9-0x45d51a 305 sha256:d70ddb572b6cdacd56a5b18bb7277520d87921484cbf8419b8f86f61d83f2081 |
| System | 13 |
| File | 13_interface/0x45d3e9_PersonalSettingsDialogInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 2023 |
| Rules | F37.10 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Personal Settings dialog 13100) |
| Returns | none (eax holds the result of 0x441339) |
| Reads | 0x47fac8:u32 Force Small Sprites; 0x47facc:u32 Video Playback On; 0x47fad0:u32 Background Music On; 0x47fad4:u32 Sound Effects On; 0x47fad8:u32 Settlement Detail (0 to 4); 0x47fadc:u32 Use Enlarged Talking Heads; 0x47fae0:u32 Use Large Cinematics; 0x47fae4:u32 setting of control 0x12 (no such control in the template); 0x47fae8:u32 Video Subtitles On; 0x47faec:u32 Balloon Help Enabled; 0x57f610-0x57f638:u32 the working copy just written (read back for the buttons) |
| Writes | 0x57f610-0x57f638:u32 working copy of the settings, 10 entries: 0x57f610 Settlement Detail, 0x57f614 Video Playback On, 0x57f618 Background Music On, 0x57f61c Sound Effects On, 0x57f620 Video Subtitles On, 0x57f624 Balloon Help Enabled, 0x57f628 Use Enlarged Talking Heads, 0x57f62c setting of control 0x12, 0x57f630 Force Small Sprites, 0x57f634 Use Large Cinematics |
| Random | none |
| Calls | 0x465a61; 0x465a31; 0x4659e3; 0x4659d7; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x45d73c PersonalSettingsDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

Opens the Personal Settings dialog 13100 (spec F37.10 .409912): puts the volume readout procedure 0x45d30b on controls 29 and 30, copies the ten interface settings into the working copy 0x57f610-0x57f637, checks the boxes from that copy (11 Sound Effects, 12 Background Music, 13 Video Playback, 14 Subtitles, 15 Balloon Help, 16 Enlarged Talking Heads, 17 Large Cinematics, 19 Force Small Sprites, and 0x12, which the template does not have) and the detail radio button 24 + detail of 24 to 28, then places the dialog centered in the upper third.

## How it is used

Called by the dialog procedure 0x45d73c when the dialog opens; the commands routine 0x45d51a copies the working copy back on OK.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x45d3e9-0x45d3ec
ptr dialog = argument 1     # the Personal Settings dialog 13100 ; 0x45d3ed
SetWindowLongA 0x465a31(GetDlgItem 0x465a61(dialog, 0x1d), -4, 0x45d30b)     # control 29, the volume readout beside Background Music (UI dialog 13100 table), gets procedure 0x45d30b ; 0x45d3f0-0x45d400
SetWindowLongA 0x465a31(GetDlgItem 0x465a61(dialog, 0x1e), -4, 0x45d30b)     # control 30, the volume readout beside Sound Effects, gets procedure 0x45d30b ; 0x45d405-0x45d415
# the working copy of the settings, 0x57f610-0x57f637
u32[0x57f610] working Settlement Detail = u32[0x47fad8] Settlement Detail     # 0 to 4 ; 0x45d41a-0x45d41f
u32[0x57f614] working Video Playback On = u32[0x47facc] Video Playback On ; 0x45d424-0x45d429
u32[0x57f618] working Background Music On = u32[0x47fad0] Background Music On ; 0x45d42e-0x45d433
u32[0x57f61c] working Sound Effects On = u32[0x47fad4] Sound Effects On ; 0x45d438-0x45d43d
u32[0x57f620] working Video Subtitles On = u32[0x47fae8] Video Subtitles On ; 0x45d442-0x45d447
u32[0x57f624] working Balloon Help Enabled = u32[0x47faec] Balloon Help Enabled ; 0x45d44c-0x45d451
u32[0x57f628] working Use Enlarged Talking Heads = u32[0x47fadc] Use Enlarged Talking Heads ; 0x45d456-0x45d45b
u32[0x57f62c] working setting of control 0x12 = u32[0x47fae4] setting of control 0x12     # the template has no control 0x12 ; 0x45d460-0x45d465
u32[0x57f630] working Force Small Sprites = u32[0x47fac8] Force Small Sprites ; 0x45d46a-0x45d46f
u32[0x57f634] working Use Large Cinematics = u32[0x47fae0] Use Large Cinematics ; 0x45d474-0x45d479
CheckDlgButton 0x4659e3(dialog, 0xb, u32[0x57f61c])     # Sound Effects On ; 0x45d47e-0x45d487
CheckDlgButton 0x4659e3(dialog, 0xc, u32[0x57f618])     # Background Music On ; 0x45d48c-0x45d495
CheckDlgButton 0x4659e3(dialog, 0xd, u32[0x57f614])     # Video Playback On ; 0x45d49a-0x45d4a3
CheckDlgButton 0x4659e3(dialog, 0x12, u32[0x57f62c])     # no such control: does nothing ; 0x45d4a8-0x45d4b1
CheckDlgButton 0x4659e3(dialog, 0xe, u32[0x57f620])     # Video Subtitles On ; 0x45d4b6-0x45d4bf
CheckDlgButton 0x4659e3(dialog, 0xf, u32[0x57f624])     # Balloon Help Enabled ; 0x45d4c4-0x45d4cd
CheckDlgButton 0x4659e3(dialog, 0x10, u32[0x57f628])     # Use Enlarged Talking Heads ; 0x45d4d2-0x45d4db
CheckDlgButton 0x4659e3(dialog, 0x13, u32[0x57f630])     # Force Small Sprites ; 0x45d4e0-0x45d4e9
CheckDlgButton 0x4659e3(dialog, 0x11, u32[0x57f634])     # Use Large Cinematics ; 0x45d4ee-0x45d4f7
CheckRadioButton 0x4659d7(dialog, 0x18, 0x1c, u32[0x57f610] + 0x18)     # detail radio buttons 24 (No Detail) to 28 (High) ; 0x45d4fc-0x45d50a
DialogPlaceCenteredUpperThird 0x441339(dialog)               ; 0x45d50f-0x45d510
frame pop ebx; pop ebp; ret 4                                ; 0x45d515-0x45d517
```
