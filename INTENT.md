# Intent

This project captures the mechanical design of a case for the Silkscreen e-reader.

## Background

Silkscreen ([silkscreenreader.com](https://silkscreenreader.com)) is an open-hardware mainboard for building a pocket e-paper reader. Ian Chasse ([@iandchasse](https://github.com/iandchasse)) designs it. The builder picks the screen, battery, buttons, and case, and the reader runs open firmware such as CrossPoint.

## Upstream designs

This case is based on two upstream repositories:

- [iandchasse/silkscreen-pcb](https://github.com/iandchasse/silkscreen-pcb) holds the PCBA in KiCad 9: schematic, layout, BOM, and the board's 3D model. The board measures 60 × 111 mm and is built around 4.26-inch GoodDisplay e-paper panels.
- [iandchasse/silkscreen-enclosures](https://github.com/iandchasse/silkscreen-enclosures) holds the reference 3D-printed cases for the 4.26-inch and 3.68-inch screens: CadQuery source, checks, and OrcaSlicer print files.

This case is an original design, modeled around the PCB's 3D model. It does not reuse geometry from silkscreen-enclosures.

Both upstream repositories use the CERN-OHL-S v2 license, and this project uses it too, for consistency. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

## Scope

- The case fits the 4.26-inch screen only.
- The design is complete in [Onshape](https://cad.onshape.com/documents/b4a3601ac8d0b546bcc7ac7e/v/94ed730178c7f928a0faa08a/e/a608625fe09a66e9d7ef4b90), which remains the source of truth. This repository publishes exports of it. The link points to a fixed version of the document, so it must be updated when a new version is exported.

## Contents

- A link to the Onshape design.
- STEP exports, so others can edit the case in any CAD tool.
- 3MF print files: OrcaSlicer projects with the parts assembled and no printer-specific settings, so they work on any printer.
- A README with print settings, the hardware list (screws, heat-set inserts), and assembly steps.

## Variants

Each variant gets its own 3MF file. The case varies along three options:

- Side button layout, one of five:
  - All buttons.
  - Left side only.
  - Right side only.
  - One button per side.
  - Power button only.
- With or without access to the debug port.
- Screw bosses for self-tapping screws or for threaded heat-set inserts.

Every combination gets a 3MF file, for 20 variants (5 × 2 × 2).

## Repository conventions

- The default branch is `main`.
- STEP and 3MF files go in plain Git, without Git LFS, because they are small and change rarely.
- The repository is published publicly on GitHub as [310weber/silkscreen_case](https://github.com/310weber/silkscreen_case).
- STEP exports go in `step/`.
- 3MF files go in `3mf/<screws>/<debug>/`, where `<screws>` is `self tapping` or `threaded inserts`, and `<debug>` is `debug port` or `no debug`.
- Each 3MF file is named `silkscreen_case <version> - <screws> - <debug> - <buttons>.published.3mf`, where:
  - `<version>` is the Onshape version, such as `V71 (r1.0)`.
  - `<screws>` is `self tapping` or `threaded inserts`.
  - `<debug>` is `debug port` or `no debug`.
  - `<buttons>` is `all buttons`, `left buttons`, `right buttons`, `one-per-side buttons`, or `power button only`.

  For example: `3mf/threaded inserts/no debug/silkscreen_case V71 (r1.0) - threaded inserts - no debug - left buttons.published.3mf`.
