# 0x430296 StepLabelDoNothing
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430296 |
| Name | StepLabelDoNothing |
| Range | 0x430296-0x43029d 7 sha256:fa19148f285d5af720083cf08173cfb925f6e4c830afa1b00f24797b69a92a9e |
| System | 2 |
| File | 02_turn_flow/0x430296_StepLabelDoNothing.md |
| Status | written |
| Build order | 0 |
| Tracker | 1026 |
| Rules | Formulas 23 |
| Arguments | stdcall ret 4; label:ptr@[ebp+8] (text of the developers' step label, such as 'L-1' or '0.1'; not read) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4404a9 EconomyStepOfTurn; 0x442dd1 MainRoutineAndTurnLoop; 0x443935 RequiredMaterialsCollectAndPay; 0x4440a0 MaterialCollectByShipping |
| Data | none |
| Tests |  |

## What it does

Does nothing: it takes the developers' step label text ("0.1" to "23" in the turn loop, "L-1" to "L-17" in the economy step) and returns at once, removing the 4-byte argument.

## How it is used

Called before each step of the turn loop (0x442dd1) and before each pass of the economy step (0x4404a9); the labels name the steps in the spec (F23.2, F23.5) and are kept in the callers' pseudocode.

## Pseudocode

```
frame push ebp; mov ebp, esp     # the argument, the step label text, is not read ; 0x430296-0x430297
frame pop ebp; ret 4     # returns at once; the stack is left as it was     ; 0x430299-0x43029a
```
