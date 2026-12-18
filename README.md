# USC-3N-2D (3nm PDK for 2D ICs)
USC-3N-2D is an open-source 3nm Process Design Kit (PDK) for 2D ICs developed by the <a href="https://sites.usc.edu/sccad"> Southern California Computer-Aided Design (SCCAD) Lab</a> at the University of Southern California (USC). This PDK is intended for academic research and educational use, and enables exploration of advanced-node physical design, device–interconnect interactions, and design-technology co-optimization (DTCO). Our key features include:
- Customizable PDK – Enables researchers to <a href="https://github.com/SCCAD-LAB/USC-3N-2D/tree/main/PDK%20Development">modify PDK contents</a> including device, interconnect, cells, and place/route flow and explore new design methodologies.

- Dual-side BEOL support – Enables backside routing for power, clock, and signals. Our standard cells for backside power delivery networks (BS-PDN) integrate buried power rails (BPR) to improve routing efficiency and power integrity.

- Broad tool compatibility – Compatible with <a href="https://github.com/SCCAD-LAB/USC-3N-2D/tree/main/PnR-OpenROAD">OpenROAD</a>, <a href="https://github.com/SCCAD-LAB/USC-3N-2D/tree/main/PnR-Cadence">Cadence</a>, and <a href="https://github.com/SCCAD-LAB/USC-3N-2D/tree/main/PnR-Synopsys">Synopsys</a> physical design flows. Reference collateral includes <a href="https://github.com/SCCAD-LAB/USC-3N-2D/tree/main/Sample%20Designs/USC-3N-2D-Samples.pdf">sample layouts & PPA data</a>, netlists, flow scripts, and DEF files for 6 designs.


<div align="center">
<table border="0">
  <tr>
    <td align="center">
  <img src="Sample%20Designs/openpiton-place.png" width="300"><br>
OpenPiton placement <br>using our 3nm PDK and OpenROAD EDA
    </td>
    <td align="center">
  <img src="Sample%20Designs/openpiton-route.png" width="300"><br>
OpenPiton routing <br>using our 3nm PDK and OpenROAD EDA
    </td>
  </tr>
</table>
</div>

## Methodology
Our device model is developed from physics-based TCAD simulations of nanosheet FETs, calibrated to IMEC’s 3 nm reference data, and translated into a BSIM-CMG compact model through curve fitting for circuit-level applications. The interconnect model is constructed by scaling the ASAP7 PDK according to IRDS projections, assigning resistance and capacitance values from the literature, and generating RC parasitics using extraction tools such as StarRC.

Our DRC rule deck is derived from the GT3 PDK, extended with constraints from published 3 nm GAAFET and BPR research, and implemented as Synopsys IC Validator runsets for academic DTCO use. Similarly, the PEX rule deck is a predictive extraction technology built from ITF/ICT interconnect definitions using StarRC and Quantus/QRC, based on ASAP7-style BEOL scaling and extended to support 3 nm GAAFET, BPR, and backside PDN structures. This overall methodology follows the approach described in our <a href="https://sites.usc.edu/sccad/islped23-sandra">reference paper</a>.

## Use Cases
USC-3N-2D 3nm is well suited for DTCO research, CAD tool development, and architectural exploration at advanced technology nodes, particularly for analyzing the impact of emerging device architectures, interconnect schemes, and power delivery strategies. It provides a practical platform for benchmarking PnR tools (Cadence, Synopsys, OpenROAD) in a “3 nm–like” environment and for exploring design concepts beyond the limits of legacy PDKs. When used alongside ASAP7, it enables more robust cross-node validation of observed trends.

The USC-3N-2D kit is internally consistent and sufficiently complete to support end-to-end digital implementation, enabling meaningful qualitative analysis.

## Ways to Customize the PDK
USC-3N-2D supports customization through its open, modular structure, with directly editable device models, interconnect definitions (tech LEF/RC), standard cell libraries, and PnR flows. Users can modify parameters, extend or redesign cells, and adjust implementation flows, then evaluate the impact using the provided end-to-end flow and sample designs. Although these updates are largely manual, the transparency enables flexible, full-stack experimentation.

## Room for Improvement
Current limitations include the lack of silicon-calibrated device and interconnect models, a relatively small standard cell library, and simplified signoff infrastructure (DRC/LVS, variability, reliability, extraction). Limited co-optimization across devices, interconnect, and libraries can also lead to skewed PPA if not carefully managed. Enhancing model calibration, expanding libraries, and incorporating more realistic variation and manufacturing constraints would significantly improve accuracy, credibility, and usability. 
(*We welcome your contributions in helping us address and overcome these limitations.*)

## Example PnR Runs

The table below maps each front-side PnR example to its corresponding README, run scripts, and data directories.
| Tool | Design | README | Data Files |
| --- | --- | --- | --- | 
| Cadence  | ECG | [README](PnR-Cadence/Front-side%20Version/Runfiles/README.md) | [ECG](Sample%20Designs/PnR%20Sample-Cadence/ecg) |
|   | OpenPiton | [README](PnR-Cadence/Front-side%20Version/Runfiles/README.md) | [OpenPiton](Sample%20Designs/PnR%20Sample-Cadence/openpiton) |
| Synopsys |ECG | [README](PnR-Synopsys/Front-side%20Version/Runfiles/README.md) | [ECG](Sample%20Designs/PnR%20Sample-Synopsys/ecg) |
|  | OpenPiton | [README](PnR-Synopsys/Front-side%20Version/Runfiles/README.md)|  [OpenPiton](Sample%20Designs/PnR%20Sample-Synopsys/openpiton) |
| OpenROAD | ECG | [README](PnR-OpenROAD/Front-side%20Version/OpenROAD_Runfiles/README.md) | [ECG](Sample%20Designs/PnR%20Sample-OpenROAD/ecg) |
|  | OpenPiton | [README](PnR-OpenROAD/Front-side%20Version/OpenROAD_Runfiles/README.md)| [OpenPiton](Sample%20Designs/PnR%20Sample-OpenROAD/openpiton) |

## Publication
- PDK development: <a href="https://sites.usc.edu/sccad/islped23-sandra">Sandra Shaji, et al, “A Comparative Study on Front-Side, Buried and Back-Side Power Rail topologies in 3nm Technology Node”, ACM/IEEE International Symposium on Low Power Electronics and Design, 2023.</a>
- Backside power routing using the PDK: <a href="https://sites.usc.edu/sccad/files/2026/05/vlsi24-1.pdf">Pruek Vanna-iampikul, et al, “Back-side Design Methodology for Power Delivery Network and Clock Routing”, IEEE Symposium on VLSI Technology & Circuits, 2024.</a>
- Backside clock routing using the PDK: <a href="https://sites.usc.edu/sccad/3649329.3657333">Nesara Eranna Bethur, et al, “GNN-assisted Back-side Clock Routing Methodology for Advance Technologies”, ACM Design Automation Conference, 2024.</a> 

## Contributors
We gratefully acknowledge the following contributors:
| Name | Contribution |
| --- | --- |
| Junsik Yoon (Synopsys) | PDK development |
| Sandra Shaji (Samsung) | PDK development |
| Sungwoo Jung (Georgia Tech) | PDK update and documentation |
| Zheng Yang (Georgia Tech) | OpenROAD setup and compatibility |

## Known Issues

Last updated: 2026-12 (v2.0). Please report new issues on GitHub.

### Standard-cell timing (Liberty)
1. **Native v111 characterization (v2.0).** The RVT and LVT Liberty files are characterized with the published BSIM-CMG v111 cards (Spectre `bsimcmg` 111.21), not with a converted v110 card. The BPR input pin capacitance is now lower than FSPR (INVx1 `A`: BPR 0.32 fF, FSPR 0.46 fF; it was ~2x FSPR with the v110 card, #19). The netlists are the released per-cell DSPFs; FSPR DFFHx1 still has the clock connection of #88. See `PDK Development/characterization/v111_template`.
2. **Table template and load limits (#101).** The table template is measured on the cells, not scaled from ASAP7. `max_transition` is 120 ps (about 8 x the FO4 output slew). The slew index runs from the fastest output transition of the library to 120 ps. Each cell has its own load index, from the smallest input pin capacitance of the library to the load where the cell reaches 120 ps. Output `max_capacitance` = min(0.9 x the load where the output transition is 120 ps at a 120 ps input slew, the last load index point). See `PDK Development/characterization/v111_template`.
3. **Single corner; RVT and LVT.** The Liberty files cover RVT and LVT at TT, 0.7 V, 25 °C (`*_rvt_nldm` and `*_lvt_nldm`), with the same native v111 flow and table method (`PDK Development/characterization/v111_template`). Cell names carry the stack and the Vt: `<cell>_<STACK>_<VT>`, for example `INVx1_FSPR_RVT`, `INVx1_FSPR_LVT`, `INVx1_BPR_RVT` (Liberty, LEF, GDS, CDL, NDM), so RVT and LVT (and FSPR and BPR) libraries can be loaded together. Each Liberty cell has `threshold_voltage_group` (`RVT` or `LVT`). The tie and filler cells are RVT only. The Synopsys `.db` files and NDMs are compiled by `scripts/build_std_db_ndm.sh` (`NDM/*_rvt.ndm`, `NDM_LVT/*_lvt.ndm`). For the Front-side sample flows, `scripts/setup_pdk_root.sh <PDK_ROOT> lvt` builds an LVT `PDK_ROOT`; the default is RVT. There are no HVT or SS/FF models (#28).
4. **Cell `area`** is the LEF `SIZE` width x height in µm² in both libraries (FSPR #40, BPR #15).

### Cell views
5. **FSPR OpenAccess abstract views are older 5-track views.** The FSPR OpenAccess layout views in `PDK Development/Front-side Version/STD-CELLS` are 6-track (144 nm) and match the GDS and LEF (#41). The `abstract` views are not updated and use the older 5-track (120 nm) cells. Use the FSPR LEF for place and route.
6. **BPR GDS** is in `PDK Development/Dual-side Version/GDS`. The BPR cell LEF matches this GDS for all 75 cells (#34, and the 18 cells added in v2.0). All BPR cells have a 26 nm GCut rail. Before v2.0, `INVx1`, `INVx2` and `INVx3` had a 20 nm rail: it gave `GCUT.3` next to other cells, and LVS shorted the gates of abutted cells through the LIG rail (#103).
7. **Schematic W is the drawn active width.** The schematic views are generated from the LVS netlists in `PDK Development/*/CDL` (#42). Device W and L are the values that ICV extracts from the GDS: L = 12 nm, W = 40 nm (most FSPR devices) or 30 nm (most BPR devices). The SPICE model cards use a sheet width of 30 nm (FSPR) or 20 nm (BPR) with 3 stacked sheets. The LVS decks do not compare W and L.
8. **`MUXI2x1` is an inverting multiplexer.** Its logic function is `Y = (!A * !S) + (!B * S)`. Before v2.0 it was named `MUX2x1`. Netlists that use `MUX2x1` must change to `MUXI2x1`. The sample netlists and DEFs use `MUXI2x1`. The two OpenROAD sample `.db` files (`Sample Designs/PnR Sample-OpenROAD/*/*.db`) still use `MUX2x1` until they are regenerated.
9. **LVT cells differ from RVT only in timing.** The LVT Liberty files are characterized with the LVT SPICE card; the layout, the LVS netlist and the SPICE cards are not changed for LVT. The LVT GDS, CDL and LEF (`*_lvt.gds`, `*_lvt.cdl`, `*_lvt.lef`) are copies of the RVT files with the LVT cell names: no Vt layer is drawn (the TF defines `LVT` and `SLVT` layers, but no cell uses them), and the CDL has one device type (`nmos_rvt`/`pmos_rvt`) for both Vts, so LVS does not tell LVT from RVT. The RVT and LVT SPICE cards use the same model names (`NMOS_LVT`/`PMOS_LVT`), so include only one card at a time.

### Technology & library scope
10. **No mask colors** (#30). The technology files do not model multi-patterning colors.
11. **Backside RDL and pad values are assumptions.** The dual-side (BPR) kit has a backside RDL (`BRDL`), a via `VRDL` from `MB2` and a pad opening (`BPAD`) below `MB2` (#31). The values come from published backside power and RDL/bump work, not from a foundry. StarRC files include them; the Quantus `.tch` does not. See `PDK Development/Dual-side Version/BACKSIDE_RDL.md`.
12. **`MBPR_MB1` (VTSV) via size** (#29). The VTSV cut is 60 x 15 nm, so the via fits on the 25 nm MBPR rail. Table 3 of the manuals still lists 60 x 60 nm. The DRC deck has no VTSV or MB1 rules. The ITF lists VTSV as `AREA=0.000900 RPV=20`, the 60 x 15 nm cut. StarRC computes the via resistance as R = RPV x AREA / cut area, so one cut is 20 Ω (the same value as the old `AREA=0.0036 RPV=5`). The QRC `.ict` also gives 20 Ω per cut (#31), but the `.tch` was not regenerated and still uses 5 Ω per cut (see `BACKSIDE_RDL.md`). The `.ict` still lists VTSV `min_width 0.025`. Tip: extend the MB1 stripes 30 nm past the outer (core-edge) MBPR rails. If you do not, the tools skip the via at these rails, or Innovus moves the via off the rail (`MBPR.4`).
13. **Routing rules vs. the DRC deck** (#87, #106). The TF and the tech LEF have the same pitch, width and spacing. For M1–M3 they use the deck width and spacing (12 nm). The M1 pitch is 24 nm (width + spacing). It does not divide the 42 nm site width, so the M1 tracks do not line up with all cell pins. The files do not model the corner spacing (M1.5/M2.5/M3.5, 15 nm), the M2 end-to-end spacing (M2.4, 17 nm) or the minimum length (M2.2/M3.2, 24 nm). Run DRC (ICV) after routing.
14. **Library cell scope.** FSPR and BPR have tie and filler cells (`TIEHIx1`, `TIELOx1`, `FILLx1/2/4/8`) in add-on files named `*_tiefill.*`; load them in addition to the main LEF and Liberty (the FSPR Innovus and ICC2 scripts read them from `2d_lef`, `2d_db` and `2d_ndm`). In both kits `FILLx1` alone violates the select minimum-width rule; it is clean when placed between other cells. Since v2.0 both kits also have more drive strengths (AND2x2/x4, AND3x2, OR2x2/x4, OR3x2, NAND2x4, NOR2x4, AOI21x2, OAI21x2, BUFx12, BUFx16, DFFHQNx2), the delay (hold) buffers `HBx1`–`HBx4` and the clock gate `ICGx1` (`GCLK = CK · latch(EN + SE)`, Liberty `clock_gating_integrated_cell : "latch_posedge_precontrol"`) in the main LEF, GDS, CDL, Liberty and NDM. Neither kit has tap cells.

## Future Plans
We plan to support the following contents in the future:
- USC-3N-3D: 3nm PDK, ADK, and scripts for 3D IC design and simulation
- USC-3N-25D: 3nm PDK, ADK, and scripts for 2.5D IC design and simulation

## Contact
For questions or contributions, please contact the SCCAD Lab: Robert Huang (yhhuang@gatech.edu), Sungwoo Jung (sw.jung@gatech.edu), or Sung Kyu Lim (limsung@usc.edu).


## Acknowledgements

The development of this 3nm GAA PDK was made possible by referencing the following open-source PDKs. We gratefully acknowledge the contributions of the following projects, whose prior work served as valuable references throughout this development:

- ASAP7 PDK: https://github.com/The-OpenROAD-Project/asap7
- NCSU FreePDK3: https://github.com/ncsu-eda/FreePDK3
- GT3 PDK: https://github.com/azadnaeemi/GT3
- FakeRAM2.0: https://github.com/ABKGroup/FakeRAM2.0
