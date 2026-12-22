# 0x43b9d9 HelpDialogOpenAtEntry
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b9d9 |
| Name | HelpDialogOpenAtEntry |
| Range | 0x43b9d9-0x43ba67 142 sha256:e3b00396e7480858e053faae21a4352886fe5a0cfb22e3ee42e1ff938da759ac |
| System | 13 |
| File | 13_interface/0x43b9d9_HelpDialogOpenAtEntry.md |
| Status | written |
| Build order | 5 |
| Tracker | 1277 |
| Rules | F37.3 |
| Arguments | stdcall ret 0xc; parent_window:u32@[ebp+8] (owner window of the dialog: the main window 0x4dd8c4 or the calling dialog); topic:i32@[ebp+0xc] (0 to 11, or -1 for the root); entry:i32@[ebp+0x10] (place among the topic's children, or -1 for the topic itself; not read when topic is -1) |
| Returns | i32@eax the result of DialogBoxParamA for dialog 10300 (-1 when it cannot be made); no caller reads it |
| Reads | 0x4dd8bc:u32 program instance handle; 0x47efd4:help entry the 12 topic entries (28 bytes each; their address is passed); 0x47efe2:ptr topic entry +0xe children (the topic's first child entry, indexed by topic x 28); 0x47f124:help entry the root 'On-Line Help System' (its address is passed) |
| Writes | none |
| Random | none |
| Calls | 0x430a1d PointerPictureRemove; 0x465ab5 |
| Called by | 0x425b7d MapAreaPointerRightButtonDown; 0x42654e SkirineenInformationPurchaseDialogCommand; 0x42697a SkirineenResourceTradeDialogCommand; 0x4275ed SkirineenTechnologyPurchaseApply; 0x427824 SkirineenTechnologyDialogCommand; 0x427d5b SkirineenMercenaryDialogCommand; 0x4336f6 TerritoryMoraleDialogProcedure; 0x435a8b HelpButtonCommand; 0x4366e5 EventMessageDialogProcedure; 0x444b09 MainWindowCommand; 0x44c40b ToolbarPointerRightButtonDown; 0x458e2c EventLogDialogCommand; 0x45a458 MessageBoxCommand; 0x45af0f ResearchDialogCommand; 0x45bb67 RaceDialogCommand; 0x45c074 SelectBuildingDialogCommand; 0x45ca25 LandingDialogCommand; 0x45d02e SendMessageDialogCommand; 0x45dd65 SkirineenMarketDialogCommand; 0x45e517 SetTaxRatesDialogCommand |
| Data | none |
| Tests |  |

## What it does

Opens the modal Deadlock Help dialog 10300 (spec F37.3, procedure 0x43b971) at one entry of the help tree: the root when topic is -1, the topic's own entry when entry is -1, else child number entry of that topic; neither number is range-tested. It first drops any picture on the pointer without its drop routine (0x430a1d), since the help shows its pictures in the shared frame buffer.

## How it is used

It is the only way into the help: the Help menu items 900 to 912 and F1 through the command switch 0x444b09, the toolbar Help button 0x435a8b and the right-click help of the map area 0x425b7d (both F37.7), the Advice buttons of the Skirineen dialogs (0x42654e, 0x42697a, 0x4275ed, 0x427824, 0x427d5b), Select Building 0x45c074 and the other dialogs in Called by, and the toolbar's help for the button under a point 0x44c40b (Interface topic, at the entry the button's record names).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x43b9d9-0x43b9de
i32 entry = argument 3     # place among the topic's entries, or -1 for the topic itself ; 0x43b9df
i32 topic = argument 2     # 0 to 11, or -1 for the root  ; 0x43b9e2
u32 parent_window = argument 1                               ; 0x43b9e5
PointerPictureRemove 0x430a1d()     # a picture on the pointer is dropped without its drop routine ; 0x43b9e8
if topic == -1                                               ; 0x43b9ed-0x43b9f0
    ptr help_entry = 0x47f124     # the root, "On-Line Help System"; entry is not read ; 0x43b9f2
    i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program instance, 10300 (0x283c), parent_window, dialog procedure 0x43b971, help_entry) ; 0x43b9f7-0x43ba08, 0x43ba0d
else
    if entry == -1                                           ; 0x43ba0f-0x43ba12
        help_entry = 0x47efd4 + topic * 0x1c     # the topic's own 28-byte entry, no range test ; 0x43ba14-0x43ba17
        result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program instance, 10300 (0x283c), parent_window, dialog procedure 0x43b971, help_entry) ; 0x43ba1d-0x43ba2f, 0x43ba34
    else
        ptr children = ptr[0x47efe2 + topic * 0x1c]     # the topic's children (topic entry +0xe) ; 0x43ba36-0x43ba3d
        help_entry = children + entry * 0x1c     # no range test ; 0x43ba44-0x43ba47
        result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program instance, 10300 (0x283c), parent_window, dialog procedure 0x43b971, help_entry) ; 0x43ba49-0x43ba5b
    end
end
return result                                                    ; 0x43ba64
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc     # returns the dialog's result in eax ; 0x43ba60-0x43ba64
```
