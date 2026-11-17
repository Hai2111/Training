# V9 Codex candidate — independent review

Source main SHA256: 9bbb6469cd6b1778f51d0006be7fc783ac7739b1f45305370d9bba9667f5c016
Rulebook pin: 6fec72f5efda069975bf50e7b56559aaa2f92e8c
Status: REJECT_FINAL_GEOMETRY
Placement iterations: 1
KiCad version: 10.0.4-10.0.4~ubuntu25.10.1
V8 not used as base; V6 is comparison only.
500 mA total USB limit is NOT actual measured LED channel load. D1 MPN unresolved.
No original PCB was changed.

## Placement and P1 gating

| Iteration | Moved footprints | Courtyard errors | P1 body conflicts | State |
|---|---:|---:|---:|---|
| 1 | 7 | 0 | 0 | P1_PASS |

## Routed length on all nets (mm): main vs V6 vs V9

| Net | main | V6 | V9 | V9 B.Cu hops |
|---|---:|---:|---:|---|
| /+5V | 59.983 | 90.508 | 53.951 | [] |
| /CC1 | 2.334 | 2.4 | - | - |
| /CC2 | 13.358 | 9.639 | - | - |
| /GATE_B | 14.586 | 10.055 | - | - |
| /GATE_G | 21.922 | 4.11 | - | - |
| /GATE_R | 4.314 | 4.314 | - | - |
| /GND | 112.737 | 16.948 | 16.589 | [] |
| /LED_B | 16.79 | 6.061 | 6.061 | [] |
| /LED_G | 6.914 | 6.969 | 7.027 | [] |
| /LED_R | 8.217 | 7.644 | 8.302 | [] |
| /NRST | 11.763 | 15.922 | 12.391 | [10.804] |
| /PWM_B | 12.167 | 9.723 | - | - |
| /PWM_G | 1.591 | 36.768 | - | - |
| /PWM_R | 5.043 | 5.043 | - | - |
| /SWIM | 3.812 | 3.812 | 5.421 | [2.552] |
| /UART_RX | 19.167 | 25.613 | 17.817 | [11.409] |
| /UART_TX | 17.835 | 20.813 | 18.992 | [12.841] |
| /USB_DM | 14.653 | 21.233 | 14.601 | [9.177] |
| /USB_DP | 12.921 | 18.706 | 13.448 | [6.918] |
| /V3 | 2.409 | 2.409 | - | - |
| /VCAP | 1.914 | 1.934 | - | - |

## Final validation

SEE results.json and independent_check.txt.
Unmeasured LED current, D1 MPN, local Windows owner source revision and KiCad 10.0.4 exact version remain unresolved.
No promotion to main or LayoutRule without owner approval.
