import pytest

from aoe2rms.cli import main

ONE_MAP = """
from aoe2rms.map import Map

my_map = Map(name="CLI Map", author="pytest")
"""

TWO_MAPS = """
from aoe2rms.map import Map

first = Map(name="First")
second = Map(name="Second")
"""

NO_MAP = """
value = 3
"""

SAVES_ITSELF = """
from aoe2rms.map import Map

my_map = Map(name="Saves Itself")
my_map.save_to_file("already_here.rms")
"""

IMPORTS_A_HELPER = """
from aoe2rms.map import Map
from helper import NAME

my_map = Map(name=NAME)
"""


def write(folder, name, source):
    path = folder / name
    path.write_text(source, encoding="utf-8")
    return path


def test_writes_the_script_to_the_output_path(tmp_path):
    entry = write(tmp_path, "my_map.py", ONE_MAP)
    output = tmp_path / "my_map.rms"

    assert main(["build", str(entry), "-o", str(output)]) == 0
    assert output.read_text(encoding="utf-8").startswith("/* CLI Map */")


def test_writes_to_stdout_by_default(tmp_path, capsys):
    entry = write(tmp_path, "my_map.py", ONE_MAP)

    assert main(["build", str(entry)]) == 0
    assert capsys.readouterr().out.startswith("/* CLI Map */")


def test_a_module_defining_no_map_is_an_error(tmp_path):
    entry = write(tmp_path, "my_map.py", NO_MAP)

    with pytest.raises(SystemExit, match="defines no Map"):
        main(["build", str(entry)])


def test_several_maps_need_choosing_between(tmp_path):
    entry = write(tmp_path, "my_map.py", TWO_MAPS)

    with pytest.raises(SystemExit, match="first, second"):
        main(["build", str(entry)])


def test_map_selects_by_variable_name(tmp_path, capsys):
    entry = write(tmp_path, "my_map.py", TWO_MAPS)

    assert main(["build", str(entry), "--map", "second"]) == 0
    assert capsys.readouterr().out.startswith("/* Second */")


def test_an_unknown_map_name_lists_the_real_ones(tmp_path):
    entry = write(tmp_path, "my_map.py", TWO_MAPS)

    with pytest.raises(SystemExit, match="no map named 'third'"):
        main(["build", str(entry), "--map", "third"])


def test_a_module_that_saves_over_an_existing_file_still_builds(
    tmp_path, capsys, monkeypatch
):
    """The second run of a module ending in save_to_file must still compile.

    save_to_file refuses to overwrite, so a module written the way the README
    shows raises on every run after the first. The Map is finished by then,
    and the CLI is writing the script itself.

    chdir because the module's path is relative, and a relative path in a map
    module resolves against the working directory, not against the module.
    """
    monkeypatch.chdir(tmp_path)
    entry = write(tmp_path, "my_map.py", SAVES_ITSELF)
    (tmp_path / "already_here.rms").write_text("previous run", encoding="utf-8")

    assert main(["build", str(entry)]) == 0

    captured = capsys.readouterr()
    assert captured.out.startswith("/* Saves Itself */")
    assert "already exists" in captured.err


def test_the_module_can_import_helpers_beside_it(tmp_path, capsys):
    write(tmp_path, "helper.py", "NAME = 'From A Helper'\n")
    entry = write(tmp_path, "my_map.py", IMPORTS_A_HELPER)

    assert main(["build", str(entry)]) == 0
    assert capsys.readouterr().out.startswith("/* From A Helper */")


def test_a_missing_entry_is_an_error(tmp_path):
    with pytest.raises(SystemExit, match="no such file"):
        main(["build", str(tmp_path / "absent.py")])
