# Bằng chứng từ thiết kế tham chiếu độc lập bên ngoài

Mục đích: ngưỡng chấm trong `refkit/limits.json` và các quyết định trong `refdesigns/` phải dựa trên **CAD gốc đo được**, không dựa trên ảnh sản phẩm hay cảm tính.
Mọi con số dưới đây do `refkit/measure_ref.py` đo trực tiếp trên file `.kicad_pcb` của bên thứ ba, đúng commit ghi trong `sources.json`.
CAD của họ **không** được chép vào repo này; chỉ có số đo (`*.measure.json`, `geometry.json`, `pairs.json`, `ground.json`, `flow.json`, `room.json`, `stitch.json`), URL, commit, SHA256 và giấy phép. Đo lại: `python -m refkit.fetch_refs --check`.

## Nguồn

| Repo | Commit (ngày) | File PCB | KiCad | Lớp đồng | Board mm | Giấy phép | Dùng cho |
|---|---|---|---|---|---|---|---|
| [easybe/ez-uart-adapter](https://github.com/easybe/ez-uart-adapter/tree/c441e3ba0a219c965a3a5a8f8d772ababef98590) | `c441e3ba0a` (2026-10-07) | `ez-uart-adapter.kicad_pcb` | 20260206 | 2 | 45.0 x 15.0 | CERN Open Hardware Licence Version 2 - Weakly Reciprocal | USB-C + USBLC6-2SC6 + AP2112K-3.3 + CH340C (SOIC-16) + AO3401A; 2 lớp, zone GND trên B.Cu. Gần nhất với T10/T14/T24/T25/T28. |
| [HeyPCB/esp32-s3-devkit](https://github.com/HeyPCB/esp32-s3-devkit/tree/4b01b335b4ec1e0c9e189e1b368ceb6301be8c96) | `4b01b335b4` (2026-10-15) | `esp32-s3-devkit.kicad_pcb` | 20260206 | 4 | 31.0 x 64.0 | MIT License | HRO TYPE-C-31-M-12 + ESP32-S3-WROOM-1 + AMS1117-3.3 + USBLC6-2SC6; 4 lớp. Dùng cho T09/T13/T21/T22. |
| [Sleepdealr/RP2040-designguide](https://github.com/Sleepdealr/RP2040-designguide/tree/a9afaa2ea5ee9d859ef126d919c607737a75eb30) | `a9afaa2ea5` (2023-02-13) | `PCB/RP2040-Guide.kicad_pcb` | 20211014 | 2 | 45.21 x 93.42 | MIT License | HRO TYPE-C-31-M-12 + USBLC6-2SC6 + CC 5.1k; 2 lớp, tài liệu hướng dẫn thiết kế được dùng rộng rãi. Dùng cho T01–T03. |
| [OLIMEX/ESP32-S3-DevKit-LiPo](https://github.com/OLIMEX/ESP32-S3-DevKit-LiPo/tree/98e62ae2b9b1e52448ec585089730defb45ba869) | `98e62ae2b9` (2026-06-15) | `HARDWARE/ESP32-S3-DevKit-LiPo_Rev_B/ESP32-S3-DevKit-LiPo_Rev_B.kicad_pcb` | 20171130 | 2 | 27.94 x 55.88 | GNU GENERAL PUBLIC LICENSE | Sản phẩm thương mại của Olimex: ESP32-S3-WROOM-1, 2 cổng USB-C, CH340X; 2 lớp. Dùng cho T21–T23, T27. |
| [skot/bitaxe](https://github.com/skot/bitaxe/tree/942bbd97aab09b12d826c6e82c64f3fb91246c4c) | `942bbd97aa` (2025-04-04) | `bitaxeUltra.kicad_pcb` | 20221018 | 4 | 56.54 x 99.76 | CERN Open Hardware Licence Version 2 - Strongly Reciprocal | bitaxeUltra: ESP32-S3-WROOM-1 + USB-C (GCT USB4105); 4 lớp. |
| [TLDR-Electronics/STM8S003F3_PCB_Breakout_and_C_examples](https://github.com/TLDR-Electronics/STM8S003F3_PCB_Breakout_and_C_examples/tree/f9e07dc972553364f64f204e0351ce0e939eca3a) | `f9e07dc972` (2020-08-21) | `hardware/STM8S003F3.kicad_pcb` | 20171130 | 2 | 26.42 x 18.8 | MIT License | STM8S003F3P TSSOP-20 + AMS1117-3.3; 2 lớp, zone GND hai mặt. Dùng cho T18–T20, T09. |
| [TG9541/stm8s001rs485](https://github.com/TG9541/stm8s001rs485/tree/fe84b459e16c10dad60d0bea8b5c1b21dbaab221) | `fe84b459e1` (2023-02-01) | `stm8s001rs485.kicad_pcb` | 20171130 | 2 | 33.34 x 6.35 | MIT License | STM8S001 + SP3485 SOIC-8; 2 lớp, không zone. Dùng cho T38. |
| [W8LID/RS-485-FW](https://github.com/W8LID/RS-485-FW/tree/0f73bd432719a29a387ab442106ff9ddcb7cd763) | `0f73bd4327` (2025-01-07) | `KiCad/FeatherWing_485.kicad_pcb` | 20171130 | 2 | 50.8 x 22.86 | Solderpad Hardware License v2.1 | FeatherWing RS-485: MAX3485 SOIC-8 + TVS; 2 lớp, zone GND hai mặt. Dùng cho T38/T39. |
| [SolderedElectronics/RS-485-Transceiver-breakout-hardware-design](https://github.com/SolderedElectronics/RS-485-Transceiver-breakout-hardware-design/tree/22fb2d67cd4cd06996c4f092d209308e0b192f56) | `22fb2d67cd` (2026-02-20) | `CAD/V1.0.0/RS-485_breakout.kicad_pcb` | 20211014 | 2 | 38.0 x 22.0 | The TAPR Open Hardware License | Sản phẩm thương mại của Soldered: breakout RS-485; 2 lớp. |
| [iNavFlight/hardware](https://github.com/iNavFlight/hardware/tree/5440cb3e6ce35cf39d9777c8eaf715e5cb52452f) | `5440cb3e6c` (2021-09-27) | `PowerSwitch/PowerSwitch.kicad_pcb` | 20171130 | 2 | 14.92 x 7.45 | không có file LICENSE trong repo | PowerSwitch: AO3400 + AO3401 SOT-23 với R gate; 2 lớp. Dùng cho T29/T36. Repo không có file LICENSE: chỉ ghi số đo, không sao chép CAD. |
| [joric/nrfmicro](https://github.com/joric/nrfmicro/tree/5ac390d9d133e781a46a9c9fe43880f4826422e0) | `5ac390d9d1` (2025-08-04) | `hardware/nrfmicro.kicad_pcb` | 20211014 | 2 | 18.06 x 33.29 | This is free and unencumbered software released into the public domain. | USB-C + AP2112K-3.3 + CC 5.1k; 2 lớp. Dùng cho T14. |
| [OLIMEX/ESP32-POE](https://github.com/OLIMEX/ESP32-POE/tree/deb38a377d50eadb04ddc7118a17a5ae58b1ee53) | `deb38a377d` (2026-09-16) | `HARDWARE/ESP32-PoE-hardware-revision-M2/ESP32-PoE_Rev_M2.kicad_pcb` | 20221018 | 4 | 28.0 x 80.0 | Apache License | Sản phẩm thương mại của Olimex, bản Rev M2: CH340X; 4 lớp. Chỉ dùng số liệu bề rộng track và cặp USB. |

Giới hạn: đây là các board mã nguồn mở, không phải tất cả đều là sản phẩm bán ra (Olimex và Soldered là thương mại). Phép đo là hình học thuần:
khe hở đồng–đồng tính theo hình chữ nhật bao của pad; `đường đồng` là đường ngắn nhất theo track cùng net (không tính đi qua zone).
Không có board nào trong số này được mở bằng KiCad để chạy DRC của chính nó: file từ KiCad 5–7 phải chuyển đổi mới chạy được, nên chưa làm.

## Tụ decoupling tại chân nguồn IC (`decoupling`: tốt ≤ 1.5, tối đa 3.0 mm; đường đồng tốt ≤ 3.0, tối đa 5.0 mm)

| Board | Linh kiện → pad đích | Chức năng | Khe đồng–đồng | Tâm–tâm | Đường đồng |
|---|---|---|---|---|---|
| ez-uart-adapter | C4 (100n) → U3.16 | CH340C VCC | 0.95 mm | 2.41 mm | 2.16 mm |
| ez-uart-adapter | C3 (100n) → U3.4 | CH340C V3 | 0.71 mm | 2.34 mm | qua zone/khác lớp |
| ESP32-S3-DevKit-LiPo | C2 (100nF/10V/10) → U3.10 | CH340X VCC | 0.91 mm | 1.49 mm | 1.65 mm |
| ESP32-S3-DevKit-LiPo | C7 (100nF/10V/10) → U4.2 | ESP32-S3-WROOM-1 3V3 (100n) | 1.02 mm | 2.05 mm | 1.99 mm |
| ESP32-S3-DevKit-LiPo | C6 (22uF/6.3V/20) → U4.2 | ESP32-S3-WROOM-1 3V3 (22u) | 0.79 mm | 2.31 mm | 2.35 mm |
| esp32-s3-devkit | C1 (100nF) → U1.2 | ESP32-S3-WROOM-1 3V3 | 0.98 mm | 2.26 mm | 2.41 mm |
| STM8S003F3_PCB_Breakou | C3 (100n) → U1.9 | STM8S003F3 VDD | 1.34 mm | 2.41 mm | 2.54 mm |
| STM8S003F3_PCB_Breakou | C4 (1u) → U1.8 | STM8S003F3 VCAP | 2.68 mm | 3.68 mm | 4.45 mm |
| stm8s001rs485 | C5 (100nF) → U4.8 | SP3485 VCC | 0.0 mm | 0.59 mm | 2.02 mm |
| stm8s001rs485 | C3 (100nF) → U2.4 | STM8S001 VDD | 0.65 mm | 2.14 mm | 2.28 mm |
| RS-485-FW | C1 (0.01uF) → U1.8 | MAX3485 VCC | 1.48 mm | 2.91 mm | 2.97 mm |

n = 11, nhỏ nhất 0.0, trung vị 0.95, lớn nhất 2.68 mm.

## Tụ vào/ra của LDO (`ldo_cap`: tốt ≤ 2.0, tối đa 4.0 mm)

| Board | Linh kiện → pad đích | Chức năng | Khe đồng–đồng | Tâm–tâm | Đường đồng |
|---|---|---|---|---|---|
| ez-uart-adapter | C1 (1u) → U2.3 | AP2112K VIN | 0.98 mm | 1.75 mm | 1.51 mm |
| ez-uart-adapter | C2 (1u) → U2.5 | AP2112K VOUT | 1.66 mm | 2.86 mm | 2.7 mm |
| esp32-s3-devkit | C5 (10uF) → U2.2 | AMS1117 VOUT | 0.93 mm | 3.41 mm | 3.54 mm |
| esp32-s3-devkit | C2 (10uF) → U2.2 | AMS1117 VOUT (tụ thứ hai) | 3.57 mm | 6.42 mm | 8.23 mm |
| esp32-s3-devkit | C4 (10uF) → U2.3 | AMS1117 VIN | 7.68 mm | 9.74 mm | 12.19 mm |

n = 5, nhỏ nhất 0.93, trung vị 1.66, lớn nhất 7.68 mm.

## Điện trở 5.1k tại CC của USB-C (`cc`: tốt ≤ 2.5, tối đa 5.0 mm)

| Board | Linh kiện → pad đích | Chức năng | Khe đồng–đồng | Tâm–tâm | Đường đồng |
|---|---|---|---|---|---|
| nrfmicro | R2 (5.1K) → J1.B5 | CC2 | 1.26 mm | 2.11 mm | 2.19 mm |
| nrfmicro | R3 (5.1K) → J1.A5 | CC1 | 1.26 mm | 2.11 mm | 2.21 mm |
| RP2040-designguide | R3 (5k1) → J1.A5 | CC1 | 1.58 mm | 2.68 mm | 3.17 mm |
| RP2040-designguide | R4 (5k1) → J1.B5 | CC2 | 1.45 mm | 2.54 mm | 2.74 mm |
| esp32-s3-devkit | R3 (5.1k) → J1.B5 | CC2 | 1.81 mm | 2.9 mm | 3.09 mm |
| esp32-s3-devkit | R2 (5.1k) → J1.A5 | CC1 | 2.15 mm | 3.19 mm | 4.21 mm |
| ESP32-S3-DevKit-LiPo | R17 (5.1k/R0603) → USB-OTG1.B5 | CC | 1.61 mm | 2.86 mm | 2.9 mm |
| ESP32-S3-DevKit-LiPo | R16 (5.1k/R0603) → USB-OTG1.A5 | CC | 2.39 mm | 3.58 mm | 5.0 mm |
| ESP32-S3-DevKit-LiPo | R5 (5.1k/R0603) → USB-UART1.A5 | CC | 2.01 mm | 3.26 mm | 3.35 mm |
| ESP32-S3-DevKit-LiPo | R3 (5.1k/R0603) → USB-UART1.B5 | CC | 2.4 mm | 3.63 mm | 4.2 mm |
| ez-uart-adapter | R3 (5k1) → J1.B5 | CC2 | 3.95 mm | 4.79 mm | 6.48 mm |
| ez-uart-adapter | R2 (5k1) → J1.A5 | CC1 | 7.24 mm | 8.19 mm | 9.73 mm |
| bitaxe | R5 (5.1k) → J8.B5 | CC2 | 4.23 mm | 4.72 mm | 7.99 mm |
| bitaxe | R3 (5.1k) → J8.A5 | CC1 | 4.69 mm | 5.16 mm | 8.48 mm |

n = 14, nhỏ nhất 1.26, trung vị 2.15, lớn nhất 7.24 mm.

## Tụ bulk tại VBUS của USB-C (`bulk`: tốt ≤ 3.5, tối đa 6.0 mm)

| Board | Linh kiện → pad đích | Chức năng | Khe đồng–đồng | Tâm–tâm | Đường đồng |
|---|---|---|---|---|---|
| esp32-s3-devkit | C3 (10uF) → J1.A4 | VBUS | 3.42 mm | 4.91 mm | 7.2 mm |
| esp32-s3-devkit | C11 (10uF) → J1.A9 | VBUS | 3.42 mm | 4.91 mm | 7.51 mm |

n = 2, nhỏ nhất 3.42, trung vị 3.42, lớn nhất 3.42 mm.

## Điện trở tại gate MOSFET (`gate`: tốt ≤ 1.5, tối đa 3.0 mm)

| Board | Linh kiện → pad đích | Chức năng | Khe đồng–đồng | Tâm–tâm | Đường đồng |
|---|---|---|---|---|---|
| hardware | R2 (47k) → Q1.1 | AO3400 gate | 0.67 mm | 1.55 mm | 1.59 mm |
| hardware | R4 (10k) → Q2.1 | AO3401 gate | 0.78 mm | 2.07 mm | 2.92 mm |
| hardware | R3 (6k8) → Q2.2 | AO3401 gate (pull-up) | 0.53 mm | 1.46 mm | 1.3 mm |
| ez-uart-adapter | R5 (10k) → Q3.2 | AO3401A gate | 2.98 mm | 4.02 mm | 5.65 mm |

n = 4, nhỏ nhất 0.53, trung vị 0.78, lớn nhất 2.98 mm.

## IC bảo vệ ESD tới connector (`esd`: tốt ≤ 2.0, tối đa 4.0 mm)

| Board | Từ → tới | Net | Khe đồng–đồng | Đường đồng |
|---|---|---|---|---|
| ez-uart-adapter | U1.5 → J1.A9 | +5V | 4.06 mm | 7.47 mm |
| ez-uart-adapter | U1.3 → J1.B6 | /USB_D+ | 1.74 mm | 3.48 mm |
| ez-uart-adapter | U1.1 → J1.A7 | /USB_D- | 1.66 mm | 5.99 mm |
| esp32-s3-devkit | U3.3 → J1.A7 | USB_DN | 2.7 mm | 4.4 mm |
| esp32-s3-devkit | U3.1 → J1.A6 | USB_DP | 2.7 mm | 4.4 mm |
| esp32-s3-devkit | U3.5 → J1.A4 | VBUS | 5.33 mm | 18.68 mm |
| RP2040-designguide | U2.4 → J1.B7 | D_USB_N | 1.91 mm | 3.34 mm |
| RP2040-designguide | U2.6 → J1.B6 | D_USB_P | 1.91 mm | 3.88 mm |

## Cặp vi sai USB (`diff_mismatch_mm`: tốt ≤ 1.0, tối đa 4.0 mm)

| Board | Cặp net | Dài (mm) | Lệch | Bề rộng | Via mỗi net |
|---|---|---|---|---|---|
| ez-uart-adapter | /UD+ / /UD- | 18.4 / 17.59 | 0.81 mm | [0.2] | 0 / 0 |
| ez-uart-adapter | /USB_D+ / /USB_D- | 5.72 / 5.99 | 0.27 mm | [0.2] | 0 / 0 |
| esp32-s3-devkit | USB_DP / USB_DN | 43.18 / 43.09 | 0.09 mm | [0.256] | 3 / 2 |
| RP2040-designguide | /D_+ / /D_- | 7.78 / 7.84 | 0.06 mm | [0.2] | 0 / 0 |
| RP2040-designguide | D_P / D_N | 12.93 / 12.98 | 0.05 mm | [0.254] | 0 / 0 |
| RP2040-designguide | D_USB_P / D_USB_N | 5.53 / 6.46 | 0.93 mm | [0.254] | 0 / 0 |
| ESP32-S3-DevKit-LiPo | /UD+ / /UD- | 6.01 / 8.82 | 2.81 mm | [0.2032] | 0 / 0 |
| nrfmicro | DATA+ / DATA- | 39.16 / 36.71 | 2.45 mm | [0.2] | 2 / 2 |
| ESP32-POE | /D+ / /D- | 15.76 / 15.76 | 0.0 mm | [0.20066, 0.254, 0.3048] | 1 / 1 |

### Hai net của cặp có đi sát nhau không

Lệch chiều dài không nói hai net có đi như một cặp hay không. `refkit/diffpair.py` đo việc đó bằng đúng phép kiểm cặp vi sai trong DRC của KiCad 10.0.4, viết lại bằng Python thuần:
với mỗi đoạn track của net dương, lấy mọi đoạn của net âm trên cùng lớp mà song song với nó, có hình chiếu chung và không có đồng khác chen giữa; khe là khoảng cách đồng–đồng giữa hai đoạn.
"Đi cặp" là tổng chiều dài các đoạn có khe ≤ 0.3 mm, so với net dài hơn. Số liệu gốc ở `pairs.json`; đo lại bằng `python -m refkit.fetch_refs --check`.

| Board | Cặp net | Loại | Dài (mm) | Đi cặp, khe ≤ 0.3 mm | Khe chính (mm) | Song song nhưng xa hơn (từ 0.5 mm; khe tính bằng mm) | Không ghép cặp: Python / DRC KiCad (mm) |
|---|---|---|---|---|---|---|---|
| ez-uart-adapter | /UD+ / /UD- | USB | 18.40 | 13.57 mm = 73.7 % | 0.25 | — | 4.8380 / 4.8380 |
| ez-uart-adapter | /USB_D+ / /USB_D- | USB | 5.99 | 0.88 mm = 14.7 % | 0.3 | — | 5.1111 / 5.1111 |
| esp32-s3-devkit | USB_DP / USB_DN | USB | 43.18 | 3.13 mm = 7.2 % | 0.244 | 1.01 mm ở 1.01, 15.2 mm ở 1.05, 5.1 mm ở 2.72 | 40.0572 / 40.0572 |
| RP2040-designguide | /D_+ / /D_- | USB | 7.84 | 6.81 mm = 86.8 % | 0.2 | — | 1.0325 / 1.0325 |
| RP2040-designguide | D_P / D_N | USB | 12.98 | 9.59 mm = 73.9 % | 0.284 | — | 3.3898 / 3.3898 |
| RP2040-designguide | D_USB_P / D_USB_N | USB | 6.46 | 1.03 mm = 15.9 % | 0.246 | 0.87 mm ở 1.54 | 5.4290 / 5.4290 |
| ESP32-S3-DevKit-LiPo | /UD+ / /UD- | USB | 8.82 | 4.69 mm = 53.2 % | 0.297 | 0.77 mm ở 0.32 | 4.1296 / 4.1296 |
| stm8s001rs485 | /A / /B | RS-485 | 15.16 | 4.72 mm = 31.1 % | 0.152 | 0.67 mm ở 0.44, 0.65 mm ở 0.91 | KiCad không nhận tên cặp |
| RS-485-FW | Net-(J3-Pad3) / Net-(J3-Pad2) | RS-485 | 48.21 | 0 | — | 0.76 mm ở 0.48, 2.1 mm ở 1.01, 4.51 mm ở 1.02, 23.24 mm ở 1.40, 2.52 mm ở 2.29, 7.05 mm ở 3.25 | KiCad không nhận tên cặp |
| RS-485-Transceiver-breakout | A / B | RS-485 | 35.48 | 0 | — | 0.83 mm ở 0.97, 1.02 mm ở 3.60, 5.37 mm ở 5.99 | KiCad không nhận tên cặp |
| nrfmicro | DATA+ / DATA- | USB | 39.16 | 22.02 mm = 56.2 % | 0.2 | 3.2 mm ở 1.06, 0.73 mm ở 1.61 | 17.1346 / 17.1346 |
| ESP32-POE | /D+ / /D- | USB | 15.76 | 12.51 mm = 79.3 % | 0.229 | 0.91 mm ở 0.35 | 3.2567 / 3.2567 |
| ESP32-POE | /RD+ / /RD- | Ethernet | 13.32 | 3.47 mm = 26.0 % | 0.152 | 0.79 mm ở 0.36, 0.65 mm ở 0.51, 0.64 mm ở 0.64 | 9.8571 / 9.8571 |
| ESP32-POE | /TD+ / /TD- | Ethernet | 25.54 | 13.99 mm = 54.8 % | 0.154 | 0.86 mm ở 0.65, 0.64 mm ở 0.76 | 11.5482 / 11.5482 |

Cột cuối là phép thử của chính phép đo: với 11 cặp KiCad nhận ra theo tên, `kicad-cli pcb drc` (10.0.4) được chạy trên cùng file với luật dò `diff_pair_gap (min 0mm) (max 0.3mm)` và
`diff_pair_uncoupled (max 0.0001mm)`, và con số "actual" nó in ra bằng con số của Python ở cả 11 cặp. Ba cặp RS-485 mang tên net KiCad không coi là cặp vi sai (`A`/`B`, tên tự sinh),
nên KiCad không đo được; chúng được khai trong `sources.json` mục `pairs` và chỉ có số của Python.

Đọc bảng:

- **9 cặp USB**: khe chính của đoạn đi cặp là 0.20–0.30 mm ở cả 9. Phần chiều dài đi cặp trải từ 7.2 đến 86.8 %, trung vị 56.2 %. Trong ba cặp dưới 16 %, hai cặp là đoạn 6 mm từ connector tới IC ESD
  (`/USB_D±` của ez-uart-adapter 14.7 %; `D_USB_P/N` của RP2040-designguide 15.9 %, cùng connector HRO TYPE-C-31-M-12 và cùng USBLC6-2SC6 với thiết kế ở nhánh này), cặp còn lại đi tách hẳn nhau
  (devkit ESP32-S3 của HeyPCB: 15.2 mm ở khe 1.05 mm, qua ba lớp). Ngay sau IC ESD, chính hai board đầu đi cặp 73.7 % (`/UD±`) và 73.9 % rồi 86.8 % (`D_P/N`, `/D_±`).
- **2 cặp Ethernet** (ESP32-POE): khe 0.15 mm, đi cặp 26.0 và 54.8 %.
- **3 cặp RS-485**: 0 %, 0 % và 31.1 %. Hai board đi A/B song song nhưng cách nhau từ 1.0 mm trở lên (RS-485-FW: 23.2 mm ở khe 1.4 mm); một board (stm8s001rs485) đi sát ở khe 0.15 mm.
- Vì vậy `refkit/limits.json` lấy 0.3 mm làm ngưỡng "đi cặp" (`diff_tight_gap_mm`), còn phần trăm đi cặp chỉ được **ghi** vào `metrics.diff_pairs`, không trừ điểm: board thật trải gần hết thang đo.

## Bề rộng track, via và mặt GND

| Board | Nguồn: min / trung vị theo chiều dài / max (mm) | Tín hiệu: min / trung vị / max | Via phổ biến (đk/khoan) | Via trên GND / tổng | Zone GND |
|---|---|---|---|---|---|
| ez-uart-adapter | 0.2 / 0.6 / 1.0 | 0.2 / 0.2 / 1.0 | 0.6/0.3 | 19 / 21 | B.Cu |
| esp32-s3-devkit | 0.4 / 0.4 / 0.4 | 0.127 / 0.127 / 0.4 | 0.45/0.3 | 21 / 47 | B.Cu, F.Cu, In1.Cu, In2.Cu |
| RP2040-designguide | 0.2 / 0.381 / 0.635 | 0.2 / 0.2 / 0.5 | 0.6/0.3 | 25 / 32 | B.Cu, F.Cu |
| ESP32-S3-DevKit-LiPo | 0.254 / 1.016 / 1.27 | 0.203 / 0.254 / 1.016 | 0.7/0.4 | 47 / 128 | B.Cu, F.Cu |
| bitaxe | 0.254 / 0.508 / 1.5 | 0.254 / 0.254 / 0.508 | 0.8/0.4 | 83 / 201 | B.Cu, F.Cu, In1.Cu |
| STM8S003F3_PCB_Breakou | 0.254 / 0.254 / 0.254 | 0.25 / 0.254 / 0.254 | 0.61/0.305 | 13 / 19 | B.Cu, F.Cu |
| stm8s001rs485 | 0.203 / 0.533 / 0.533 | 0.203 / 0.203 / 0.203 | 0.508/0.254 | 2 / 15 | không |
| RS-485-FW | 0.25 / 0.25 / 0.25 | 0.25 / 0.25 / 0.25 | 0.8/0.4 | 7 / 11 | B.Cu, F.Cu |
| RS-485-Transceiver-bre | 0.3 / 0.3 / 0.3 | 0.3 / 0.3 / 0.3 | 0.5/0.3 | 16 / 19 | B.Cu, F.Cu |
| hardware | — | 0.25 / 0.25 / 0.5 | 0.6/0.3 | 13 / 25 | B.Cu |
| nrfmicro | 0.2 / 0.2 / 0.2 | 0.2 / 0.2 / 0.2 | 0.6/0.33 | 2 / 25 | không |
| ESP32-POE | 0.254 / 1.016 / 1.27 | 0.152 / 0.152 / 3.048 | 0.7/0.4 | 68 / 233 | B.Cu, F.Cu, In1.Cu, In2.Cu |

## Pad GND nối đất bằng gì

Chủ repo yêu cầu bộ thiết kế tham chiếu **không đi dây cho pad GND**: đặt via gần pad và đổ zone. `refkit/ground.py` đo trên file board việc đó đã được làm tới đâu:
pad có nằm trên vùng đổ đồng GND của chính lớp nó không (đọc đa giác fill), có track GND chạm vào không, và via hoặc chân xuyên lỗ GND gần nhất mà từ pad nhìn thẳng tới được trên đồng cách mép pad bao xa.
Số liệu gốc ở `ground.json`; đo lại bằng `python -m refkit.fetch_refs --check`.

| Board | Pad GND dán | Trên vùng đổ đồng GND | … trong đó còn track | Chỉ nối bằng đồng đổ | Ngoài vùng đổ đồng | Đoạn track GND | Via GND | Zone GND: lớp, kiểu nối pad, khe hở (mm) |
|---|---|---|---|---|---|---|---|---|
| ez-uart-adapter | 21 | 0 | 0 | 0 | 21 | 26 | 19 | B.Cu: chỉ chân xuyên lỗ, 0.5 |
| esp32-s3-devkit | 30 | 30 | 30 | 0 | 0 | 108 | 21 | B.Cu, F.Cu, In1.Cu, In2.Cu: chỉ chân xuyên lỗ, 0.2 |
| RP2040-designguide | 30 | 26 | 22 | 4 | 4 | 43 | 25 | B.Cu, F.Cu: nan nhiệt, 0.3 |
| ESP32-S3-DevKit-LiPo | 46 | 44 | 44 | 0 | 2 | 318 | 47 | B.Cu, F.Cu: nan nhiệt, 0.254; B.Cu, F.Cu: đặc, 0.2286; B.Cu, F.Cu: đặc, 0.254 |
| bitaxe | 89 | 27 | 1 | 26 | 62 | 134 | 83 | B.Cu: nan nhiệt, 0.4; B.Cu, F.Cu: đặc, 0.4; F.Cu: đặc, 0.01; In1.Cu: nan nhiệt, 0.508 |
| STM8S003F3_PCB_Breakou | 9 | 9 | 4 | 5 | 0 | 10 | 13 | B.Cu, F.Cu: nan nhiệt, 0.254 |
| stm8s001rs485 | 14 | 0 | 0 | 0 | 14 | 43 | 2 | không có zone GND |
| RS-485-FW | 12 | 6 | 3 | 3 | 6 | 9 | 7 | B.Cu, F.Cu: nan nhiệt, 0.508 |
| RS-485-Transceiver-bre | 5 | 5 | 0 | 5 | 0 | 0 | 16 | B.Cu, F.Cu: nan nhiệt, 0.254 |
| hardware | 4 | 0 | 0 | 0 | 4 | 4 | 13 | B.Cu: nan nhiệt, 0.3 |
| nrfmicro | 13 | 0 | 0 | 0 | 13 | 88 | 2 | không có zone GND |
| ESP32-POE | 65 | 52 | 51 | 1 | 13 | 449 | 68 | B.Cu, F.Cu: nan nhiệt, 0.3048; F.Cu, In1.Cu, In2.Cu: nan nhiệt, 0.254; In2.Cu: đặc, 0 |
| **Tổng 12 board** | **338** | **199** | **155** (77.9 %) | **44** (13.0 % số pad) | **139** | **1232** | **316** | |
| 50 thiết kế của nhánh này | 388 | 388 | 0 | 388 | 0 | 0 | 771 (295 cạnh pad; 476 via chắn và via khâu từ lần soát thứ chín) | F.Cu, B.Cu: đặc, 0.25 (quanh một track rộng w: w) |

| Mép pad → via hoặc chân xuyên lỗ GND gần nhất (mm) | Số pad đo được | Trung vị | 90 % trong | ≤ 1.0 mm | ≤ 2.0 mm | ≤ 4.0 mm |
|---|---|---|---|---|---|---|
| 12 board ngoài, mọi pad GND dán | 326 | 1.36 | 6.17 | 40.2 % | 61.3 % | 81.3 % |
| 12 board ngoài, pad chỉ nối bằng đồng đổ | 44 | 1.19 | 7.81 | 47.7 % | 54.5 % | 77.3 % |
| 50 thiết kế của nhánh này | 388 | 0.27 | 0.33 | 100 % | 100 % | 100 % |

Đọc bảng:

- **Board thật vẫn đi dây GND.** 11/12 board có track GND. Trong 199 pad GND nằm sẵn trên vùng đổ đồng, 155 pad (77.9 %) vẫn có track chạm vào; chỉ 44/338 pad nối thuần bằng đồng đổ, 26 trong đó thuộc một board (bitaxe).
  Board duy nhất không có đoạn track GND nào là breakout RS-485 của Soldered (5 pad).
- 139 pad nằm ở lớp không có đồng đổ GND tại chỗ đó (board chỉ đổ B.Cu, hoặc không có zone gán net GND): chúng buộc phải có track tới via.
- Khe hở của zone GND: 0.2–0.508 mm, nhiều nhất là 0.254 mm (10 trong 29 kiểu zone). Kiểu nối pad: nan nhiệt 16, nối đặc 8, chỉ nối chân xuyên lỗ 5.
- Vì vậy "không track GND" là **quy ước riêng của `refdesigns/`** (`refkit/limits.json`: `ground_house`, do `refkit.reference check` kiểm), không phải căn cứ trừ điểm.
  Ngưỡng 1.0 mm trong quy ước đó là do nhánh này chọn: ở board ngoài chưa tới một nửa số pad chỉ nối bằng đồng đổ đạt mức đó.
  `R_GND_TIE` của bộ chấm lấy ngưỡng từ dòng đầu của bảng thứ hai: trừ dần từ 2.0 mm (61.3 % pad của board ngoài đạt) tới 4.0 mm (81.3 %).
- Giới hạn: phép đo coi pad là hình chữ nhật; "trên vùng đổ đồng" là xét hình học của đa giác fill lưu trong file (board ngoài có thể đã sửa sau lần fill cuối); pad ngoài vùng đổ đồng được đo dọc track,
  12 pad không tới được via hay chân xuyên lỗ nào theo cách đo này.

### Khe giữa vùng đổ đồng và track, theo bề rộng track

Chủ repo yêu cầu thêm: *"nếu pour zone cho trace nguồn với độ rộng w thì clearance phải bằng với w."* `refkit/ground.py` (`pour_gaps`) đo trên đa giác fill thật khe đồng–đồng từ mép từng đoạn track
tới đồng đổ **khác net** trên cùng lớp; chỉ tính đoạn có đồng đổ trong tầm 1.5 mm. Cột "net nguồn theo tên" dùng bộ phân loại tên net của `refkit/measure_ref.py`.
Hai cột cuối là phép đo đi kèm (`via_cover`): đồng đổ có phủ kín vành từng via GND không, trên từng lớp có vùng đổ GND. Số liệu gốc ở `ground.json` (mục `pour_gap`).

| Board | Đoạn track có đồng đổ khác net bên cạnh | Track rộng ≥ 0.4 mm: đoạn / mm | … có khe ≥ bề rộng track: đoạn / mm | Khe ÷ bề rộng (trung vị) | Bề rộng track → khe nhỏ nhất tới đồng đổ (mm) | Net nguồn theo tên: đoạn / mm | … có khe ≥ bề rộng: đoạn / mm | Via GND × lớp: phủ kín / hở quá 0.06 mm |
|---|---|---|---|---|---|---|---|---|
| ez-uart-adapter | 3 | — | — | — | — | — | — | 14 / 2 trong 19 |
| esp32-s3-devkit | 227 | 82 / 176.6 | 9 / 5.3 | 0.5 | 0.4 → 0.2 | 62 / 137.3 | 8 / 5.3 | 82 / 1 trong 84 |
| RP2040-designguide | 367 | 25 / 58.8 | 0 / 0 | 0.6 | 0.5 → 0.289; 0.6 → 0.3; 0.635 → 0.3 | 81 / 113.9 | 45 / 39.9 | 40 / 2 trong 50 |
| ESP32-S3-DevKit-LiPo | 869 | 321 / 376.9 | 120 / 90.7 | 0.84 | 0.4064 → 0.381; 0.508 → 0.337; 0.762 → 0.249; 1.016 → 0.381 | 160 / 207.3 | 76 / 60.4 | 66 / 23 trong 94 |
| bitaxe | 138 | 38 / 145.7 | 16 / 25.3 | 0.9 | 0.4 → 0.508; 0.508 → 0.254; 1.5 → 0.254 | 54 / 182.4 | 35 / 64.6 | 125 / 5 trong 130 |
| STM8S003F3_PCB_Breakou | 117 | — | — | — | — | 22 / 43.7 | 22 / 43.7 | 20 / 5 trong 26 |
| stm8s001rs485 | 0 | — | — | — | — | — | — | — |
| RS-485-FW | 63 | — | — | — | — | 14 / 48.7 | 14 / 48.7 | 14 / 0 trong 14 |
| RS-485-Transceiver-bre | 53 | — | — | — | — | 15 / 36.5 | 3 / 2.7 | 32 / 0 trong 32 |
| hardware | 0 | — | — | — | — | — | — | 8 / 3 trong 13 |
| nrfmicro | 0 | — | — | — | — | — | — | — |
| ESP32-POE | 2332 | 1028 / 1074.2 | 436 / 325.7 | 0.84 | 0.508 → 0.153; 0.6096 → 0.197; 0.762 → 0.169; 1.016 → 0.154 | 173 / 195.6 | 70 / 60.9 | 133 / 53 trong 211 |
| **Tổng 12 board** | | **1494 / 1832.2** (5 board) | **581 / 447.0** (24.4 % chiều dài) | | | **581 / 965.4** (8 board) | **273 / 326.2** (33.8 %) | **534 / 94 trong 673** |
| 50 thiết kế của nhánh này, trước lần soát thứ sáu (commit `24a48e3`) | 1594 | 611 / 1650.1 | 21 / 19.1 (1.2 %) | 0.62 | 0.4 → 0.25; 0.5 → 0.25; 0.6 → 0.25; 0.8 → 0.25 | 610 / 1618.6 | 67 / 85.6 (5.3 %) | 560 / 0 trong 564 |
| sau lần soát thứ sáu | 1595 | 613 / 1653.6 | 613 / 1653.6 (100.0 %) | 1.0 | 0.4 → 0.4; 0.5 → 0.5; 0.6 → 0.6; 0.8 → 0.8 | 612 / 1622.1 | 612 / 1622.1 (100.0 %) | 577 / 0 trong 592 |
| sau lần soát thứ bảy (thứ tự dòng nguồn; 17 thiết kế vẽ lại) | 1653 | 661 / 1680.8 | 661 / 1680.8 (100.0 %) | 1.0 | 0.4 → 0.4; 0.5 → 0.5; 0.6 → 0.6; 0.8 → 0.8 | 674 / 1608.1 | 674 / 1608.1 (100.0 %) | 578 / 0 trong 594 |

Đọc bảng:

- **Board thật dùng một khe hở cho mọi bề rộng track.** Khe nhỏ nhất quanh track rộng từ 0.4 mm là 0.15–0.29 mm ở cả năm board có track như vậy cạnh đồng đổ, dù track rộng 0.4 hay 1.5 mm
  (bitaxe: 11 đoạn track 1.5 mm cách đồng đổ 0.254 mm; RP2040-designguide: track 0.5–0.635 mm cách 0.3 mm; esp32-s3-devkit: track 0.4 mm cách 0.2 mm).
  Chỉ 24.4 % chiều dài track rộng có khe không nhỏ hơn bề rộng của chính nó, và không board nào giữ được ở mọi đoạn.
- Với net nguồn tính theo tên: 33.8 % của 965.4 mm ở 8 board. Hai board đạt ở mọi đoạn (breakout STM8S003 và RS-485-FW)
  vì net nguồn của chúng chỉ rộng 0.25 mm còn đồng đổ đứng cách mọi track 0.381 và 0.635 mm: một khe hở lớn cho mọi track, không phải khe hở theo bề rộng.
- Vì vậy "khe đồng đổ = bề rộng track" cũng là **quy ước riêng của `refdesigns/`** (`ground_house.pour_gap_over_track_width`), không phải căn cứ trừ điểm. Nhánh này áp nó cho mọi track rộng hơn khe hở gốc 0.25 mm của zone;
  `refkit/plan.py` viết nó thành luật riêng của KiCad (`board.kicad_dru`) nên zone filler và DRC của KiCad cùng theo, và `refkit.reference check` đo lại.
- Via GND: 534 trong 673 lượt via × lớp ở 10 board được đồng đổ phủ kín vành (79.3 %); 94 lượt hở quá 0.06 mm (14.0 %), trong đó 11 lượt có tâm via nằm ngoài đồng đổ.
  "Đồng đổ phủ kín mọi via GND" (`ground_house.via_uncovered_max_mm`) vì thế cũng là quy ước riêng: nó là điều kiện để "pad nối với via qua vùng đổ" còn đúng khi vùng đổ đã lùi khỏi các track rộng.
- Giới hạn: khe là giá trị nhỏ nhất dọc cả đoạn track, nên một đoạn dài chỉ sát đồng đổ ở một đầu vẫn bị tính cả chiều dài; board ngoài có thể đã sửa sau lần fill cuối; cung tròn được tính như hai dây cung.
## Thứ tự dòng nguồn: pad tụ có chặn đường đồng tới chân nguồn IC không (`flow.json`)

Chủ repo yêu cầu: *"dòng chảy có thứ tự từ nguồn cấp -> vào tụ -> pad tải"*. Board ngoài không có topology nên không biết pad nào là nguồn;
`refkit/flow.py` (`pin_cuts`) đo một điều yếu hơn mà không cần biết nguồn: với từng tụ decoupling mà `refkit/measure_ref.py` ghép với một chân nguồn IC,
bỏ pad tụ khỏi đồng của net (track, via, pad; không tính vùng đổ) rồi xem chân IC còn nối với linh kiện nào khác không.
Không còn (`in_line`) nghĩa là dòng tới chân đó, từ bất kỳ nguồn nào, đều phải qua pad tụ. Số liệu gốc ở `flow.json`, đo lại bằng `python -m refkit.fetch_refs --check`.

| Board | Cặp tụ – chân nguồn IC | Đi bằng track | Pad tụ chặn mọi đường tới chân | Pad tụ nằm trên đường, nhưng còn một đường song song | Tụ treo trên nhánh cụt (pad tụ cách đường tới chân bao xa) | Chân hoặc tụ cấp qua vùng đổ đồng |
|---|---|---|---|---|---|---|
| ez-uart-adapter | 4 | 2 | 0 | 0 | 2 (0.94, 1.68 mm) | 2 |
| esp32-s3-devkit | 6 | 6 | 1 | 3 | 2 (1.77, 7.57 mm) | 0 |
| RP2040-designguide | 15 | 8 | 5 | 0 | 3 (1.12, 2.92, 4.44 mm) | 7 |
| ESP32-S3-DevKit-LiPo | 5 | 5 | 1 | 4 | — | 0 |
| bitaxe | 31 | 13 | 3 | 0 | 10 (0.17, 0.76, 1.48, 1.5, 1.75, 1.82, 1.94, 2.12, 9.85, 13.8 mm) | 18 |
| STM8S003F3_PCB_Breakou | 3 | 3 | 1 | 0 | 2 (1.3, 2.56 mm) | 0 |
| stm8s001rs485 | 5 | 5 | 1 | 1 | 3 (1.68, 2.02, 2.28 mm) | 0 |
| RS-485-FW | 1 | 1 | 0 | 1 | — | 0 |
| RS-485-Transceiver-bre | 2 | 2 | 1 | 0 | 1 (1.89 mm) | 0 |
| hardware | 0 | 0 | 0 | 0 | — | 0 |
| nrfmicro | 0 | 0 | 0 | 0 | — | 0 |
| ESP32-POE | 3 | 2 | 0 | 1 | 1 (0.78 mm) | 1 |
| **Tổng 12 board** | **75** (10 board) | **47** | **13** (27.7 %) | **10** | **24** (trung vị 1.82 mm, 90 % trong 7.57 mm, xa nhất 13.8 mm) | **28** |
| 50 thiết kế của nhánh này, trước lần soát thứ bảy (commit `4ea4bda`) | 91 | 80 | 56 (70.0 %) | 9 | 15 (0.95–10.44 mm) | 0 (11 cặp: net không có linh kiện thứ ba) |
| sau lần soát thứ bảy | 91 | 80 | 66 (82.5 %) | 12 | 2 (1.55, 2.16 mm) | 0 (11 cặp như trên) |

Hai dòng cuối dùng cùng `pin_cuts`, nhưng cặp lấy theo `target` ghi trong `dataset/topologies.json` (pad đầu tiên của target), không phải cặp do `measure_ref` đoán.

Đọc bảng:

- **Board thật phần lớn không ép dòng đi qua pad tụ.** Trong 47 cặp đi bằng track chỉ 13 cặp (27.7 %) có pad tụ chặn mọi đường tới chân; không board nào đạt ở mọi cặp
  (RP2040-designguide cao nhất: 5 trong 8). 24 cặp có tụ treo trên một nhánh cụt cách đường tới chân trung vị 1.82 mm; 62.5 % trong 2 mm, 83.3 % trong 4 mm.
- 28 trong 75 cặp (37 %) lấy nguồn qua vùng đổ đồng hoặc mặt nguồn, chủ yếu ở hai board có lớp nguồn riêng hay vùng đổ nguồn lớn (bitaxe 18, RP2040-designguide 7): ở đó câu hỏi "track có đi qua pad tụ không" không còn nghĩa.
- Vì vậy "nguồn cấp → pad tụ → pad tải" là **quy ước riêng của `refdesigns/`** (`refkit.reference check`, `python -m refkit.flow --house`), không phải căn cứ trừ điểm; `refkit/score.py` chỉ ghi `metrics.supply_flow`.
- Trên bộ tham chiếu, phép đo **biết nguồn** (`flow.check`) cho 95/95 tụ, 10/10 TVS, 3/3 chân nguồn IC ESD đạt. Phép đo không biết nguồn ở bảng trên vẫn báo 14 cặp "còn đường khác":
  10 tụ bulk có `target` là chính chân VBUS (TVS đứng giữa chân đó và tụ, đúng như quy ước; hai chỗ "treo trên nhánh" 1.55 và 2.16 mm là T03 và T02, nơi tụ bulk là linh kiện cuối của net),
  ba tụ VDD của STM8 có nhánh sang header SWIM rời ngay sau mép pad tụ (T18, T19, T20) và tụ 10u của khe thẻ ở T43. Ở cả 14 chỗ, linh kiện mà chân còn tới được không phải là nguồn của net:
  đó là giới hạn của phép đo không biết nguồn, và là lý do không dùng nó để chấm.
- Giới hạn: cặp tụ–chân trên board ngoài là do `measure_ref` ghép theo khoảng cách và tên net, không theo schematic; phép đo chỉ thấy track, via và pad (không thấy dòng qua vùng đổ);
  tụ (ref bắt đầu bằng `C`) không được tính là "linh kiện khác"; nó không biết tần số, dòng tải hay điện cảm của vòng tụ–chân.

## Chỗ trống quanh track: track có đứng sát đồng khác net khi phía bên kia còn trống không (`room.json`)

Chủ repo, khi xem một vùng của T37: *"còn nhiều không gian nhưng lại xếp sát vào nhau"*. `refkit/room.py` đo đúng điều đó trên board bất kỳ, với cùng thông số dùng cho bộ tham chiếu (`refkit/limits.json`, mục `room_house`), bằng hai phép đo:

- **Ngoài vùng thoát** (track cách pad cùng net của nó từ 1.5 mm): một mẫu **bị ép** khi đồng khác net (pad, track, via cùng lớp, mép board lùi vào 0.25 mm) ở một bên cách dưới 0.5 mm trong khi track không đứng giữa hành lang (lệch quá 0.1 mm).
- **Trong vùng thoát** (cách pad cùng net dưới 1.5 mm, không tính phần track nằm trong chính pad đó): một mẫu **bị chèn** khi đồng không thuộc linh kiện track đang rời đứng cách dưới 0.5 mm ở bất kỳ bên nào.
  Đồng của linh kiện đang rời = pad của nó, track của net có pad trên nó, via cách một pad cùng net của nó không quá 1.0 mm.

Đoạn ngắn hơn 0.5 mm không tính. Cặp vi sai (theo hậu tố tên net như KiCad, cộng các cặp RS-485 khai trong `sources.json`) tính như một dây.
Số liệu gốc ở `room.json`, đo lại bằng `python -m refkit.fetch_refs --check`.

| Board | Ngoài vùng thoát: track được xét (mm) | Bị ép (mm) | Tỉ lệ | Số đoạn | Cặp vi sai đang đi cặp: có đồng khác net cách phía ngoài của cặp dưới 0.5 mm | Đoạn dài nhất | Trong vùng thoát: được xét (mm) | Bị chèn (mm) | Tỉ lệ | Số đoạn |
|---|---|---|---|---|---|---|---|---|---|---|
| ez-uart-adapter | 133.13 | 49.82 | 37.4 % | 26 | 11.57 / 22.93 mm (50.5 %); dồn về một phía 11.57 mm | `RX` cạnh mép board: 8.89 mm ở khe 0.15 mm | 105.95 | 14.42 | 13.6 % | 5 |
| esp32-s3-devkit | 665.78 | 135.35 | 20.3 % | 71 | — | `GND` cạnh track IO12: 7.73 mm ở khe 0.405 mm | 283.8 | 16.79 | 5.9 % | 16 |
| RP2040-designguide | 1456.16 | 356.67 | 24.5 % | 65 | 3.91 / 24.45 mm (16 %); dồn về một phía 3.12 mm | `/GPIO0` cạnh track /GPIO1: 48.27 mm ở khe 0.2 mm | 251.78 | 14.61 | 5.8 % | 15 |
| ESP32-S3-DevKit-LiPo | 1234.54 | 309.02 | 25 % | 145 | — | `GND` cạnh mép board: 20.23 mm ở khe 0.385 mm | 456.2 | 85.48 | 18.7 % | 81 |
| bitaxe | 1508.42 | 559.49 | 37.1 % | 146 | — | `/SCL` cạnh track /SDA: 36.19 mm ở khe 0.152 mm | 450.79 | 22.35 | 5 % | 20 |
| STM8S003F3_PCB_Breakou | 110.17 | 31.91 | 29 % | 23 | — | `PD2` cạnh track PD1\SWIM: 5.36 mm ở khe 0.254 mm | 107.14 | 8.04 | 7.5 % | 9 |
| stm8s001rs485 | 51.08 | 18.18 | 35.6 % | 14 | 8.33 / 8.71 mm (95.6 %); dồn về một phía 3.88 mm | `+3V3` cạnh mép board: 2.49 mm ở khe 0.08 mm | 89.46 | 40.73 | 45.5 % | 36 |
| RS-485-FW | 95.33 | 1.34 | 1.4 % | 2 | — | `+3V3` cạnh via Net-(J3-Pad2): 0.75 mm ở khe 0.234 mm | 65.37 | 5.29 | 8.1 % | 4 |
| RS-485-Transceiver-bre | 89.22 | 1.91 | 2.1 % | 1 | — | `R` cạnh track REn: 1.91 mm ở khe 0.478 mm | 42.06 | 0 | 0 % | 0 |
| hardware | 2.27 | 0 | 0 % | 0 | — | — | 16.19 | 5.64 | 34.8 % | 4 |
| nrfmicro | 283.5 | 124.86 | 44 % | 59 | 35.65 / 43.46 mm (82 %); dồn về một phía 26.67 mm | `POWER_PIN` cạnh track DATA+: 8.74 mm ở khe 0.2 mm | 172.81 | 28.05 | 16.2 % | 27 |
| ESP32-POE | 2505.8 | 799.78 | 31.9 % | 393 | 20.41 / 36.04 mm (56.6 %); dồn về một phía 11.51 mm | `/GPIO22\EMAC_TXD1(RMII)` cạnh track /GPIO19\EMAC_TXD0(RMII): 21.02 mm ở khe 0.152 mm | 718.23 | 198.49 | 27.6 % | 198 |
| **Tổng 12 board** | **8135.4** | **2388.3** | **29.4 %** (0–44 %) | **945** | **79.9 / 135.6 mm (58.9 %)** ở 5 board; dồn về một phía 56.8 mm (41.9 %) | | **2759.8** | **439.9** | **15.9 %** (0–45.5 %) | **415** |
| 50 thiết kế của nhánh này, trước lần soát thứ tám (commit `c36b7e3`) | 1601.7 | 392.7 | 24.5 % (0–65.2 %) | 161 (20 thiết kế) | 58.8 / 78.5 mm (74.9 %); dồn về một phía 42.2 mm | `+5V` của T31 cạnh mép board: 28.92 mm ở khe 0.15 mm | 1395.9 | 82.1 | 5.9 % | 71 (24 thiết kế) |
| sau đợt một của lần soát thứ tám (commit `b824044`) | 1660.5 | 0 | 0 % | 0 | 16.6 / 83.0 mm (20.0 %); dồn về một phía 0.0 mm | — | 1390.4 | 40.1 | 2.9 % | 46 (20 thiết kế) |
| sau đợt hai | 1668.5 | 0 | 0 % | 0 | 0 / 83.0 mm | — | 1399.5 | 0 | 0 % | 0 |

Đọc bảng:

- **Board thật không giữ khoảng trống này.** 29.4 % chiều dài track ngoài vùng thoát đứng sát đồng khác net trong khi phía bên kia còn chỗ; 9 trong 12 board ở mức 20–44 %. Ba board dưới 5 % là ba board thưa nhất
  (hai breakout RS-485; board PowerSwitch thì chỉ có 2.3 mm track được xét). Các đoạn dài nhất là bus chạy song song ở khe 0.15–0.2 mm: GPIO0/GPIO1 48 mm ở RP2040-designguide, SCL/SDA 36 mm ở bitaxe, RMII 21 mm ở ESP32-POE.
- **Trong vùng thoát cũng vậy.** 15.9 % chiều dài track vừa rời pad đứng sát đồng của một linh kiện khác (từng board 0.0–45.5 %); chỉ một board (breakout RS-485 của Soldered) không có đoạn nào, sáu board ở mức 5–8 %.
  Chỗ chật nhất thường là track nguồn hay GND đi dọc mép board hoặc ngang pad của linh kiện bên cạnh ở khe 0.11–0.2 mm.
- **Cặp vi sai cũng vậy.** Trên 135.6 mm track của các cặp đang đi cặp (5 board), 58.9 % có đồng khác net cách phía ngoài của cặp dưới 0.5 mm và 41.9 % bị dồn về một phía. `ez-uart-adapter` (CH340C SOIC-16, cùng linh kiện với T24–T28, T37)
  đưa cặp USB vào đầu trong của chân 5/6 dưới thân chip từ phía chân 7/8: cặp cách đầu pad hai chân NC đó 0.375–0.455 mm, chỗ gần nhất 0.17 mm. Thấp nhất là RP2040-designguide (16 %).
- Vì vậy "còn chỗ thì giãn ra" là **quy ước riêng của `refdesigns/`** (`refkit.reference check`, `python -m refkit.room --house`), không phải căn cứ trừ điểm; `refkit/score.py` chỉ ghi `metrics.room`.
  Trước lần soát thứ tám bộ tham chiếu (24.5 % và 5.9 %) nằm trong khoảng của board ngoài; bây giờ nó chặt hơn mọi board trong bảng.
- Các con số của bản đầu (2369.0 mm, 29.1 %, 1097 đoạn; bộ tham chiếu 391.0 mm, 170 đoạn) đo bằng một cách gom mẫu thành đoạn phụ thuộc thứ tự track trong file board; công cụ đã sửa (xem `refdesigns/PROBLEMS.md` mục K, K15), bảng trên là số đo lại.
- Bảng đo ở bước lấy mẫu mặc định 0.2 mm, nên chiều dài từng đoạn chỉ chính xác tới cỡ 0.2 mm. Đo lại với bước 0.05 mm (`python -m refkit.room <board> --step 0.05`): 12 board ngoài 2377.1 / 8134.6 mm = 29.2 % (0.0–43.3 %), 929 đoạn, và trong vùng thoát 433.5 / 2762.5 mm = 15.7 % (0.0–44.4 %), 402 đoạn; bộ tham chiếu trước lần soát thứ tám 400.0 mm / 173 đoạn ở 24 thiết kế và 81.8 mm / 70 đoạn; sau đợt hai 0 ở cả hai phép đo. Kết luận không đổi (K16).
- Giới hạn: phép đo là hình học thuần, không tính nhiễu xuyên âm và không biết tín hiệu nào nhanh; nó không xét vùng đổ đồng, không xét khoảng cách pad với pad hay via với pad,
  coi pad vuông bo góc là hình chữ nhật và mép board là hình chữ nhật bao của Edge.Cuts (board có đường bao không chữ nhật bị tính sai ở mép); board nhiều lớp chỉ được so trên từng lớp. Con số 0.5 mm là của nhánh này, không của board nào trong bảng.

## Via GND dày và đều tới đâu: via khâu, hàng via chắn, số via quanh mỗi pad GND (`stitch.json`)

Chủ repo: *"hàng chắn thì giữ nhưng mà giãn khoảng cách ra, tương tự line nguồn cũng nên bọc via nếu có thể, và dải via đều trên toàn board, gần mỗi pad gnd chỉ cần 1 - 2 via là đủ"*.
`refkit/stitch.py` đo các điều đó trên board bất kỳ, với cùng thông số dùng cho bộ tham chiếu (`refkit/limits.json`, mục `stitch_house`):

- **Via GND**: via trên net đất, tách thành via đứng trong 1.0 mm quanh mép một pad GND dán và via không đứng cạnh pad GND dán nào (via khâu, via chắn, via tản nhiệt, via đổi lớp của một track GND: file board không ghi ý đồ).
  Chân xuyên lỗ GND cũng nối hai lớp nên được tính là một chỗ nối đất.
- **Số via quanh mỗi pad GND dán** (trong 1.0 mm quanh mép pad) và **cặp via GND dồn cụm** (hai via cách nhau dưới 1.6 mm mà không cùng đứng cạnh một pad).
- **Phần board xa mọi chỗ nối đất hơn 3.6 mm**: lưới 0.5 mm trên hình chữ nhật bao board, không xét chỗ đó có đặt được via hay không. Đây là số so được giữa mọi board.
- **Dọc track nguồn và cặp vi sai**: chiều dài hai bên track có một chỗ nối đất **cùng bên** trong 2.5 mm. Net nguồn nhận theo tên (`+5V`, `VBUS`, `3V3`, `VCC`...), cặp vi sai theo hậu tố tên net như KiCad, cộng các cặp RS-485 khai trong `sources.json`.
- **Chỗ đặt được via khâu** theo phép tính khe hở của nhánh này (via 0.6 mm; cách đồng khác net 0.5 mm; cách pad GND dán hơn 1.0 mm; ngoài courtyard; trong zone GND của **cả hai lớp ngoài**) và phần trong đó xa mọi chỗ nối đất hơn 3.6 mm.
  Năm board không đo được theo cách này (đổ đồng GND chỉ ở một lớp ngoài, mặt đất ở lớp trong của board 4 lớp, hoặc không đổ đồng).

Số liệu gốc ở `stitch.json`, đo lại bằng `python -m refkit.fetch_refs --check`.

| Board | Diện tích (cm²) | Via GND: cạnh pad GND dán + không cạnh pad nào | Chân xuyên lỗ GND | Via GND / cm² | Pad GND dán có 0 / 1 / 2 / ≥ 3 via trong 1.0 mm | Cặp via GND cách nhau dưới 1.6 mm | Phần board xa mọi chỗ nối đất hơn 3.6 mm | Điểm xa nhất (mm) | Dọc track nguồn và cặp vi sai: có chỗ nối đất cùng bên trong 2.5 mm | Chỗ đặt được via khâu: còn hở / tất cả (mm²) |
|---|---|---|---|---|---|---|---|---|---|---|
| ez-uart-adapter | 6.75 | 19 = 19 + 0 | 5 | 2.81 | 0 / 18 / 3 / 0 | 0 | 27.2 % | 8.89 | 90.8 / 258.5 mm (35.1 %) | — (không đổ đồng GND ở cả hai lớp ngoài) |
| esp32-s3-devkit | 19.84 | 21 = 4 + 17 | 18 | 1.06 | 26 / 4 / 0 / 0 | 0 | 55 % | 18.41 | 107.7 / 447.2 mm (24.1 %) | 37.2 / 114.8 (32.4 %) |
| RP2040-designguide | 42.24 | 25 = 16 + 9 | 18 | 0.59 | 11 / 18 / 1 / 0 | 0 | 76 % | 28.34 | 159.1 / 348.2 mm (45.7 %) | 1913.5 / 2184 (87.6 %) |
| ESP32-S3-DevKit-LiPo | 15.61 | 47 = 17 + 30 | 22 | 3.01 | 28 / 14 / 4 / 0 | 1 | 31.1 % | 10.37 | 221.5 / 473.2 mm (46.8 %) | 0 / 52 (0 %) |
| bitaxe | 56.41 | 83 = 46 + 37 | 51 | 1.47 | 49 / 33 / 5 / 2 | 41 | 61.1 % | 17.51 | 207.8 / 1212.4 mm (17.1 %) | — (không đổ đồng GND ở cả hai lớp ngoài) |
| STM8S003F3_PCB_Breakou | 4.97 | 13 = 11 + 2 | 2 | 2.62 | 2 / 4 / 1 / 2 | 1 | 38.8 % | 8.75 | 41.6 / 117.4 mm (35.4 %) | 0.2 / 2.5 (8 %) |
| stm8s001rs485 | 2.12 | 2 = 2 + 0 | 2 | 0.94 | 8 / 6 / 0 / 0 | 0 | 43.3 % | 7.55 | 34.8 / 164.2 mm (21.2 %) | — (không đổ đồng GND ở cả hai lớp ngoài) |
| RS-485-FW | 11.61 | 7 = 0 + 7 | 3 | 0.6 | 12 / 0 / 0 / 0 | 0 | 73.1 % | 20.42 | 20.7 / 287.6 mm (7.2 %) | 381.2 / 420.5 (90.7 %) |
| RS-485-Transceiver-bre | 8.36 | 16 = 5 + 11 | 3 | 1.91 | 0 / 4 / 1 / 0 | 0 | 48.4 % | 14.38 | 111.3 / 201.9 mm (55.1 %) | 202.5 / 373.8 (54.2 %) |
| hardware | 1.11 | 13 = 13 + 0 | 0 | 11.7 | 1 / 1 / 0 / 2 | 0 | 16.4 % | 5.56 | 15.1 / 23.7 mm (63.7 %) | — (không đổ đồng GND ở cả hai lớp ngoài) |
| nrfmicro | 6.01 | 2 = 1 + 1 | 11 | 0.33 | 12 / 1 / 0 / 0 | 0 | 46.6 % | 10.77 | 86.2 / 391.2 mm (22 %) | — (không đổ đồng GND ở cả hai lớp ngoài) |
| ESP32-POE | 22.4 | 68 = 38 + 30 | 24 | 3.04 | 28 / 27 / 7 / 3 | 17 | 35.9 % | 13.21 | 264.6 / 700.1 mm (37.8 %) | 3.8 / 39.5 (9.6 %) |
| **Tổng 12 board** | **197.4** | **316 = 172 + 144** | **159** | **1.6** (từng board 0.33–11.7, giữa 1.69) | **177 / 130 / 22 / 9** | **60** (ở 4 board) | 16.4–76 %, giữa **44.95 %** | 5.56–28.34 | **1361.2 / 4625.6 mm (29.4 %)** (từng board 7.2–63.7 %) | **2538.4 / 3187.1 (79.6 %)** ở 7 board |
| 50 thiết kế của nhánh này, trước lần soát thứ chín (commit `d1a9382`) | 223.8 | 297 = 297 + 0 | 233 | 1.33 (từng thiết kế 0–4.27, giữa 1.39) | 59 / 282 / 45 / 2 | 1 | 9.7–79.9 %, giữa 46.1 % | 4.88–20.54 | 1307.0 / 3876.4 mm (33.7 %) (từng thiết kế 0.0–66.5 %) | 2570.1 / 3703.8 (69.4 %) ở 50 thiết kế |
| sau lần soát thứ chín | 223.8 | 771 = 295 + 476 (233 via chắn, 243 via khâu) | 233 | 3.44 (từng thiết kế 0.9–6.4, giữa 3.41) | 59 / 286 / 43 / 0 | 0 | 4.3–68.5 %, giữa 12.35 % | 4.7–19.1 | 2237.7 / 3876.4 mm (57.7 %) (từng thiết kế 18.0–90.0 %) | 0 / 3703.8 (0 %) |

Đọc bảng:

- **Board thật không rải via đều.** Ở board đứng giữa, 44.95 % diện tích xa mọi chỗ nối hai lớp GND hơn 3.6 mm (16.4–76.0 %); điểm xa nhất cách 5.6–28.3 mm. Ở 7 board đo được theo phép "đặt được", 79.6 % chỗ đặt được via khâu còn hở;
  chỉ một board (ESP32-S3-DevKit-LiPo của OLIMEX) không còn chỗ hở nào, và nó gần như không còn chỗ trống: 52 mm² đặt được trên 15.6 cm².
- **Mật độ via GND trải rộng.** 0.33–11.7 via/cm², giữa 1.69. Dày nhất là board PowerSwitch 1.1 cm² (13 via, cả 13 đứng cạnh bốn pad GND dán của nó); thưa nhất là nrfmicro (2 via và 11 chân xuyên lỗ GND).
  144 trong 316 via GND (45.6 %) không đứng cạnh pad GND dán nào.
- **Một – hai via cho mỗi pad là thông lệ, và không có via nào cũng là thông lệ.** 177 trong 338 pad GND dán (52.4 %) không có via GND nào trong 1.0 mm (pad nối bằng track hoặc qua vùng đổ tới một via ở xa hơn); 130 có một, 22 có hai,
  9 có từ ba (2.7 %, ở 4 board).
- **Via GND dồn cụm có thật nhưng tập trung.** 60 cặp cách nhau dưới 1.6 mm, 58 trong đó ở hai board (bitaxe 41, ESP32-POE 17); 8 board không có cặp nào.
- **Không board nào có via GND đi kèm suốt chiều dài track nguồn.** 29.4 % chiều dài hai bên track nguồn và cặp vi sai có một chỗ nối đất cùng bên trong 2.5 mm (từng board 7.2–63.7 %).
  Trong 234.8 mm đặt được một via chắn theo phép tính của nhánh này, 156.6 mm (66.7 %) không có.
- Vì vậy "via khâu rải đều, hàng via chắn dọc track nguồn" là **quy ước riêng của `refdesigns/`** (`refkit.reference check`, `python -m refkit.stitch --house`), không phải căn cứ trừ điểm; `refkit/score.py` chỉ ghi `metrics.stitch`.
  Trước lần soát thứ chín bộ tham chiếu nằm trong khoảng của board ngoài (46.1 % so với 44.95 %; 33.7 % so với 29.4 %; 1.39 so với 1.69 via/cm²); bây giờ nó dày via GND gấp khoảng hai lần board đứng giữa (3.41 via/cm²): chỉ một board ngoài dày hơn thế
  (PowerSwitch, 11.7), hai board của OLIMEX ở mức 3.0. Điều bộ tham chiếu vốn đã giống thông lệ và nay vẫn vậy là "mỗi pad một – hai via".
- Giới hạn của phép đo trên board ngoài: net nguồn nhận theo tên nên net nguồn đặt tên khác sẽ bị bỏ qua; chiều dài "hai bên" của một cặp vi sai tính cả phía trong của cặp; hình chữ nhật bao board tính cả phần khoét và góc bo;
  phép "đặt được" dùng cỡ via và khe hở của nhánh này, không phải luật thiết kế của từng board.

## Thiết kế tham chiếu của nhánh này, đo bằng cùng công cụ

| Topology | Khe tụ nguồn (min–max) | Đường đồng tụ (max) | Khe điện trở (min–max) | Bề rộng nguồn trung vị | Via GND / tổng | Lệch cặp vi sai |
|---|---|---|---|---|---|---|
| T01 | 1.3–1.3 mm | 2.96 mm | 0.8–0.8 mm | 0.4 mm | 3 / 3 | — |
| T09 | 0.53–1.03 mm | 2.75 mm | — | 0.8 mm | 7 / 7 | — |
| T10 | 0.83–1.03 mm | 2.16 mm | — | 0.5 mm | 5 / 5 | — |
| T14 | 0.83–1.3 mm | 2.96 mm | 0.8–0.8 mm | 0.4 mm | 7 / 7 | — |
| T18 | 1.23–1.23 mm | 2.77 mm | 1.37–3.76 mm | 0.4 mm | 10 / 10 | — |
| T24 | 0.58–0.78 mm | 2.22 mm | 1.01–1.01 mm | 0.4 mm | 10 / 10 | 0.61 mm; đi cặp 10.34 / 16.45 mm = 62.9 %, khe 0.25 mm |
| T29 | — | — | 0.6–1.23 mm | 0.8 mm | 6 / 6 | — |
| T38 | 0.82–0.82 mm | 1.6 mm | 0.58–5.26 mm | 0.5 mm | 17 / 17 | 0.0 mm; đi cặp 0 %, song song 6.43 mm ở khe 1.7 mm |

Ghi chú: phép đo chung này xếp tụ bulk 10u ở VBUS của USB-C vào cột tụ nguồn (đường đồng 2.96 mm ở T01/T14); điện trở xa nhất ở T18 (3.76 mm) và T38 (5.26 mm) là R kéo NRST nhìn từ header nạp và R bias nhìn từ header MCU, không phải vệ tinh có pad đích. Bảng đo lại sau lần soát cách track vào pad: tụ của T01, T09, T14, T18 xa chân hơn trước 0.35–0.55 mm vì khe giữa hai mép pad phải đủ chỗ cho một đoạn chéo nằm ngoài pad. Đo lại lần nữa sau lần soát thứ bảy (thứ tự dòng nguồn): ở T09 tụ ra chuyển sang phía tab (khe 0.53 mm, thêm một via GND); ở T24 tụ bulk vào cột nguồn dưới pad VBUS phải và tụ 100n đứng ngoài đầu chân 16 (khe 0.88–1.26 → 0.58–0.78 mm, đường đồng xa nhất 3.04 → 2.22 mm); T01 và T14 vẽ lại nhưng các số này không đổi. Đo lại lần nữa sau lần soát thứ tám (chỗ trống quanh track): chỉ T24 đổi: ở cặp vi sai (cặp đi giữa kênh dưới thân chip, hai đuôi vào chân dài thêm 0.75 mm: 65.9 → 62.9 %) và, ở đợt hai, ở hai điện trở CC (hạ 0.2 mm để nhánh nối hai pad D- cách pad CC1 0.5 mm: khe 0.8 → 1.01 mm). Đo lại lần nữa sau lần soát thứ chín (via khâu và hàng via chắn): chỉ cột via đổi (T01 2 → 3, T09 3 → 7, T10 3 → 5, T14 5 → 7, T18 2 → 10, T24 6 → 10, T29 1 → 6, T38 3 → 17; mọi via thêm đều là via GND do trình biên dịch đặt theo luật).

## Hình học từng net (`refkit/geometry.py`)

Cùng 12 board, cùng commit, kiểm bằng `python -m refkit.geometry <board.kicad_pcb>`; số liệu gốc ở `geometry.json`, đo lại bằng `python -m refkit.fetch_refs --check`.
Ngưỡng: đoạn lệch quá 0.5° khỏi bội số 45°; đoạn ngắn hơn 0.12 mm; track chạm pad mà không đoạn nào đi qua trong 0.06 mm quanh tâm pad;
đồng của via cách pad dán cùng net dưới 0.1 mm; track cắt mép pad chữ nhật lệch quá 1° khỏi phương vuông góc hoặc quá 0.06 mm khỏi trục pad.
Cung tròn không tính vào `off_angle` và `sliver`.

| Board | Đoạn thẳng | off_angle | sliver | retrace | acute_bend | off_centre | loose_end | via_on_pad | pad_entry | acute_branch | wider_than_pad | loop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ez-uart-adapter | 194 | 0 | 20 | 7 | 0 | 22 | 7 | 6 | 19 | 2 | 1 | 2 |
| esp32-s3-devkit | 397 | 0 | 12 | 0 | 0 | 1 | 0 | 0 | 69 | 0 | 0 | 1 |
| RP2040-designguide | 433 | 0 | 17 | 0 | 0 | 15 | 16 | 0 | 46 | 1 | 4 | 1 |
| ESP32-S3-DevKit-LiPo | 1324 | 0 | 82 | 60 | 1 | 20 | 11 | 24 | 260 | 51 | 3 | 13 |
| bitaxe | 933 | 0 | 101 | 10 | 4 | 35 | 9 | 21 | 82 | 7 | 36 | 5 |
| STM8S003F3_PCB_Breakou | 178 | 0 | 0 | 1 | 0 | 3 | 0 | 0 | 8 | 1 | 0 | 1 |
| stm8s001rs485 | 204 | 0 | 14 | 7 | 0 | 8 | 0 | 12 | 67 | 1 | 0 | 1 |
| RS-485-FW | 78 | 0 | 4 | 0 | 0 | 4 | 0 | 0 | 22 | 1 | 0 | 0 |
| RS-485-Transceiver-bre | 57 | 0 | 3 | 0 | 0 | 1 | 0 | 0 | 8 | 1 | 0 | 0 |
| hardware | 27 | 0 | 1 | 0 | 0 | 3 | 0 | 24 | 8 | 0 | 0 | 0 |
| nrfmicro | 397 | 0 | 40 | 9 | 0 | 24 | 3 | 5 | 53 | 2 | 0 | 2 |
| ESP32-POE | 2528 | 1 | 141 | 71 | 9 | 82 | 52 | 67 | 446 | 54 | 17 | 27 |
| **Tổng 12 board** | **6750** | **1** | **435** | **165** | **14** | **218** | **98** | **159** | **1088** | **121** | **61** | **53** |
| Số board có ít nhất một | | 1 | 11 | 7 | 3 | 12 | 6 | 7 | 12 | 10 | 5 | 9 |
| 50 thiết kế của nhánh này, trước lần soát đầu (commit `8e7896b`) | 1981 | 25 | 37 | 6 | 0 | 51 | 0 | 13 | 419 | 6 | 5 | 3 |
| sau lần soát đầu (commit `b64bd4c`) | 1978 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 356 | 5 | 0 | 0 |
| sau lần soát cách track vào pad | 2104 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 0 |
| sau lần soát thứ bảy (thứ tự dòng nguồn; không còn track GND) | 1704 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| sau lần soát thứ tám (chỗ trống quanh track; hai đợt) | 1732 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |

Đoạn lệch góc duy nhất ở 12 board ngoài: net GND của ESP32-POE, dài 0.64 mm, lệch 8.1°.

### Track vào pad

`pad_entry` đo ở mọi chỗ trục một đoạn track cắt mép một pad chữ nhật hoặc ô-van **cùng net**. "Đạt" là cắt vuông góc với mép và đúng trục pad
(pad ô-van: song song với một trục của pad). "Sượt pad" đếm riêng: đồng của một đoạn lấn vào pad mà trục đoạn đó không đi vào pad, thường là chỗ gập nằm sát mép pad.

| Board | Số chỗ cắt mép pad | Đạt | Chéo | Lệch trục | Sượt pad |
|---|---|---|---|---|---|
| ez-uart-adapter | 79 | 79.7 % | 10 | 6 | 3 |
| esp32-s3-devkit | 166 | 60.8 % | 57 | 8 | 4 |
| RP2040-designguide | 165 | 85.5 % | 19 | 5 | 22 |
| ESP32-S3-DevKit-LiPo | 368 | 62.5 % | 99 | 39 | 122 |
| bitaxe | 295 | 81.7 % | 33 | 21 | 28 |
| STM8S003F3_PCB_Breakou | 56 | 91.1 % | 1 | 4 | 3 |
| stm8s001rs485 | 91 | 47.3 % | 37 | 11 | 19 |
| RS-485-FW | 57 | 63.2 % | 15 | 6 | 1 |
| RS-485-Transceiver-bre | 27 | 81.5 % | 4 | 1 | 3 |
| hardware | 20 | 70.0 % | 3 | 3 | 2 |
| nrfmicro | 123 | 64.2 % | 31 | 13 | 9 |
| ESP32-POE | 625 | 51.7 % | 184 | 118 | 144 |
| **Tổng 12 board** | **2072** | **64.9 %** | **493** | **235** | **360** |
| 50 thiết kế của nhánh này, trước lần soát đầu | 1736 | 81.3 % | 194 | 131 | 94 |
| sau lần soát đầu | 1737 | 84.6 % | 160 | 108 | 88 |
| sau lần soát cách track vào pad | 1717 | 100.0 % | 0 | 0 | 0 |
| sau khi bỏ hết track GND | 1259 | 100.0 % | 0 | 0 | 0 |
| sau lần soát bụng linh kiện | 1251 | 100.0 % | 0 | 0 | 0 |
| sau lần soát thứ tự dòng nguồn | 1262 | 100.0 % | 0 | 0 | 0 |
| sau lần soát chỗ trống quanh track (hai đợt) | 1262 | 100.0 % | 0 | 0 | 0 |

Không board ngoài nào đạt 100 %: tốt nhất 91.1 % (breakout STM8S003F3), kém nhất 47.3 % (stm8s001rs485); hai board sản xuất của OLIMEX đạt 62.5 % và 51.7 %.
Vì vậy vào pad vuông góc, đúng trục là **chuẩn riêng của bộ thiết kế tham chiếu** trong repo này, theo yêu cầu của chủ repo, chứ không phải điều board thật nào cũng làm;
`refkit/score.py` ghi tỉ lệ đó của board được chấm vào `metrics.pad_entry` và không trừ điểm.

### Track qua bụng linh kiện

Bụng của một linh kiện là vùng giữa các pad dán của nó trên lớp có pad: bao lồi của tâm các pad (linh kiện hai pad: cả hai pad và khe giữa chúng).
`under_body` đếm track hoặc via **khác net** đi qua bụng của bất kỳ linh kiện nào, và track **cùng net** đi qua bụng một linh kiện có không quá 6 pad dán mà không nối hai pad cùng net của nó.
`under_own` đếm đồng của chính linh kiện dưới thân nó: cầu nối hai pad cùng net, track của một IC giữa các hàng chân của nó, via cùng net.

| Board | Linh kiện hai pad | Có track khác net đi giữa hai pad | Tỉ lệ | `under_body`: track khác net | via khác net | track cùng net | `under_own`: cầu nối / track của IC / via |
|---|---|---|---|---|---|---|---|
| ez-uart-adapter | 14 | 0 | 0.0 % | 0 | 0 | 2 | 0 / 5 / 2 |
| esp32-s3-devkit | 19 | 0 | 0.0 % | 3 | 0 | 25 | 7 / 2 / 17 |
| RP2040-designguide | 25 | 0 | 0.0 % | 0 | 0 | 2 | 1 / 4 / 4 |
| ESP32-S3-DevKit-LiPo | 39 | 3 | 7.7 % | 9 | 3 | 6 | 6 / 37 / 64 |
| bitaxe | 68 | 0 | 0.0 % | 0 | 0 | 5 | 3 / 13 / 28 |
| STM8S003F3_PCB_Breakou | 11 | 1 | 9.1 % | 1 | 0 | 2 | 0 / 7 / 5 |
| stm8s001rs485 | 15 | 3 | 20.0 % | 3 | 0 | 3 | 1 / 11 / 11 |
| RS-485-FW | 8 | 1 | 12.5 % | 1 | 0 | 3 | 0 / 3 / 0 |
| RS-485-Transceiver-bre | 9 | 0 | 0.0 % | 0 | 0 | 0 | 0 / 3 / 0 |
| hardware | 6 | 0 | 0.0 % | 1 | 0 | 1 | 0 / 0 / 0 |
| nrfmicro | 14 | 1 | 7.1 % | 5 | 0 | 13 | 0 / 12 / 9 |
| ESP32-POE | 96 | 23 | 24.0 % | 47 | 19 | 28 | 8 / 45 / 86 |
| **Tổng 12 board** | **324** | **32** | **9.9 %** | **70** | **22** | **90** | **26 / 142 / 226** |
| 50 thiết kế của nhánh này, trước lần soát thứ năm (commit `2a7c687`) | 309 | 42 | 13.6 % | 42 | 0 | 3 | 29 / 59 / 68 |
| sau lần soát thứ năm | 309 | 0 | 0.0 % | 0 | 0 | 0 | 29 / 52 / 69 |
| sau lần soát thứ bảy (thứ tự dòng nguồn) | 309 | 0 | 0.0 % | 0 | 0 | 0 | 29 / 52 / 69 |

6/12 board có ít nhất một điện trở, tụ hay diode bị track khác net đi giữa hai pad; 23 trong 32 chỗ nằm ở một board (ESP32-POE). Trong các linh kiện đó có 11 cái bước pad 1.0 mm (cỡ 0402) và 9 cái bước pad 1.5–1.8 mm (cỡ 0603): việc này không chỉ xảy ra ở linh kiện lớn. Sáu board còn lại không có chỗ nào, trong đó có bitaxe (68 linh kiện hai pad, nhiều thứ hai trong 12 board) và RP2040-designguide (25). Trước lần soát thứ năm, bộ thiết kế tham chiếu của nhánh này có tỉ lệ cao hơn cả 12 board ngoài (13.6 % so với 9.9 %).
Kết luận dùng được: người làm cẩn thận tránh việc này, nhưng nó có ở một nửa số board thật. Vì vậy `under_body` là **chuẩn riêng của bộ thiết kế tham chiếu** (bắt buộc bằng 0), và `refkit/score.py` chỉ ghi nó vào `metrics.geometry`, không trừ điểm.

Giới hạn: bụng tính theo tâm pad dán, không theo thân linh kiện; pad xuyên lỗ không xét. `under_body` cùng net tính cả track vào một pad từ phía khe giữa hai pad (90 chỗ ở 11/12 board), là thói quen vẽ chứ chưa chắc là sơ suất. Via khác net trong bụng: 22, trong đó 19 ở ESP32-POE và 3 ở ESP32-S3-DevKit-LiPo; phép đo không phân biệt via đặt có chủ ý dưới một IC lớn với via đặt nhầm.

Giới hạn của phép đo này: trừ `pad_entry`, các phép kiểm coi pad là hình chữ nhật bao (pad tròn, pad tự vẽ bị tính rộng hơn thật); pad hình thang và pad tự vẽ được `pad_entry` xét như hình chữ nhật bao;
`loose_end` tính cả đầu track cố ý dừng trong zone;
`via_on_pad` tính cả via đặt có chủ ý trong pad lớn (24 via ở iNav PowerSwitch là via khâu trong bốn pad hàn dây 2.5 × 1.7 mm, mỗi pad 6 via). Vì vậy các cột đó chỉ cho biết những hiện tượng này **có mặt** trên board thật, không cho biết bao nhiêu trong số đó là sơ suất.

## Điều rút ra, và chỗ nó đi vào công cụ

1. **Ngưỡng 2.5 mm tâm–tâm của `tools/score.py` (`P_SAT_DIST`) không khớp thực tế.** Tụ decoupling thật gần hơn nhiều (khe 0.0–1.5 mm), còn điện trở CC thật xa hơn (tâm–tâm 2.1–8.2 mm, 12/14 cái vượt 2.5 mm). `refkit` tách vệ tinh thành 7 loại, đo khe đồng–đồng, mỗi loại một ngưỡng.
2. **Đường đồng mới là thứ quyết định, không phải khoảng cách thẳng.** Tụ cách chân 1 mm vẫn có thể cách 9–12 mm theo đồng (AMS1117 của TLDR: khe 3.84, đồng 9.53 mm). `refkit` chấm riêng `R_DECOUPLE_PATH`.
3. **Via trên board 2 lớp nhỏ chủ yếu là via GND** (64–90%). `refkit` không trừ điểm via GND, trừ 3 điểm mỗi via tín hiệu.
4. **Net nguồn rộng hơn net tín hiệu ở 7/11 board**, trung vị 0.38–1.02 mm. `refkit` coi dưới 0.4 mm quá 2 mm chiều dài là điểm trừ, không phải lỗi HARD.
5. **Cặp USB** (9 cặp ở 6 board): rộng 0.2–0.3 mm, lệch chiều dài dưới 1 mm ở 7/9 cặp, và 6/9 cặp không có via nào. Khe của đoạn đi cặp 0.20–0.30 mm; phần chiều dài đi cặp 7.2–86.8 %, trung vị 56.2 %.
   `refkit` viết cặp bằng một đường tâm với khe 0.25 mm và đo lại bằng phép kiểm của DRC KiCad; 6 thiết kế USB + CH340C của nhánh này đi cặp 28.8–65.6 %. Phần trăm đi cặp không bị trừ điểm.
6. **GND**: 10/12 board có zone GND. Trong 9 board 2 lớp: 5 đổ cả hai mặt, 2 chỉ đổ B.Cu, 2 không có zone gán net GND. Mọi thiết kế trong `refdesigns/` đổ GND hai mặt; 34/50 không có via nào trên net tín hiệu hay nguồn, 16 thiết kế còn lại đặt tổng cộng 32 via ngoài GND.
   Pad GND: 77.9 % pad GND nằm trên vùng đổ đồng ở board ngoài vẫn có track GND, nên `refkit` không trừ điểm track GND; nó đo khoảng cách mép pad → via gần nhất (`R_GND_TIE`, 2.0–4.0 mm).
   Riêng 50 thiết kế tham chiếu theo quy ước của chủ repo: 0 track GND, via trong 1.0 mm (thực tế trung vị 0.27 mm).
7. **Hình học track.** Đoạn lệch khỏi bội số 45° gần như không tồn tại ở board thật (1 trên 6750 đoạn, 11/12 board không có), nên `refkit` trừ điểm nó (`R_OFF_ANGLE`). Mẩu track ngắn, track đè, đầu track lệch tâm pad, via trên pad thì có ở 6–12 trên 12 board: `refkit` chỉ ghi các số đó vào `metrics.geometry`, và chỉ bộ thiết kế tham chiếu của nhánh này tự buộc mình phải bằng 0.
8. **Track vào pad.** Ở 12 board ngoài chỉ 64.9 % chỗ track cắt mép pad là vuông góc và đúng trục (47.3–91.1 % tuỳ board), và 7/12 board có via nằm trên hoặc sát pad dưới 0.1 mm. `refkit` không trừ điểm việc này; nó ghi `metrics.pad_entry` và buộc riêng 50 thiết kế tham chiếu phải đạt 100 %.
9. **Track qua bụng linh kiện.** 32 trong 324 linh kiện hai pad (9.9 %) ở 12 board ngoài có track khác net đi giữa hai pad, ở 6/12 board; 6 board còn lại không có chỗ nào. `refkit` không trừ điểm việc này; nó ghi `under_body` vào `metrics.geometry` và buộc riêng 50 thiết kế tham chiếu phải bằng 0 (trước lần soát thứ năm: 42 trong 309, 13.6 %).
10. **Khe đồng đổ quanh track.** Ở board ngoài vùng đổ để một khe hở cho mọi bề rộng track: chỉ 24.4 % chiều dài track rộng từ 0.4 mm (5 board) và 33.8 % chiều dài net nguồn (8 board) có khe không nhỏ hơn bề rộng track; 94/673 lượt via GND × lớp bị hở khỏi đồng đổ quá 0.06 mm.
    `refkit` không trừ điểm hai việc này; nó ghi `metrics.ground.pour_gap` và `uncovered_vias`, và buộc riêng 50 thiết kế tham chiếu phải đạt: khe bằng bề rộng track ở cả 661 đoạn track rộng từ 0.4 mm (trước lần soát thứ sáu: 1.2 % chiều dài), đồng đổ phủ kín cả 771 via GND (297 trước lần soát thứ chín).
11. **Thứ tự dòng nguồn.** Ở 10 board ngoài có tụ decoupling, trong 47 cặp tụ–chân nguồn IC đi bằng track chỉ 13 cặp (27.7 %) có pad tụ chặn mọi đường đồng tới chân; 24 cặp có tụ treo trên nhánh cụt (trung vị 1.82 mm), 10 cặp pad tụ nằm trên đường nhưng còn một đường song song, và 28 cặp khác cấp qua vùng đổ đồng.
    `refkit` không trừ điểm việc này; nó ghi `metrics.supply_flow` (phép đo biết nguồn và tải từ topology) và buộc riêng 50 thiết kế tham chiếu phải đạt: 95/95 tụ, 10/10 TVS, 3/3 chân nguồn IC ESD đứng đúng thứ tự nguồn cấp → (TVS) → pad tụ → pad tải (trước lần soát thứ bảy: 24 linh kiện đứng sai ở 14 thiết kế).
12. **Chỗ trống quanh track.** Ở 12 board ngoài, 29.4 % chiều dài track nằm ngoài vùng thoát 1.5 mm quanh pad của nó đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ (từng board 0.0–44.0 %, chỉ 3 board dưới 5 %);
    trong vùng thoát, 15.9 % chiều dài track đứng cách đồng của một linh kiện khác dưới 0.5 mm (từng board 0.0–45.5 %, chỉ 1 board không có đoạn nào);
    trên phần cặp vi sai đang đi cặp, 58.9 % chiều dài có đồng khác net cách phía ngoài của cặp dưới 0.5 mm. `refkit` không trừ điểm việc này; nó ghi `metrics.room` và buộc riêng 50 thiết kế tham chiếu phải bằng 0 ở cả hai phép đo
    (trước lần soát thứ tám: ngoài vùng thoát 392.7 mm trong 1601.7 mm, 24.5 %, 161 đoạn ở 20 thiết kế; trong vùng thoát 82.1 mm trong 1395.9 mm, 5.9 %, 71 đoạn ở 24 thiết kế).
13. **Via khâu và hàng via chắn.** Ở 12 board ngoài: 0.33–11.7 via GND/cm² (giữa 1.69), 144 trong 316 via GND không đứng cạnh pad GND dán nào; ở board đứng giữa 44.95 % diện tích xa mọi chỗ nối hai lớp GND hơn 3.6 mm (16.4–76.0 %);
    29.4 % chiều dài hai bên track nguồn và cặp vi sai có một chỗ nối đất cùng bên trong 2.5 mm; 9 trong 338 pad GND dán có từ ba via trong 1.0 mm; 60 cặp via GND cách nhau dưới 1.6 mm, ở 4 board.
    `refkit` không trừ điểm việc này; nó ghi `metrics.stitch` và buộc riêng 50 thiết kế tham chiếu phải đạt quy ước của chủ repo: mọi chỗ đặt được via khâu có chỗ nối đất trong 3.6 mm, dọc track nguồn và cặp vi sai chỗ nào đặt được via chắn thì có,
    không pad GND nào quá hai via, không cặp via GND nào dồn cụm (trước lần soát thứ chín: 297 via GND đều đứng cạnh pad, 46.1 % diện tích ở thiết kế đứng giữa xa mọi chỗ nối đất hơn 3.6 mm; nay 771 via GND và 12.35 %).
