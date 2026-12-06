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

Last updated: 2026-12 (v1.3.0). Please report new issues on GitHub.

### Standard-cell timing (Liberty)
1. **BPR input pin capacitance is ~2x FSPR** (#19). Re-characterization of the BPR Liberty library is in progress.
2. **Load limits.** `max_transition` is 160 ps in both libraries. It is the last input-slew index point and the characterization validity limit. In both libraries, each cell has a load index scaled to its drive strength, so every output reaches a 160 ps transition inside its table. Output `max_capacitance` = min(0.9 x the load where the output transition is 160 ps at a 160 ps input slew, the last load index point) (FSPR #48, BPR #39). Constraint and minimum pulse width tables are unchanged. See `PDK Development/characterization/rvt_load_index`.
3. **Single corner; RVT and LVT.** The released Liberty files cover RVT and LVT at TT, 0.7 V, 25 °C (`*_rvt_nldm` and `*_lvt_nldm`). The LVT libraries use the same characterization flow, load index rule and `max_capacitance` rule as RVT (see `PDK Development/characterization/rvt_load_index`). In the BPR LVT library, `DFFHx1` has no CK to RESET `removal_rising` arc (it could not be characterized). The LVT NDMs are in `PnR-Synopsys/*/NDM_LVT/`, separate from the RVT NDMs in `NDM/`. Load RVT or LVT, not both (same cell names). For the Front-side sample flows, `scripts/setup_pdk_root.sh <PDK_ROOT> lvt` builds an LVT `PDK_ROOT`; the default is RVT. LVT SPICE models are in `PDK Development/*/MODEL`. The RVT and LVT cards use the same model names (`NMOS_LVT`/`PMOS_LVT`), so include only one card at a time. There are no HVT or SS/FF models (#28).
4. **Cell `area` is 0** in the BPR Liberty file (#15). Synthesis area reports are 0. Use the LEF `SIZE` for cell area. FSPR: `area` is the LEF `SIZE` width x height in µm² (#40).

### Cell views
5. **FSPR OpenAccess views are older 5-track views.** The OpenAccess views in `PDK Development/Front-side Version/STD-CELLS` use the older 5-track (120 nm) layout. The LEF and Liberty use 6-track (144 nm) cells. Use the 144 nm GDS and CDL in `PDK Development/Front-side Version/GDS` and `CDL`.
6. **BPR GDS** is in `PDK Development/Dual-side Version/GDS`. Known mismatches with the BPR LEF: `DHLx1` LEF `SIZE` is wider than the layout (0.714 vs 0.504 µm), `OAI21x1` LEF pin and OBS M1 shapes differ from the layout metal by 3–6 nm, and `XNOR3x1` has no boundary shape. Set `DHLx1` as `dont_use` for BPR P&R in this release. `INVx1`, `INVx2` and `INVx3` have a 20 nm GCut rail (other cells use 26 nm), so they fail `GCUT.3` when placed next to other cells. Fixes are planned for the next major release.
7. **Schematic device sizes do not match the SPICE models.** Use the SPICE model cards as the reference: sheet width 30 nm (FSPR) or 20 nm (BPR), 3 stacked sheets, gate length 12 nm.
8. **`MUX2x1` is an inverting multiplexer.** Its logic function is `Y = (!A * !S) + (!B * S)`.

### Technology & library scope
9. **No mask colors** (#30). The technology files do not model multi-patterning colors.
10. **No backside pad or RDL** below `MB2` in the dual-side (BPR) kit (#31).
11. **`MBPR_MB1` via is wider than the MBPR rail** (60 nm vs 25 nm) (#29).
12. **Synopsys TF pitches** for M1–M3 (and MBPR in BPR) differ from the tech LEF.
13. **Library cell scope.** FSPR has no tap, filler, tie, clock-gate (ICG) or delay cells. BPR has tie and filler cells (`TIEHIx1`, `TIELOx1`, `FILLx1/2/4/8`) in add-on files named `*_tiefill.*`; load them in addition to the main LEF and Liberty. `FILLx1` alone violates the select minimum-width rule; it is clean when placed between other cells, except next to `INVx1`/`INVx2`/`INVx3` (see item 6). BPR has no tap, ICG or delay cells.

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
