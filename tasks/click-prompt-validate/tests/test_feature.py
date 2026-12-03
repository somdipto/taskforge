import pytest
import click
from click.testing import CliRunner

def test_prompt_multi_choice_basic():
    @click.command()
    def cli():
        res = click.prompt_multi_choice("Select items", choices=["apple", "banana", "cherry"])
        click.echo(f"Selected: {res}")

    runner = CliRunner()
    result = runner.invoke(cli, input="1,3\n")
    assert result.exit_code == 0
    assert "1. apple" in result.output
    assert "2. banana" in result.output
    assert "3. cherry" in result.output
    assert "Selected: ['apple', 'cherry']" in result.output

def test_prompt_multi_choice_space_separated():
    @click.command()
    def cli():
        res = click.prompt_multi_choice("Select items", choices=["a", "b", "c"])
        click.echo(f"Selected: {res}")

    runner = CliRunner()
    result = runner.invoke(cli, input="2 3\n")
    assert result.exit_code == 0
    assert "Selected: ['b', 'c']" in result.output

def test_prompt_multi_choice_default():
    @click.command()
    def cli():
        res = click.prompt_multi_choice("Select items", choices=["x", "y", "z"], default=["y"])
        click.echo(f"Selected: {res}")

    runner = CliRunner()
    result = runner.invoke(cli, input="\n")
    assert result.exit_code == 0
    assert "[2]" in result.output
    assert "Selected: ['y']" in result.output

def test_prompt_multi_choice_invalid_then_valid():
    @click.command()
    def cli():
        res = click.prompt_multi_choice("Select items", choices=["one", "two"])
        click.echo(f"Selected: {res}")

    runner = CliRunner()
    result = runner.invoke(cli, input="5\ninvalid\n1\n")
    assert result.exit_code == 0
    assert result.output.count("Error: invalid input") == 2
    assert "Selected: ['one']" in result.output

def test_prompt_multi_choice_empty_choices():
    with pytest.raises(ValueError, match="choices cannot be empty"):
        click.prompt_multi_choice("Select", choices=[])

