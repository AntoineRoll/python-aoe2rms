"""Command line entry point.

`aoe2rms build my_map.py -o my_map.rms` runs a map module and writes the
script of the Map it defines. `Map.compile()` already produces the finished
text, so this only has to find the Map and put the result somewhere.

It exists so the library can be driven by something that is not itself a
Python program - an editor, a Makefile, a CI job - none of which can call
`save_to_file` on an object they never construct.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from aoe2rms.map import Map


def _run_module(entry: Path) -> dict:
    """Execute `entry` and return the globals it defined.

    `exec` against a namespace we own rather than `runpy.run_path`, because
    the namespace has to survive an exception raised at the end of the
    module: a map whose last line is `save_to_file` has already built its
    Map by the time that call can fail. See the FileExistsError branch.
    """
    source = entry.read_text(encoding="utf-8")
    namespace = {"__name__": "__main__", "__file__": str(entry)}

    # Same as running `python my_map.py`: the module's own folder becomes
    # importable, so a map split across several files can import its helpers.
    folder = str(entry.parent)
    sys.path.insert(0, folder)
    try:
        exec(compile(source, str(entry), "exec"), namespace)
    except FileExistsError as error:
        # The module called `save_to_file` on a path that already exists,
        # which is what happens on every run after the first. Tolerated, and
        # only this exception is: the Map is built, this command is writing
        # the script itself, and the module's own output is not its business.
        print(f"warning: {error}", file=sys.stderr)
    finally:
        # Remove by value. The module may have inserted paths of its own, so
        # index 0 is not necessarily still ours.
        try:
            sys.path.remove(folder)
        except ValueError:
            pass

    return namespace


def _select_map(namespace: dict, entry: Path, wanted: str | None) -> Map:
    """Pick the Map to compile, or exit saying what the choices were."""
    maps = {
        name: value
        for name, value in namespace.items()
        if isinstance(value, Map) and not name.startswith("_")
    }
    available = ", ".join(sorted(maps)) or "none"

    if wanted is not None:
        if wanted not in maps:
            raise SystemExit(f"{entry}: no map named '{wanted}' (defines: {available})")
        return maps[wanted]

    if not maps:
        raise SystemExit(f"{entry}: defines no Map at module level")

    if len(maps) > 1:
        raise SystemExit(
            f"{entry}: defines {len(maps)} maps ({available}); choose one with --map"
        )

    return next(iter(maps.values()))


def _build(args: argparse.Namespace) -> int:
    entry = args.entry
    if not entry.is_file():
        raise SystemExit(f"{entry}: no such file")

    script = _select_map(_run_module(entry), entry, args.map_name).compile()

    if args.output == "-":
        sys.stdout.write(script + "\n")
    else:
        Path(args.output).write_text(script + "\n", encoding="utf-8")

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="aoe2rms",
        description="Compile Python map modules into Age of Empires II random map scripts.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    build = commands.add_parser("build", help="compile a map module to an .rms script")
    build.add_argument("entry", type=Path, help="the Python module defining the map")
    build.add_argument(
        "-o",
        "--output",
        default="-",
        help="where to write the script; '-' is stdout (the default)",
    )
    build.add_argument(
        "--map",
        dest="map_name",
        default=None,
        help="which Map to compile, by variable name, when the module defines several",
    )
    build.set_defaults(handler=_build)

    args = parser.parse_args(argv)
    return args.handler(args)
