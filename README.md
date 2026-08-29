# aoe2rms - Pythonic Age of Empires II Random Map Scripts

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

`aoe2rms` is a Python package that allows you to write Age of Empires II random map scripts (RMS) using a modern, Pythonic interface based on Pydantic models. It can be thought as a Python SDK for RMS scripting.

**Not affiliated with Microsoft, or any other official developer of Age of Empires franchise.**

## Features

- Create AoE2 random map scripts using Python instead of the traditional RMS syntax
- Strong typing and validation with Pydantic to catch errors before generating scripts
- Include default presets L
- Let you create your own module to be reused (base setups, "tricks", ...)

And also:
- Well-documented models with descriptions and examples for each attribute
- Easy to extend and customize with your own functionality
- Leverage programmatic features such as loops and modularity to develop your maps
- Access lists of default objects, terrains, etc.
- Include scripts of most popular maps
- And more to come if you're willing to leave a feature request in Github Issues or contribute

## Installation

### From source with pip
```bash
pip install git+https://github.com/AntoineRoll/python-aoe2rms.git
```

### From source with uv
```bash
uv pip install git+https://github.com/AntoineRoll/python-aoe2rms.git
```

### From PyPi
This package is not yet available on PyPi.

## Quick Start

```python
from aoe2rms.map import Map
from aoe2rms.generations.objects import ObjectsGeneration
from aoe2rms.presets.resources import generate_standard_resources

# Create a simple map
my_map = Map(
    name="My First Map",
    author="Your Name",
    description="A map created with python-aoe2rms"
)

with ObjectsGeneration(map=my_map):
    # Generate standar resources
    generate_standard_resources()

my_map.save_to_file("my_map.rms")
```

## Command line

`save_to_file` is the right thing to call from inside a map module. When
something outside Python drives the build - an editor, a Makefile, a CI job -
there is no Map object to call it on, so the package also installs a command:

```bash
aoe2rms build my_map.py -o my_map.rms
```

It runs the module, takes the `Map` it defines and writes the compiled script.
Without `-o` the script goes to stdout, so it pipes:

```bash
aoe2rms build my_map.py | head -20
```

The module needs no changes; the `my_map = Map(...)` from the quick start
above is what the command looks for. If a module defines more than one map,
name the variable to compile:

```bash
aoe2rms build my_map.py --map summer_version -o summer.rms
```

`python -m aoe2rms build ...` works too, for an environment where the
installed script is not on PATH.

## Sections

The RMS structure in `aoe2rms` follows the official RMS sections:

1. `player_setup` - Player positioning and global parameters
2. `land_generation` - Main landmasses and terrain
3. `elevation_generation` - Hills and varying heights
4. `cliff_generation` - Impassible cliff formations
5. `terrain_generation` - Detailed terrain features (forests, etc.)
6. `connection_generation` - Paths between players/land areas
7. `objects_generation` - Resources, buildings, units, etc.

## Documentation

For detailed documentation on RMS scripting, refer to Zetnus' [Definitive Random Map Scripting Guide
](https://docs.google.com/document/d/1jnhZXoeL9mkRUJxcGlKnO98fIwFKStP_OBozpr0CHXo/edit?pli=1&tab=t.0)
which contains comprehensive information on Age of Empires II random map scripting. The included `RmsGuide.md` was generated from an extract of the guide in April 2025 and used as context for AI-assisted coding.

## Tournament maps

Tournament maps have been included in this repository. First, it offers access to the RMS scripts without opening the Age of Empires game. Secondly, we want in the future to showcase the value `python-aoe2rms` can bring by recreating identically some maps with Python scripts.

For now, we have included almost all maps from S-Tier tournaments (RM, 1v1) of 2024-2025. Feel free to contribute with more map scripts!

All credits are due to Map scripters and Tournament organizers. You will usually find the map author in a commented section at the top of the script file.

### Example

As Ring Nomad has the shortest script of all recent S-Tier maps, we will use it as an example.

Official Warlord 4 map by Zetnus: [Ring Nomad](tournament_maps/s-tier/warlords-4/W4%20-%20Ring%20Nomad.rms)

Minimap with seed 4269:

![Ring Nomad](examples/W4%20-%20Ring%20Nomad.PNG)

Python recreation: [Ring Nomad.py](examples/Ring%20Nomad.py)

Minimap with seed 4269:

![Ring Nomad.py](examples/Ring%20Nomad.py.PNG)

## Advanced Usage

You can use Python's context manager to create more complex maps:

```python
from aoe2rms.map import Map
from aoe2rms.generations.land import CreateLand
from aoe2rms.generations.terrain import CreateTerrain
from aoe2rms.generations.objects import CreateObject, ObjectsGeneration
from random import randint

# Create a map
my_map = Map(
    name="Advanced Map Example",
    author="Your Name"
)

# Define base terrain
my_map.land_generation.base_terrain = "WATER"

# Add player islands
with my_map.land_generation:
    CreateLand(
        _command_name="create_player_lands",
        terrain_type="GRASS",
        land_percent=10,
        base_size=10,
        other_zone_avoidance_distance=10,
        zone=1
    )

# Add some neutral islands
for i in range(5):
    with my_map.land_generation:
        CreateLand(
            terrain_type="DIRT",
            land_percent=2,
            base_size=3,
            land_id=i+10
        )

# Add objects generation
my_map.objects_generation = ObjectsGeneration()

# Add starting resources
with my_map.objects_generation:
    CreateObject(
        object_type="TOWN_CENTER",
        set_place_for_every_player=True
    )
    
    CreateObject(
        object_type="VILLAGER",
        number_of_objects=4,
        set_place_for_every_player=True,
        min_distance_to_players=3,
        max_distance_to_players=6
    )

    for resource in ["GOLD", "STONE", "FORAGE_BUSH"]:
        CreateObject(
            object_type=resource,
            number_of_objects=randint(3, 6),
            group_placement_radius=3,
            set_place_for_every_player=True,
            min_distance_to_players=10,
            max_distance_to_players=15
        )
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.