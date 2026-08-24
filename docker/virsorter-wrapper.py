#!/opt/conda/envs/virsorter2/bin/python
"""Persist VirSorter2 configuration across short-lived TAFFISH containers."""

import os
from pathlib import Path
import sys
from importlib.metadata import version

from ruamel.yaml import YAML


UPSTREAM = "/opt/conda/envs/virsorter2/bin/virsorter-upstream"
ORIGINAL_CONFIG = Path(
    "/opt/conda/envs/virsorter2/lib/python3.8/site-packages/virsorter/"
    "template-config-original.yaml"
)


def option_value(arguments, short_name, long_name):
    for index, argument in enumerate(arguments):
        if argument in {short_name, long_name} and index + 1 < len(arguments):
            return arguments[index + 1]
        prefix = long_name + "="
        if argument.startswith(prefix):
            return argument[len(prefix) :]
    return None


def prepare_config(arguments):
    if not arguments:
        return None
    command = arguments[0]
    if command not in {"run", "setup", "train-feature", "train-model", "config"}:
        return None
    if "--help" in arguments or "-h" in arguments or "--version" in arguments:
        return None

    config_home = Path(os.environ.get("VIRSORTER2_CONFIG_HOME", os.getcwd()))
    config_home = config_home.expanduser().resolve()
    os.environ["HOME"] = str(config_home)
    config_dir = config_home / ".virsorter"
    config_path = config_dir / "template-config.yaml"

    db_value = option_value(arguments, "-d", "--db-dir")
    if command == "config":
        db_value = option_value(arguments, "", "--db-dir")
    if db_value is not None:
        database = Path(db_value).expanduser().resolve()
    else:
        database = Path(os.environ.get("VIRSORTER2_DB_DIR", "/db"))
        database = database.expanduser().resolve()

    yaml = YAML()
    if config_path.is_file():
        with config_path.open() as handle:
            config = yaml.load(handle)
    else:
        with ORIGINAL_CONFIG.open() as handle:
            config = yaml.load(handle)

    if db_value is not None or not config_path.is_file():
        config["DBDIR"] = str(database)
        config_dir.mkdir(parents=True, exist_ok=True)
        temporary = config_path.with_suffix(".yaml.tmp")
        with temporary.open("w") as handle:
            yaml.dump(config, handle)
        temporary.replace(config_path)

    return Path(config["DBDIR"])


def main():
    arguments = sys.argv[1:]
    if arguments == ["--version"]:
        print(f"virsorter, version {version('virsorter')}")
        return 0

    try:
        database = prepare_config(arguments)
    except (OSError, KeyError, TypeError) as error:
        sys.stderr.write(f"virsorter2: unable to prepare persistent configuration: {error}\n")
        return 2

    if arguments and arguments[0] == "run" and "--help" not in arguments and "-h" not in arguments:
        if database is None or not all((database / name).is_dir() for name in ("group", "hmm", "rbs")):
            shown = database if database is not None else "<unset>"
            sys.stderr.write(
                f"virsorter2: database directory is missing or incomplete: {shown}\n"
                "Expected group/, hmm/, and rbs/ beneath that directory.\n"
                "Install the shared database with: virsorter2-download-db --help\n"
                "Or prepare an explicit directory with: "
                "virsorter setup -d DB_DIR -j THREADS --skip-deps-install\n"
            )
            return 2

    os.execv(UPSTREAM, [UPSTREAM, *arguments])
    return 127


if __name__ == "__main__":
    raise SystemExit(main())
