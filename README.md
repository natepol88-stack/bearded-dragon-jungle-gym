<p align="center">
  <img src="docs/images/hero.png" alt="SolidWorks model of the jungle gym with FURY engraved on the front" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-ready%20to%20test%20print-CC0033?style=flat-square" alt="Status: ready to test print">
  <img src="https://img.shields.io/badge/CAD-SolidWorks-1f6feb?style=flat-square" alt="SolidWorks">
  <img src="https://img.shields.io/badge/material-PETG-333333?style=flat-square" alt="PETG">
  <img src="https://img.shields.io/badge/supports-none-2da44e?style=flat-square" alt="No supports">
  <img src="https://img.shields.io/badge/hardware-none-2da44e?style=flat-square" alt="No hardware">
</p>

# Bearded Dragon Jungle Gym

A 3D printed climbing structure for Fury, my adult male bearded dragon, designed in SolidWorks. He kept climbing on building sets that were never meant to hold him, so this one is sized for him: a ramp, a landing, a basking deck and two hides, with his name engraved on the front.

> **Why two parts:** my first version printed as one piece, but it needed about 23.5 hours and 783 g of filament in a single job. This version is **two thin-walled parts that hook together**, plus small leveling shoes, with no supports, bolts or glue.

## How it goes together

<p align="center">
  <img src="docs/images/exploded.png" alt="Ramp and deck pulled apart, showing the two hooks" width="85%">
</p>

Lift the ramp about 5 mm, push its two hooks through the slots in the deck wall, and lower it. Its own weight keeps it locked, and it lifts back out for cleaning.

## One piece or two?

I sliced both versions with the same settings (0.2 mm layers, 3 walls, 15% infill, generic PETG).

| | One piece | Two parts + shoes |
|---|:---:|:---:|
| Total print time | 23.5 h | **16.5 h** |
| Longest single print | 23.5 h | **8.3 h** |
| Filament | 783 g | **496 g** |
| Lost if a print fails | Everything | One part |

Most of the savings come from thinner walls, not from the split itself. Splitting lets each part lie on its side, so the thin walls print without supports and the layers run along the length of the deck and ramp.

*Times are estimates from a Creality K1 Max profile. Other printers will differ.*

## The design

<p align="center">
  <img src="docs/images/hide-side.png" alt="Hide side, showing the doorway through to the space under the ramp" width="85%">
</p>

| Feature | Size |
|---|---|
| Footprint | 240 × 240 mm (9.4 × 9.4 in) |
| Basking deck | 240 × 125 mm (9.4 × 4.9 in), 165 mm (6.5 in) high |
| Ramp | 112 mm (4.4 in) wide, about 37° |
| Landing | 146 mm (5.7 in) high, one small step below the deck |
| Main hide | Under the deck, open at the front and side |
| Second hide | Under the ramp, through a 93 mm (3.7 in) wide doorway |
| Name | 22 mm tall letters, engraved 1.5 mm deep |

- **Deck height:** the tank is 15 in tall with a 100 W lamp on top, so I kept the deck at 6.5 in to leave about 8.5 in below the lamp.
- **Grip:** rungs on every climbing surface, with gaps for strips of liner.
- **Safety:** low curbs on the outer edges, and a wall under the ramp that stops him crawling into the narrow end.
- **Uneven floor:** the back of the tank is felt that sits about 1/4 in lower than the tile, so slip-on shoes level the back.

## Strength

I ran a finite element check on both parts, pressing on the weakest spots with **2 kg, about four times his expected weight**. The first run showed the front corner of the deck moving about 15 mm, so I widened the upright beside the front opening from 10 to 35 mm.

| Load of 2 kg on | Movement | Peak stress |
|---|:---:|:---:|
| Deck, middle | 1.6 mm | 2.8 MPa |
| Deck, outer edge | 2.8 mm | 3.8 MPa |
| Deck, front corner | 2.4 mm | 2.4 MPa |
| Ramp, inner edge | 1.8 mm | 4.3 MPa |
| Landing, front inner edge | 2.0 mm | 3.7 MPa |

Printed PETG is reported to pull apart at around 30 MPa between layers, its weakest direction. This is a simulation of a simplified model at room temperature, not a test of the printed part.

**Limits for use**
- **Load:** keep it to one bearded dragon, and never press or load it with more than 2 kg. A separate buckling estimate put the weakest spot, the outer back corner, at about 3.7 kg in the worst case.
- **Setup:** always hook both parts together, fit the leveling shoes so nothing rocks, and put the open side of the deck against the tank wall so a hard jump can't tip it.
- **Heat:** PETG starts to soften at roughly 60 to 70 °C. Measure the deck after the lamp has been on for a few hours, and don't use it if any spot reaches 50 °C.
- **Wear:** stop using it if a wall bows or the hooks crack or turn white.

## Printing

Every STL is already in its print orientation. Print one of each file. Full settings are in the [printing instructions](docs/PRINTING.md).

| File | What it is | Bed size × height | Time | Filament |
|---|---|---|:---:|:---:|
| [`1_Deck.stl`](STL/1_Deck.stl) | Deck, hide and nameplate | 171 × 240 × 125 mm | 8.3 h | 264 g |
| [`2_Ramp.stl`](STL/2_Ramp.stl) | Ramp and landing | 154 × 240 × 124 mm | 7.0 h | 203 g |
| [`3_Leveling_Shoes.stl`](STL/3_Leveling_Shoes.stl) | Three shoes each of 5, 6 and 7 mm | 58 × 94 × 15 mm | 1.2 h | 28 g |

**Settings:** PETG, 0.2 mm layers, 3 walls, 15% infill, 5 mm brim, supports off.

1. Print the shoes first. They are quick, and they show whether the slots fit the 2.4 mm walls.
2. Print the deck and the ramp, then hook them together.
3. Slide three matching shoes on at the back: two under the deck's back wall and one under the ramp's side wall.
4. Add grip liner between the rungs.
5. Press lightly on the deck edges (under 2 kg) to check that nothing slips, then check the deck temperature under the lamp with an infrared thermometer before he uses it.

## Repository layout

```text
bearded-dragon-jungle-gym/
├── STL/                      # print these
│   ├── 1_Deck.stl
│   ├── 2_Ramp.stl
│   └── 3_Leveling_Shoes.stl
├── CAD/                      # editable SolidWorks parts and assembly
├── docs/
│   ├── PRINTING.md           # full print settings and steps
│   ├── strength_check.py     # finite element strength check
│   ├── images/               # renders and concept sketch
│   ├── concept_sketch.py     # draws the concept sketch
│   ├── orient_for_print.py   # turns SolidWorks exports for printing
│   └── check_stl.py          # checks the STLs
└── archive/
    └── one-piece-version/    # first design, kept for reference
```

<details>
<summary>Earlier versions</summary>

**One-piece version:** the same idea with 5 to 6 mm walls. The loose discs are its leveling feet.

<img src="archive/one-piece-version/render.png" alt="One-piece version" width="70%">

**Concept sketch:** an early layout, planned as six bolted parts.

<img src="docs/images/concept-sketch.png" alt="Concept sketch with ramp-side, hide-side, side and top views" width="100%">

</details>

## Roadmap

- [x] Tank measurements and concept
- [x] One-piece SolidWorks model
- [x] Lighter two-part redesign
- [x] Fit, overhang, slicing and strength checks
- [ ] Print it
- [ ] Add grip and check the deck temperature
- [ ] Photos of Fury using it

---

<p align="center">
  Built by <a href="https://natepolishook.com"><b>Nate Polishook</b></a>, Mechanical Engineering @ Rutgers University<br>
  <a href="https://www.linkedin.com/in/nate-polishook">LinkedIn</a> ·
  <a href="https://github.com/natepol88-stack">GitHub</a>
</p>
