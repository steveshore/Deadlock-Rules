# 0x4211d7 PictureWindowMouseMessageToParentPost
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4211d7 |
| Name | PictureWindowMouseMessageToParentPost |
| Range | 0x4211d7-0x4211f7 32 sha256:5676dcf1198dee35c896d9e38ce6305a891e4c098a08bd7c7537f3a8e575d793 |
| System | 13 |
| File | 13_interface/0x4211d7_PictureWindowMouseMessageToParentPost.md |
| Status | written |
| Build order | 0 |
| Tracker | 732 |
| Rules | UI U2 |
| Arguments | stdcall ret 0xc; window:ptr@[ebp+8]; message:u32@[ebp+0xc] (the mouse message number, 0x201 to 0x206); click_point:u32@[ebp+0x10] (the mouse message's lParam) |
| Returns | none |
| Reads | none |
| Writes | none (the message is posted to the parent window) |
| Random | none |
| Calls | 0x465a79; 0x465a97 |
| Called by | 0x4211f7 OffScreenPictureWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Posts a mouse message of a picture window (class XenoWinG) to its parent window as message 0x1A0A, with the original message number as wParam and the click point as lParam.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4211d7-0x4211d8
PostMessageA 0x465a97(GetParent 0x465a79(argument 1), 0x1a0a, argument 2, argument 3)     # 0x1a0a: the game's own map or picture mouse message; its wParam is the original message number, its lParam the click point ; 0x4211da-0x4211ee
frame pop ebp; ret 0xc                                       ; 0x4211f3-0x4211f4
```
