# Layout task for 0266602e0c53811d9788403a

Source 996f27c2e69baa854a0cb07edb842d7d45062ec8
PCB 1c27b25b8b94dfce9cf15e8d0b2bdbb9176b2b9748711fc4659ee86f20bdaf67

Keep the PCB unchanged. Finish reference preflight before any routing: for each candidate net, isolate exact reference pad-to-pad route endpoints, widths, layer transitions/vias and local return-zone continuity; inspect native top/bottom SVG and images plus corresponding schematic/net topology. For Training, record the same measurements and its 2.00 mm J2 RGB connector distinction. Establish intended LED current and USB data constraints, then define a falsifiable before/after test on a separate copy. Resolve known reference DRC/parity findings that intersect the measured path and never use the reference DRC as a pass claim. Do not use Freerouting.

## Independent layout analysis
{
  "findings": [
    {
      "area": "usb_type_c_ch340c_uart",
      "observation": "Training’s J1 uses the same USB-C signal grouping as the Soldered CH340C reference: USB D+/D−, two CC nets, duplicated VBUS and GND pads. The Training schematic’s CH340C connections and the pin/net mapping in its geometry JSON agree for the key USB and UART nets.",
      "mechanism": "A USB-C/CH340C reference can inform connector-pad escape and USB-to-UART routing patterns. Training’s D+/D− routes are 0.2 mm and each has two through vias; its GND zones span F.Cu and B.Cu over 0.275–29.725 mm. The reference uses 0.254 mm D+/D− routing and two vias per net, with a GND zone on both copper layers across its 38 × 22 mm board.",
      "confidence": "Comparable mechanism, limited geometric transfer. Training’s 30.05 × 30.05 mm board and connector orientation differ from the reference’s 38.1 × 22.1 mm board; reference DRC records known violations and parity issues."
    },
    {
      "area": "stm8s003_power_decoupling_swim_uart",
      "observation": "Both boards use STM8S003 TSSOP-20 and a 2.00 mm 4-pin JST header, but the signal assignments differ. Reference U4 pad 18 is /SWIM, pad 4 /RESET, pad 2 /TX and pad 3 /RX. Training U1 pad 18 is /SWIM, pad 4 /NRST, pad 2 /UART_TX and pad 3 /UART_RX.",
      "mechanism": "The reference can inform MCU debug-signal escape and same-package decoupling context only where pin/net mechanisms match. Its /SWIM route is 0.4 mm on F.Cu with no vias; Training’s is 0.2 mm F.Cu with no vias. Reference has one GND zone spanning F.Cu/B.Cu and a +3.3V route; Training uses +5V and has separate F.Cu/B.Cu GND zones.",
      "confidence": "Partial applicability. The reference adds RS-485/sensor circuitry, has unresolved schematic parity, and its VCAP capacitor net differs from the reference schematic. Do not transfer its power or decoupling conclusions without resolving topology and pin/net correspondence."
    },
    {
      "area": "rgb_common_anode_low_side_mosfet_power",
      "observation": "The J9Brown reference has four dual low-side MOSFET packages (Q201–Q204 and Q301–Q304) driving RGBW loads, a 12 V input and fuse. Training has three AO3400A SOT-23 low-side switches Q1–Q3 on /LED_R, /LED_G, /LED_B with J2 pin 1 /+5V and pins 2–4 those LED nets.",
      "mechanism": "Both implement low-side switching with a shared load supply and ground return, so the reference is useful for the broad power-distribution mechanism. Its MOSFET output paths use 1.6 mm F.Cu traces, while Training’s LED nets are 0.2 mm and use a B.Cu route with one transition via per color. Reference uses broad LIGHT_GND copper and fourteen GND vias in its visible power area; Training has F.Cu/B.Cu GND zones and five GND vias total.",
      "confidence": "Topology-level comparison only. The reference supports 12 V, nominal 3 A total RGBW and uses different MOSFET packages, current distribution, connectors and thermal geometry; it cannot validate Training’s trace capacity or thermal behavior. Training J2 is explicitly a 2.00 mm JST PH header, unlike the reference’s 3.96 mm power connector and 1.00 mm logic connector."
    }
  ],
  "hypotheses": [
    {
      "area": "USB",
      "claim": "The two-via D+/D− transitions may interrupt the return path locally or create discontinuities that matter at USB edge rates.",
      "evidence_needed": "Inspect the actual filled copper around each transition and confirm USB speed, stackup, impedance targets and return-current continuity; current geometry data alone does not establish signal integrity."
    },
    {
      "area": "STM8",
      "claim": "Training’s compact +5 V distribution and local decoupling may have different loop behavior from the 3.3 V reference.",
      "evidence_needed": "Confirm exact STM8S003 supply/VCAP requirements and inspect capacitor-to-pin and capacitor-ground loop geometry; the reference schematic parity issue prevents direct reuse."
    },
    {
      "area": "RGB power",
      "claim": "The 0.2 mm LED output routes may be adequate or inadequate depending on per-channel current and duty cycle; the 3 A reference total cannot be mapped directly to Training.",
      "evidence_needed": "Establish Training’s load current, copper weight, temperature rise target and connector rating, then calculate or measure."
    }
  ],
  "counterexamples": [
    {
      "area": "USB",
      "detail": "The USB reference catalog records 61 DRC violations including 13 errors, 19 schematic parity issues and 177 ERC violations. It is not evidence of a clean or electrically validated implementation."
    },
    {
      "area": "STM8",
      "detail": "The STM8 reference records 13 DRC violations, 24 schematic parity issues and 74 ERC violations; C3 pad 1 is assigned to Net-(C3-Pad1) on PCB while schematic expects Net-(U4-VCAP)."
    },
    {
      "area": "RGB",
      "detail": "The RGBW reference has 22 DRC violations and 12 ERC violations. Its 12 V, 3 A four-channel design differs from Training’s +5 V, three-channel design and cannot establish Training current handling."
    },
    {
      "area": "Connector geometry",
      "detail": "Training’s RGB output uses a 2.00 mm JST PH header. Similar-looking lighting connectors in the references have different pitches, pin assignments and current context."
    }
  ],
  "reference_ready": false,
  "reference_evidence": [
    {
      "reference_id": "soldered-ch340c-usbc",
      "revision": "c50925abc7d2966ed093f87f6a86e5648d47d844",
      "areas": [
        "usb_type_c_ch340c_uart"
      ],
      "cad": "reviews/reference-audit/soldered-ch340c-usbc/cad/USB-UART_converter.kicad_pcb",
      "cad_sha256": "62c98abb25ccd4408f5575a8ae2d32d629c10f54667484857e03b4c469c30989",
      "drc": "reviews/reference-audit/soldered-ch340c-usbc/evidence/drc.json",
      "image": "reviews/reference-audit/soldered-ch340c-usbc/evidence/top.png",
      "applicability": "USB-C connector, CH340C and UART topology comparison. Reference K1 A6/B6 are D+, A7/B7 are D−, and the schematic/CAD include CH340C U1.",
      "limitations": "Catalog records 61 DRC violations (13 errors), 19 parity issues and 177 ERC violations. Reference is 38.1 × 22.1 mm; Training is 30.05 × 30.05 mm. This does not prove USB SI or DRC quality.",
      "comparisons": [
        {
          "feature": "USB-C D+/D− connector escape to CH340C",
          "reference_measurement": "Reference geometry: K1 A6/B6 D+ at (102.275,113.563)/(102.275,114.563), A7/B7 D− at (102.275,114.063)/(102.275,113.063); U1 pads 5 D+ at (113.165,110.85), 6 D− at (111.895,110.85). Both nets use 0.254 mm F.Cu segments and two F.Cu↔B.Cu vias: D+ at (100.8,114.3), (113.2,112.2); D− at (103.8,113.3), (111.9,112.0). GND zone outline (94.8,102.8)–(132.8,124.8) on F.Cu/B.Cu.",
          "training_correspondence": "J1 A6/B6 /USB_DP at (21.25,7.695)/(20.25,7.695), A7/B7 /USB_DM at (20.75,7.695)/(21.75,7.695); U2 pads 5 /USB_DP (12.475,14.365), 6 /USB_DM (12.475,13.095). Both nets have 0.2 mm traces and two F.Cu↔B.Cu vias each: DP (14.6575,13.4494),(19.1501,8.954); DM (13.79,12.4247),(19.864,6.4323). GND zones span (0.275,0.275)–(29.725,29.725) on F.Cu/B.Cu.",
          "electrical_mechanism": "Both route duplicated USB2 data pins into a CH340C with paired layer transitions and ground copper on both outer layers.",
          "limitation": "Connector footprint/orientation, board dimensions, trace width and coordinates differ; no controlled-impedance stackup or return-path validation was provided. Reference DRC/parity violations remain."
        }
      ]
    },
    {
      "reference_id": "stm8s003-board",
      "revision": "33a9de7cc0fe1a4f574199d9b88009358b950683",
      "areas": [
        "stm8s003_power_decoupling_swim_uart"
      ],
      "cad": "reviews/reference-audit/stm8s003-board/cad/putkiranta.kicad_pcb",
      "cad_sha256": "8016b73dfdef46106759578a61a4924071baec5d3d64a888d855e13ea29ea63f",
      "drc": "reviews/reference-audit/stm8s003-board/evidence/drc.json",
      "image": "reviews/reference-audit/stm8s003-board/evidence/top.png",
      "applicability": "Same STM8S003 package and 2.00 mm JST debug/UART header pitch provide a partial comparison for pad escape and support components.",
      "limitations": "Catalog records 13 DRC violations, 24 schematic parity issues and 74 ERC violations. The reference uses +3.3V and includes RS-485/sensors; Training uses +5V and has different net names and peripheral topology. Reference C3 VCAP net has a PCB/schematic mismatch.",
      "comparisons": [
        {
          "feature": "STM8S003 debug/UART escape and ground/decoupling context",
          "reference_measurement": "U4 pad 18 /SWIM (100.8625,66.775), pad 4 /RESET (95.1375,67.425), pad 2 /TX (95.1375,66.125), pad 3 /RX (95.1375,66.775). /SWIM uses 0.4 mm F.Cu and no via. C1 is 10u, pad 2 GND at (91.875,78.8); one GND zone outline (76,36)–(110,107.8) on F.Cu/B.Cu. J2 JST PH pitch 2.00 mm with GND/TX/RX/+3.3V at x=99.4,101.4,103.4,105.4 mm.",
          "training_correspondence": "U1 pad 18 /SWIM (23.8625,16.375), pad 4 /NRST (18.1375,17.025), pad 2 /UART_TX (18.1375,15.725), pad 3 /UART_RX (18.1375,16.375). /SWIM uses 0.2 mm F.Cu and no via. J3 debug header pitch 1.27 mm; UART J4 pitch 1.27 mm. C3 is 100n /+5V pad 1 (16.275,21.75), /GND pad 2 (14.725,21.75); zones outline (0.275,0.275)–(29.725,29.725) on both outer copper layers.",
          "electrical_mechanism": "Same MCU package/pad function allows comparison of direct SWIM/debug escape; both have ground copper on outer layers and local supply capacitors.",
          "limitation": "Reference’s 2.00 mm JST is not Training’s 1.27 mm debug connector pitch; power voltage, routing width and topology differ, and VCAP parity is unresolved."
        }
      ]
    },
    {
      "reference_id": "j9brown-rgbw-mosfet-driver",
      "revision": "1e8da8da5e80d0645931fdb2b7ad9791fca25044",
      "areas": [
        "rgb_common_anode_low_side_mosfet_power"
      ],
      "cad": "reviews/reference-audit/j9brown-rgbw-mosfet-driver/cad/led-driver.kicad_pcb",
      "cad_sha256": "060fe08e43c2f295e5dbdb422d77987e15c4a70005d08078b364c6cb11d1fd75",
      "drc": "reviews/reference-audit/j9brown-rgbw-mosfet-driver/evidence/drc.json",
      "image": "reviews/reference-audit/j9brown-rgbw-mosfet-driver/evidence/top.png",
      "applicability": "Low-side MOSFET control of common-supply RGBW loads and fuse-protected power distribution provides a topology-level comparison.",
      "limitations": "Catalog records 22 DRC violations and 12 ERC violations. Reference is 12 V nominal, 5–16 V, 3 A total, with four RGBW channels and dual MOSFET packages; Training is +5V, three channels and AO3400A SOT-23. Reference cannot validate Training ampacity or thermal performance. Training RGB connector pitch is 2.00 mm; reference power connector is 3.96 mm.",
      "comparisons": [
        {
          "feature": "Common-supply low-side MOSFET load switching and return",
          "reference_measurement": "Q201–Q304 are dual DMN2041LSD packages; Q201 pads 1/3 LIGHT_GND at (131.52,104.5)/(128.98,104.5), pads 5/6 are LIGHT_G1 at (127.71,109.75)/(128.98,109.75); reference RGBW output segments use 1.6 mm F.Cu. J103 is 3.96 mm pitch with LIGHT_GND pad 1 at (155.25,86.73), input pad 2 at (155.25,82.77). Fourteen GND vias are present in measured board geometry; GND and LIGHT_GND use large F.Cu distribution copper, including 1.6 mm LIGHT_GND tracks.",
          "training_correspondence": "Q1–Q3 AO3400A SOT-23: Q1 pad 2 /GND (22.55,25.0625), pad 3 /LED_R (23.5,26.9375); J2 pin 1 /+5V (19,26), pin 2 /LED_R (17,26), pin 3 /LED_G (15,26), pin 4 /LED_B (13,26), 2.00 mm pitch. /LED_R uses 0.2 mm segments and one via at (17.9017,27.513); /LED_G via (8.9496,26.6963); /LED_B via (16.9652,23.6335). Five GND vias total; separate GND zones on F.Cu/B.Cu.",
          "electrical_mechanism": "Both switch load current through low-side MOSFETs while the common supply feeds the external LED load and ground provides the MOSFET return.",
          "limitation": "Different MOSFET footprints, input voltage, channel count, connector pitch and current. The comparison is about switching topology only; trace capacity, thermal rise and return impedance require Training current/stackup data."
        }
      ]
    }
  ],
  "next_task": "Before any routing, locate or validate a reference with matching Training topology and constraints for the specific route being considered. Confirm the Training schematic, board-to-schematic parity and native DRC/ERC using the pinned source via the correct available source path and writable KiCad configuration. For USB, establish stackup, speed and impedance/return requirements, then inspect rendered filled copper around both data-pair transitions and compare a validated matching USB-C/CH340C source. For STM8, resolve VCAP and other schematic/net parity discrepancies and validate capacitor-to-pin loop requirements against the device documentation. For RGB outputs, determine expected per-channel current, connector rating, copper weight and thermal constraints; compare against a three-channel +5 V AO3400A class reference or calculate with validated inputs. Preserve the board and record the exact native CLI command/error evidence. Do not route until reference and geometry preflight are complete.",
  "status": "blocked",
  "reason": "Required references and geometry were inspected, but fresh native checks of the pinned Training PCB/schematic could not be completed: the supplied source path D:\\codex\\Training-loop-state\\source\\reviews\\autonomous\\smoke-20261129\\stm8_rgb_usb_c_v2.kicad_pcb is absent in this workspace, and KiCad CLI reported configuration/registry/cache write failures and could not load the board. The RGB reference has only topology-level applicability, while STM8 power/VCAP and RGB current/thermal applicability remain unresolved. No project board changes were made; no routing recommendation is cleared.",
  "blocker_class": "infrastructure"
}