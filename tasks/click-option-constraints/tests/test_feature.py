import pytest
import click
from click.testing import CliRunner

def test_mutually_exclusive_success():
    @click.command()
    @click.option('--foo', is_flag=True)
    @click.option('--bar', is_flag=True)
    @click.mutually_exclusive('--foo', '--bar')
    def cli(foo, bar):
        click.echo(f"foo={foo}, bar={bar}")

    runner = CliRunner()
    result = runner.invoke(cli, ['--foo'])
    assert result.exit_code == 0
    assert "foo=True, bar=False" in result.output

    result2 = runner.invoke(cli, [])
    assert result2.exit_code == 0
    assert "foo=False, bar=False" in result2.output

def test_mutually_exclusive_conflict():
    @click.command()
    @click.option('--foo', is_flag=True)
    @click.option('--bar', is_flag=True)
    @click.mutually_exclusive('--foo', '--bar')
    def cli(foo, bar):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ['--foo', '--bar'])
    assert result.exit_code == 2
    assert any(term in result.output.lower() for term in ["mutually exclusive", "conflict", "cannot", "exclusive"])

def test_depends_on_success():
    @click.command()
    @click.option('--foo')
    @click.option('--bar')
    @click.depends_on('--bar', '--foo')
    def cli(foo, bar):
        click.echo("Success")

    runner = CliRunner()
    result = runner.invoke(cli, ['--foo', 'val1', '--bar', 'val2'])
    assert result.exit_code == 0
    assert "Success" in result.output

    result2 = runner.invoke(cli, [])
    assert result2.exit_code == 0

def test_depends_on_missing_prerequisite():
    @click.command()
    @click.option('--foo')
    @click.option('--bar')
    @click.depends_on('--bar', '--foo')
    def cli(foo, bar):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ['--bar', 'val2'])
    assert result.exit_code == 2
    assert any(term in result.output.lower() for term in ["depend", "required", "foo"])

def test_standalone_mode_false_usage_error():
    @click.command()
    @click.option('--foo', is_flag=True)
    @click.option('--bar', is_flag=True)
    @click.mutually_exclusive('--foo', '--bar')
    def cli(foo, bar):
        pass

    with pytest.raises(click.UsageError) as exc_info:
        cli.main(['--foo', '--bar'], standalone_mode=False)
    assert any(term in str(exc_info.value).lower() for term in ["mutually exclusive", "conflict", "exclusive"])

def test_edge_case_combined_constraints():
    @click.command()
    @click.option('--a', is_flag=True)
    @click.option('--b', is_flag=True)
    @click.option('--c', is_flag=True)
    @click.mutually_exclusive('--a', '--b')
    @click.depends_on('--c', '--a')
    def cli(a, b, c):
        click.echo("OK")

    runner = CliRunner()
    result = runner.invoke(cli, ['--c', '--b'])
    assert result.exit_code == 2

def test_edge_case_multiple_mutually_exclusive():
    @click.command()
    @click.option('--x', is_flag=True)
    @click.option('--y', is_flag=True)
    @click.option('--z', is_flag=True)
    @click.mutually_exclusive('--x', '--y', '--z')
    def cli(x, y, z):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ['--x', '--z'])
    assert result.exit_code == 2
