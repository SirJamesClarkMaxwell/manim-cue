from pathlib import Path

import click

from ..commons import config_options, verbosity_option
from ..config import Config


@click.command()
@config_options
@click.help_option("-h", "--help")
@verbosity_option
def init(config_path: Path, force: bool, merge: bool) -> None:
    """Initialize a new default configuration file."""
    if config_path.exists() and not force and not merge:
        raise click.ClickException(
            f"Configuration file `{config_path}` already exists; use --force or --merge."
        )
    config = Config()
    if merge and config_path.exists():
        config = Config.from_file(config_path).merge_with(config)
    config.to_file(config_path)
    click.secho(f"Configuration file successfully saved to `{config_path}`")
