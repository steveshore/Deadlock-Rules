# 0x455908 WaitingForGameDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455908 |
| Name | WaitingForGameDialogInitialize |
| Range | 0x455908-0x45595f 87 sha256:6f288fc3f2d0710df87827524a91dc2b72765ead4252eaea745e124293fe2897 |
| System | 13 |
| File | 13_interface/0x455908_WaitingForGameDialogInitialize.md |
| Status | written |
| Build order | 3 |
| Tracker | 1898 |
| Rules | UI U1.2 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Waiting for Game box, template 10400, modeless) |
| Returns | none (eax is left holding the result of the last call) |
| Reads | 0x4a1330:ptr text "Waiting for Game"; 0x4a1334:ptr text "Deadlock is waiting for the master computer to start the game."; 0x4b4cac:u32 MPLAYER mode |
| Writes | none (the box changes through the Windows calls) |
| Random | none |
| Calls | 0x465a61; 0x4659c5; 0x465aaf; 0x465a55; 0x411148 WaitingForGameDialogMplayerTimerStart; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x4559b6 WaitingForGameDialogProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Sets up the modeless Waiting for Game box (template 10400): removes OK (1) and Shut Down (10), sets the title and text 8, starts the one-second countdown 0x411148 under Mplayer, and centers the box.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x455908-0x45590b
u32 dialog = argument 1 ; 0x45590c
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 1))     # OK ; 0x45590f-0x455918
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 10))     # the Shut Down check box ; 0x45591d-0x455926
SetWindowTextA 0x465aaf(dialog, u32[0x4a1330] "Waiting for Game")     # title ; 0x45592b-0x455932
SetDlgItemTextA 0x465a55(dialog, 8, u32[0x4a1334] "Deadlock is waiting for the master computer to start the game.")     # text 8 ; 0x455937-0x455940
if u32[0x4b4cac] mplayer_mode != 0 ; 0x455945-0x45594c
    WaitingForGameDialogMplayerTimerStart 0x411148(dialog)     # no system menu, 1-second timer 2, Cancel renamed "Quit Game" ; 0x45594e-0x45594f
end
DialogPlaceCenteredUpperThird 0x441339(dialog) ; 0x455954-0x455955
frame pop ebx; pop ebp; ret 4 ; 0x45595a-0x45595c
```
