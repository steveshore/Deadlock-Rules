# 0x4111c7 LandingDialogMplayerQuitGameRestyle
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4111c7 |
| Name | LandingDialogMplayerQuitGameRestyle |
| Range | 0x4111c7-0x4111fc 53 sha256:130d7ed657ff1c7672e6a687886de9b377ae8df5f6a4f38345840df777caf34b |
| System | 13 |
| File | 13_interface/0x4111c7_LandingDialogMplayerQuitGameRestyle.md |
| Status | written |
| Build order | 0 |
| Tracker | 449 |
| Rules | UI U1.2 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Select Your Landing Site box) |
| Returns | none |
| Reads | 0x47038b:text 'Quit Game' (address passed only); the window's style |
| Writes | the window's style (WS_SYSMENU cleared); the text of control 2 |
| Random | none |
| Calls | 0x465935; 0x465a31; 0x465a61; 0x465aaf |
| Called by | 0x45c91e LandingDialogInitialize |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

Under Mplayer, takes the system menu off the Select Your Landing Site box and renames its Cancel button (2) 'Quit Game'.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4111c7-0x4111ca
ptr dialog = argument 1                                      ; 0x4111cb
u32 style = GetWindowLongA 0x465935(dialog, -16)     # -16: the window's style ; 0x4111ce-0x4111d1
SetWindowLongA 0x465a31(dialog, -16, style & 0xfff7ffff)     # clears 0x80000 WS_SYSMENU: no system menu, no close box ; 0x4111d6-0x4111df
SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(dialog, 2), 0x47038b "Quit Game")     # control 2, Cancel; it stays enabled ; 0x4111e4-0x4111f2
frame pop ebx; pop ebp; ret 4                                ; 0x4111f7-0x4111f9
```
