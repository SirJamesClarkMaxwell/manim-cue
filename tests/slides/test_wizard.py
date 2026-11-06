from pathlib import Path

import pytest
from click.testing import CliRunner

from manimcue.slides.config import Config
from manimcue.slides.defaults import CONFIG_PATH
from manimcue.slides.wizard import init


def test_init() -> None:
    runner = CliRunner()

    with runner.isolated_filesystem():
        assert not CONFIG_PATH.exists()
        results = runner.invoke(
            init,
        )

        assert results.exit_code == 0
        assert CONFIG_PATH.exists()
        assert Config().model_dump() == Config.from_file(CONFIG_PATH).model_dump()


def test_init_custom_path() -> None:
    runner = CliRunner()
    custom_path = Path("config.toml")

    with runner.isolated_filesystem():
        assert not custom_path.exists()
        results = runner.invoke(
            init,
            ["--config", str(custom_path)],
        )

        assert results.exit_code == 0
        assert not CONFIG_PATH.exists()
        assert custom_path.exists()
        assert Config().model_dump() == Config.from_file(custom_path).model_dump()


def test_init_path_exists():
    runner = CliRunner()
    with runner.isolated_filesystem():
        assert runner.invoke(init).exit_code == 0
        original = CONFIG_PATH.read_bytes()
        result = runner.invoke(init)
        assert result.exit_code != 0
        assert "--force or --merge" in result.output
        assert CONFIG_PATH.read_bytes() == original


@pytest.mark.parametrize("flag", ["--force", "--merge"])
def test_init_force_and_merge(flag):
    runner = CliRunner()
    with runner.isolated_filesystem():
        config = Config()
        config.keys.NEXT.ids = {ord("T")}
        config.to_file(CONFIG_PATH)
        result = runner.invoke(init, [flag])
        assert result.exit_code == 0, result.output
        expected = {ord("T"), 16777236} if flag == "--merge" else {16777236}
        assert Config.from_file(CONFIG_PATH).keys.NEXT.ids == expected
