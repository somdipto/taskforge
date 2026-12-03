import pytest
import click
import sys
from click.testing import CliRunner


def test_result_assert_success_passing():
    @click.command()
    def cli():
        click.echo("Hello")

    runner = CliRunner()
    result = runner.invoke(cli)
    result.assert_success()


def test_result_assert_success_failing():
    @click.command()
    def cli():
        raise click.ClickException("error")

    runner = CliRunner()
    result = runner.invoke(cli)
    with pytest.raises(AssertionError) as exc_info:
        result.assert_success()
    assert "Expected exit code 0" in str(exc_info.value)
    assert result.output in str(exc_info.value)


def test_result_assert_failure_passing():
    @click.command()
    def cli():
        raise click.ClickException("error")

    runner = CliRunner()
    result = runner.invoke(cli)
    result.assert_failure()
    result.assert_failure(exit_code=1)


def test_result_assert_failure_failing_when_zero():
    @click.command()
    def cli():
        click.echo("Hello")

    runner = CliRunner()
    result = runner.invoke(cli)
    with pytest.raises(AssertionError) as exc_info:
        result.assert_failure()
    assert "Expected non-zero exit code" in str(exc_info.value)


def test_result_assert_failure_failing_wrong_code():
    @click.command()
    def cli():
        raise click.ClickException("error")

    runner = CliRunner()
    result = runner.invoke(cli)
    with pytest.raises(AssertionError) as exc_info:
        result.assert_failure(exit_code=5)
    assert "Expected exit code 5" in str(exc_info.value)


def test_result_assert_output():
    @click.command()
    def cli():
        click.echo("test output")

    runner = CliRunner()
    result = runner.invoke(cli)
    result.assert_output("test output\n")

    with pytest.raises(AssertionError) as exc_info:
        result.assert_output("wrong output\n")
    assert "Expected output:" in str(exc_info.value)


def test_result_assert_in_output():
    @click.command()
    def cli():
        click.echo("hello wonderful world")

    runner = CliRunner()
    result = runner.invoke(cli)
    result.assert_in_output("wonderful")

    with pytest.raises(AssertionError) as exc_info:
        result.assert_in_output("missing")
    assert "to be in output" in str(exc_info.value)
