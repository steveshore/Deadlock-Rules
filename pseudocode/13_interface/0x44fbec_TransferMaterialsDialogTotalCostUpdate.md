# 0x44fbec TransferMaterialsDialogTotalCostUpdate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44fbec |
| Name | TransferMaterialsDialogTotalCostUpdate |
| Range | 0x44fbec-0x44fc4d 97 sha256:d7fbac4a99ae2251ff204a7bc081d91068f38e7fd7ba977d40c373eb19c56bdb |
| System | 13 |
| File | 13_interface/0x44fbec_TransferMaterialsDialogTotalCostUpdate.md |
| Status | written |
| Build order | 0 |
| Tracker | 1772 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window handle of the Transfer Materials dialog 14100) |
| Returns | u32@eax the total cost shown (no caller reads it) |
| Reads | 0x57e494:u32 shipping price per unit; 0x57e49c:ptr source territory record; 0x57e4a0:ptr target territory record; source and target territory + 0x20 (u8 owner) |
| Writes | GetDlgItemInt's success flag (ebp-0x4, not read) |
| Random | none |
| Calls | 0x465977; 0x465a5b |
| Called by | 0x44fc4d TransferMaterialsDialogCommand; 0x44fd5f TransferMaterialsDialogInitialize |
| Data | dialogs.json |
| Tests |  |

## What it does

Recomputes Total Cost (control 12) of the Transfer Materials dialog and returns it: the amount (control 10) times the shipping price per unit when the source and target territories have the same owner, else the amount times (the offered price, control 11, plus the shipping price per unit). The numbers are read and shown unsigned and the product keeps its lower 32 bits.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi       ; 0x44fbec-0x44fbf1
ptr dialog = argument 1                                          ; 0x44fbf2
// local [ebp-4] receives GetDlgItemInt's success flag (not read)
u32 total = GetDlgItemInt 0x465977(dialog, 10, address of local_0x4, 0)     # the amount edit, read unsigned; 0 when it holds no number ; 0x44fbf5-0x44fc03
if u8[u32[0x57e49c] source_territory + 0x20] == u8[u32[0x57e4a0] target_territory + 0x20]     # the same owner: a transfer ; 0x44fc05-0x44fc16
    total = total * u32[0x57e494] shipping_price_per_unit     # lower 32 bits kept ; 0x44fc18-0x44fc1f
else
    total = (GetDlgItemInt 0x465977(dialog, 11, address of local_0x4, 0) + u32[0x57e494]) * total     # a sale: (price edit, read unsigned, + shipping price per unit) x amount; lower 32 bits kept ; 0x44fc21-0x44fc37
end
SetDlgItemInt 0x465a5b(dialog, 12, total, 0)     # Total Cost, shown unsigned ; 0x44fc39-0x44fc3f
return total                                                     ; 0x44fc44
frame pop esi; pop ebx; pop ecx; pop ebp; ret 4                  ; 0x44fc46-0x44fc4a
```
