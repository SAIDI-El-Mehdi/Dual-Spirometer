# Dual-Spirometer (SpiroSync) 🫁🔌

An advanced, fully integrated mechatronics project designing a high-precision **Dual-Channel Spirometer** for respiratory monitoring. This project bridges complex fluid dynamics casing design, custom embedded hardware, and multiphysics verification.

---

## 🚀 Key Engineering Dimensions

*   **Mechanical & CAD Design (CATIA V5):** Aerodynamic engineering utilizing a specialized Venturi tube structure optimized for high-sensitivity differential pressure mapping. Includes internal structural support arrays for modular electronics packaging.
*   **Hardware Architecture (PCB Design):** Custom electronic routing built around the **ESP32** microcontroller, integrating optimized power delivery nodes (TP4056 lithium charging modules, LiPo cell integration, and Type-C interfaces) and precise pressure transducer layouts (MPX series).
*   **Multiphysics Validation:** Finite Element Analysis (FEA) and Computational Fluid Dynamics (CFD) conducted inside **ANSYS Workbench** to map flow velocity profiles, trace pressure drop thresholds, and validate structural chassis reliability.

---

## 📊 System Architecture & CAD Previews

### 1. Full 3D Product Assembly Overview
The external enclosure features ergonomic handheld contours, a secure modular breathing coupling, and isolated internal chambers to split sensitive sensor lines.

<p align="center">
  <img src="Image%20projet/complet.png" alt="SpiroSync Full Assembly" width="750">
</p>

### 2. Internal Layout & Component Configuration
Detailed orthographic and isometric cutaways displaying the precise physical alignment between the integrated Venturi core block and the ESP32 hardware chassis shield.

<p align="center">
  <img src="Image%20projet/4vues.png" alt="SpiroSync Internal Components Layout" width="800">
</p>

### 3. Structural Alignment Views
Multi-angle front and profile alignments indicating exact physical dimensional constraints, parting lines for injection molding considerations, and fastening mechanics.

<p align="center">
  <img src="Image%20projet/4%20vue%20en%20face%20.png" alt="Multiview Inspection" width="800">
</p>

---

## 📂 Repository Breakdown

```text
Dual-Spirometer/
├── Image projet/             # High-resolution CATIA V5 render sheets and internal layouts
├── PCB spirometre/           # Custom hardware schematics and board design assets
├── Projet Fin/               # Native CATIA files (.CATProduct, .CATPart), STL files, and ANSYS environments
└── spirometer/               # Project presentation folders and complete SpiroSync technical documentation
