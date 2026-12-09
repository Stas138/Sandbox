# Particle Sandbox

A falling-sand-style particle simulation made with Python and Pygame. Materials are represented as cells on a grid and updated with simple movement and interaction rules.

## Materials

- **Sand** — falls and can displace liquids.
- **Water** — falls, flows sideways and can mix with nearby liquid cells.
- **Stone** — falls and can displace liquids.
- **Iron** — can react with water.
- **Rust** — produced by the iron-water reaction.
- **Dirty water** — produced alongside rust.

When iron reacts with water, there is a 5% chance for the iron and the adjacent water cell to turn into rust and dirty water.

## Features

- Grid-based particle simulation.
- Falling and sideways liquid movement.
- Material interactions and reactions.
- Slightly randomized colors for individual particles.
- Adjustable placement brush.
- Eraser tool.

## Controls

| Key / Input | Action |
| --- | --- |
| `1` | Select sand |
| `2` | Select water |
| `3` | Select stone |
| `4` | Select iron |
| `0` | Select eraser |
| Mouse wheel | Change brush size |
| Hold left mouse button | Place the selected material or erase |

## Technologies

- Python
- Pygame

## Running

Install Python and Pygame, then run:

```bash
python main.py
```

## Status

First version completed. A second version is planned to be developed from scratch.
