# 0x4300a3 PanelXenoCustomWindowProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4300a3 |
| Name | PanelXenoCustomWindowProcedure |
| Range | 0x4300a3-0x4300dd 58 sha256:b6b7531f105c3568dcf4624b2fc27ec8cd798b71d7cf210254561661499d723b |
| System | 13 |
| File | 13_interface/0x4300a3_PanelXenoCustomWindowProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 1021 |
| Rules | UI U2.3; UI U3 |
| Arguments | stdcall ret 0x10; window:ptr@[ebp+8] (a panel window of the class XenoCustom); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (only passed on); long_parameter:u32@[ebp+0x14] (only passed on) |
| Returns | i32@eax 1 for WM_PAINT and WM_ERASEBKGND; else the result of DefWindowProcA |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x42ff18 PanelXenoCustomWindowPaint; 0x4659cb |
| Called by | ptr in 0x4408e1; export @CustomWnd$qpvuiuil |
| Data | dialogs.json#custom_classes |
| Tests |  |

## What it does

Window procedure of the class XenoCustom (framed panels in dialogs): WM_PAINT draws the panel (0x42ff18), WM_ERASEBKGND is answered with 1 and draws nothing, and every other message goes to the Windows default handling.

## How it is used

Registered by 0x4408e1 MainWindowClassesRegister; exported as @CustomWnd.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4300a3-0x4300a4
u32 message = argument 2     # Windows message number        ; 0x4300a6
ptr window = argument 1                                      ; 0x4300a9
if message == 0xf     # WM_PAINT                             ; 0x4300ac-0x4300b1
    PanelXenoCustomWindowPaint 0x42ff18(window)              ; 0x4300bf-0x4300c0
    return 1                                                 ; 0x4300c5-0x4300ca
else if message == 0x14     # WM_ERASEBKGND (message - 0xf - 5) ; 0x4300b3-0x4300b6
    return 1     # nothing is erased: WM_PAINT tiles the whole area ; 0x4300b8-0x4300bd
end
return DefWindowProcA 0x4659cb(window, message, argument 3, argument 4)     # the Windows default handling ; 0x4300cc-0x4300d4
frame pop ebp; ret 0x10                                      ; 0x4300d9-0x4300da
```
