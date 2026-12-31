<p align="center">
  <img src="docs/images/render-ramp-side.png" alt="SolidWorks model of the jungle gym with FURY engraved on the front" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-ready%20to%20test%20print-CC0033?style=flat-square" alt="Status: ready to test print">
  <img src="https://img.shields.io/badge/CAD-SolidWorks-1f6feb?style=flat-square" alt="SolidWorks">
  <img src="https://img.shields.io/badge/material-PETG-333333?style=flat-square" alt="PETG">
  <img src="https://img.shields.io/badge/build-one--piece%203D%20print-2da44e?style=flat-square" alt="One-piece 3D print">
</p>

# Bearded Dragon Jungle Gym

A 3D printed climbing structure for Fury, my adult male bearded dragon, designed in SolidWorks. He kept climbing on building sets that were never meant to hold him, so this one is sized for him: a ramp, a landing, a basking deck and a hide, with his name engraved on the front.

> **The core problem:** a climber with a deck, ramp and hide would normally need supports or several bolted parts. This one is shaped to print standing on its back wall, so it comes off the printer as **one piece with no supports, bolts or inserts**.

## The design

| Hide side | Front |
|:---:|:---:|
| <img src="docs/images/render-hide-side.png" alt="Hide side of the model" width="100%"> | <img src="docs/images/render-front.png" alt="Front of the model" width="100%"> |

| Feature | Size |
|---|---|
| Base footprint | 240 × 240 mm (9.4 × 9.4 in) |
| Basking deck | 240 × 125 mm (9.4 × 4.9 in), 165 mm (6.5 in) high |
| Ramp | 110 mm (4.3 in) clear width, 36° |
| Landing | 130 mm (5.1 in) high, with a half step up to the deck |
| Hide | Under the deck, open at the front and one side |
| Name | 22 mm tall letters, engraved 2 mm deep |

**Why it looks this way**

- **Deck height:** the tank is only 15 in tall with a 100 W lamp on top, so the deck is 6.5 in high instead of the 12 in I first planned. That leaves 8.5 in to the lamp.
- **Grip:** rounded rungs on every climbing surface, with 16 to 20 mm gaps for strips of liner.
- **Safety:** rounded edges where he climbs, low curbs on the drops, and the space under the ramp sealed so he can't get wedged in it.
- **Uneven floor:** the back of the tank is felt that sits about 1/4 in lower than the tile. Press-in feet 5, 6 and 7 mm thick level the back.

## Printing

Open [`STL/Fury_Jungle_Gym.STL`](STL/Fury_Jungle_Gym.STL). It is already in print orientation, standing on its back wall, with the feet beside it.

| Setting | Value |
|---|---|
| Material | PETG |
| Print volume needed | 240 × 209 × 240 mm, plus brim |
| Supports | Off |
| Walls / infill | 3 walls, 15% |
| Brim | 5 to 8 mm |
| Filament | About 0.85 kg (estimate, check the slicer) |

The two rear feet press into the sockets under the back edge. The smallest pair is 5 mm thick, the middle pair 6 mm and the largest pair 7 mm.

**Before he uses it:** measure the deck temperature under the lamp with an infrared thermometer.

## Repository layout

```text
bearded-dragon-jungle-gym/
├── CAD/Fury_Jungle_Gym.SLDPRT   # editable SolidWorks part
├── STL/Fury_Jungle_Gym.STL      # ready to slice
└── docs/
    ├── images/                  # renders and concept sketch
    ├── concept_sketch.py        # draws the concept sketch
    └── check_stl.py             # checks the exported STL
```

<details>
<summary>Original concept sketch</summary>

The first idea was six bolted parts. The final model keeps the same ramp and deck but prints in one piece.

<img src="docs/images/concept-sketch.png" alt="Original concept sketch" width="100%">

</details>

## Roadmap

- [x] Tank measurements and concept
- [x] SolidWorks model with engraved name
- [x] Overhang and mesh checks on the STL
- [ ] Print it
- [ ] Add grip and check the deck temperature
- [ ] Photos of Fury using it

---

<p align="center">
  Built by <a href="https://natepolishook.com"><b>Nate Polishook</b></a>, Mechanical Engineering @ Rutgers University<br>
  <a href="https://www.linkedin.com/in/nate-polishook">LinkedIn</a> ·
  <a href="https://github.com/natepol88-stack">GitHub</a>
</p>
