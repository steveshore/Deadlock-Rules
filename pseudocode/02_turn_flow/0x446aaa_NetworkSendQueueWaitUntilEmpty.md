# 0x446aaa NetworkSendQueueWaitUntilEmpty
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446aaa |
| Name | NetworkSendQueueWaitUntilEmpty |
| Range | 0x446aaa-0x446ac6 28 sha256:e46db243268a15ed0be3cd95da461f646fd38fb2b80aa016f4fb8b06a4bd3bc1 |
| System | 2 |
| File | 02_turn_flow/0x446aaa_NetworkSendQueueWaitUntilEmpty.md |
| Status | written |
| Build order | 3 |
| Tracker | 1563 |
| Rules | Appendix: All actions are commands |
| Arguments | cdecl; none |
| Returns | none (eax is left holding the nonzero result of IsNetQueueEmpty) |
| Reads | 0x574964:ptr network library IsNetQueueEmpty; 0x574930:ptr network library ComService |
| Writes | none (what ComService and the message pump 0x4411b8 change) |
| Random | none |
| Calls | indirect@0x446aaf; 0x4411b8 WaitLoopMessagePump; indirect@0x446aba |
| Called by | 0x440fac GameCloseAndResourcesFree; 0x4423ce NetworkSynchronizationWaitLoop; 0x446ac6 SendNetworkSaveBlock; 0x446dd6 NetworkSessionDropPlayer; 0x4551f4 SaleOfferSellerDialogProcedure; 0x45541a SaleOfferBuyerDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Waits until the network library's send queue is empty: as long as IsNetQueueEmpty returns 0 it runs the library's ComService and then the message pump 0x4411b8; the test comes first, so with an empty queue it does nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                      ; 0x446aaa-0x446aab
# the loop is tested first: the jump at 0x446aad goes straight to the test
while (i32 queue_empty = call through u32[0x574964] IsNetQueueEmpty()) == 0     # network library: 0 while sent capsules still wait ; 0x446aad, 0x446aba-0x446ac2
{
    call through u32[0x574930] ComService()     # network library service routine ; 0x446aaf
    WaitLoopMessagePump 0x4411b8()     # the message pump: handles the window messages waiting ; 0x446ab5
}
frame pop ebp; ret     # eax is left holding the nonzero result of IsNetQueueEmpty ; 0x446ac4-0x446ac5
```
