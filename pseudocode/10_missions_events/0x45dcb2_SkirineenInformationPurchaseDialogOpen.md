# 0x45dcb2 SkirineenInformationPurchaseDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45dcb2 |
| Name | SkirineenInformationPurchaseDialogOpen |
| Range | 0x45dcb2-0x45dd65 179 sha256:ffee4d1d89c6aa2394767e4dac5337f8011aa78b5c020e75c31f5a3aa1aec43c |
| System | 10 |
| File | 10_missions_events/0x45dcb2_SkirineenInformationPurchaseDialogOpen.md |
| Status | written |
| Build order | 24 |
| Tracker | 2039 |
| Rules | Skirineen prices (.79735) |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the black market dialog 13000, parent of the selection dialog) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x47fa78:ptr local player record (+ 0xc i32 credits); 0x4a12a0:u32 pointer to the title 'Insufficient Funds'; 0x4a12a4:u32 pointer to the format 'Territory information costs %d credits. You cannot afford our price. ...'; 0x4a12a8:u32 pointer to the title 'No Valid Targets'; 0x4a12ac:u32 pointer to the text 'You have seen the entire planet! There are no new territories to report on.'; 0x4dd8bc:u32 program handle; 0x481bec:message box frame record (16 bytes; the address is passed to 0x45a5fc); 0x481b2c:message box frame record (16 bytes; the address is passed to 0x45a5fc) |
| Writes | 0x57f63c:u32 purchase-made flag of the market visit = 1 (cleared by the dialog initialization 0x45dec3, also set at 0x4278fa and 0x427ef3; no instruction reads it) |
| Random | none |
| Calls | 0x461e8c; 0x45a5fc MessageBoxShow; 0x465ab5; 0x44632e SendSkirineenInformationPurchase; 0x44c27b ToolbarReadoutsRefresh |
| Called by | 0x45dd65 SkirineenMarketDialogCommand |
| Data | dialogs.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

The Spy Report button of the black market (spec .79735): with fewer than 25 local credits (signed) shows 'Insufficient Funds' with the price 25; otherwise opens the Skirineen Spy Report Selection dialog 9875 (procedure 0x426593): -1 (no territory below seen level 3) shows 'No Valid Targets', -2 (canceled) does nothing, and a territory number sets the purchase-made flag, buys the information with 0x44632e (command 44, then the purchase here) and refreshes the local player's readouts (0x44c27b).

## How it is used

Called by the black market dialog's command routine 0x45dd65 for command 11, after the video window is closed (0x4542a7); afterwards that routine plays Skirineen situation 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx     # 256-byte local text buffer ; 0x45dcb2-0x45dcbb
if i32[u32[0x47fa78] + 0xc] < 25 (signed)     # the local player's credits ; 0x45dcbc-0x45dcc5
{
    call 0x461e8c(address of text[0x100], u32[0x4a12a4], 25)     # sprintf, cdecl: "Territory information costs %d credits. You cannot afford our price. ..." ; 0x45dcc7-0x45dcdb
    MessageBoxShow 0x45a5fc(u32[0x4a12a0], address of text, 4, 0, 0x481bec)     # message box "Insufficient Funds", buttons 4, no advice, frame 0x481bec; then to the exit ; 0x45dcde-0x45dcf9
}
else
{
    i32 territory_number = DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x2693, argument 1, 0x426593, 0)     # argument 1 = the window of the black market dialog 13000, the parent; dialog 9875, the Skirineen Spy Report Selection, procedure 0x426593: the territory chosen, -1 when none is left below seen level 3, -2 when canceled ; 0x45dcfb-0x45dd15
    if territory_number == -1                                         ; 0x45dd17-0x45dd1a
    {
        MessageBoxShow 0x45a5fc(u32[0x4a12a8], u32[0x4a12ac], 4, 0, 0x481b2c)     # message box "No Valid Targets": "You have seen the entire planet! ..."; then to the exit ; 0x45dd1c-0x45dd36
    }
    else if territory_number != -2     # -2: canceled, nothing    ; 0x45dd38-0x45dd3b
    {
        u32[0x57f63c] = 1     # purchase-made flag of this market visit (nothing reads it) ; 0x45dd3d
        SendSkirineenInformationPurchase 0x44632e(u32[0x47fa78], territory_number)     # command 44, then the purchase here ; 0x45dd47-0x45dd4e
        ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78])     # refresh the local player's readouts ; 0x45dd53-0x45dd59
    }
}
frame pop ebx; mov esp, ebp; pop ebp; ret 4                           ; 0x45dd5e-0x45dd62
```
