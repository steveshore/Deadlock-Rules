# 0x4111fc WorldBuildingProgressDialogMplayerCancelRemove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4111fc |
| Name | WorldBuildingProgressDialogMplayerCancelRemove |
| Range | 0x4111fc-0x41122c 48 sha256:535e759e2a9f0a089a90ab17b84d044e6142c968bd4b4351a829cc6c12db3e84 |
| System | 13 |
| File | 13_interface/0x4111fc_WorldBuildingProgressDialogMplayerCancelRemove.md |
| Status | written |
| Build order | 0 |
| Tracker | 450 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Approaching Gallius IV world-building box, template 9850) |
| Returns | none |
| Reads | the window's style |
| Writes | the window's style (WS_SYSMENU cleared) |
| Random | none |
| Calls | 0x465935; 0x465a31; 0x465a61; 0x4659c5 |
| Called by | 0x457b5c WorldBuildingProgressDialogProcedure |
| Data | dialogs.json#dialogs.9850 |
| Tests |  |

## What it does

Under Mplayer, takes the system menu off the Approaching Gallius IV world-building box (9850) and destroys its Cancel button (2).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x4111fc-0x4111ff
ptr dialog = argument 1                                      ; 0x411200
u32 style = GetWindowLongA 0x465935(dialog, -16)     # -16: the window's style ; 0x411203-0x411206
SetWindowLongA 0x465a31(dialog, -16, style & 0xfff7ffff)     # clears 0x80000 WS_SYSMENU: no system menu, no close box ; 0x41120b-0x411214
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 2))     # control 2, Cancel ; 0x411219-0x411222
frame pop ebx; pop ebp; ret 4                                ; 0x411227-0x411229
```
