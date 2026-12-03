import re
import pytest
import click
from click.testing import CliRunner


def test_regex_success_string_pattern():
    param_type = click.Regex(r"^\d{3}$")
    assert param_type("123") == "123"


def test_regex_failure_string_pattern():
    param_type = click.Regex(r"^\d{3}$")
    with pytest.raises(click.BadParameter):
        param_type("abc")


def test_regex_custom_error_message():
    param_type = click.Regex(r"^\d{3}$", message="Value must be a 3-digit number.")
    with pytest.raises(click.BadParameter) as exc_info:
        param_type("abc")
    assert "Value must be a 3-digit number." in str(exc_info.value)


def test_regex_compiled_pattern():
    pattern = re.compile(r"^[a-z]+$")
    param_type = click.Regex(pattern)
    assert param_type("hello") == "hello"
    with pytest.raises(click.BadParameter):
        param_type("HELLO")


def test_regex_none_value():
    param_type = click.Regex(r"^\d+$")
    assert param_type(None) is None


def test_regex_cli_integration():
    @click.command()
    @click.option("--code", type=click.Regex(r"^[A-Z]{2}-\d{4}$"))
    def cli(code):
        click.echo(f"Code: {code}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--code", "AB-1234"])
    assert result.exit_code == 0
    assert "Code: AB-1234" in result.output

    result_fail = runner.invoke(cli, ["--code", "invalid"])
    assert result_fail.exit_code != 0
    assert "Error" in result_fail.output
