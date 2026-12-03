import click
from click.testing import CliRunner


def test_option_class_accepts_section():
    opt = click.Option(["--test"], section="Custom")
    assert opt.section == "Custom"


def test_decorator_passes_section():
    @click.option("--test", section="MySection")
    def dummy():
        pass

    opt = dummy.__click_params__[0]
    assert opt.section == "MySection"


def test_option_section_help_output():
    @click.command()
    @click.option("--foo", section="Advanced Options", help="Foo option.")
    @click.option("--bar", help="Standard option.")
    def cli(foo, bar):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    output = result.output

    assert "Options:" in output
    assert "Advanced Options:" in output
    assert "--bar" in output
    assert "--foo" in output


def test_multiple_sections_order():
    @click.command()
    @click.option("--beta", section="Beta Section", help="Beta option.")
    @click.option("--alpha", section="Alpha Section", help="Alpha option.")
    @click.option("--standard", help="Standard option.")
    def cli(**kwargs):
        pass
    
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    output = result.output

    assert "Alpha Section:" in output
    assert "Beta Section:" in output
    assert "Options:" in output


def test_ungrouped_and_grouped_mixed_order():
    @click.command()
    @click.option("--ungrouped-first", help="First ungrouped.")
    @click.option("--grouped", section="Custom", help="Grouped option.")
    @click.option("--ungrouped-second", help="Second ungrouped.")
    def cli(**kwargs):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    output = result.output

    assert "Options:" in output
    assert "Custom:" in output
    assert "--ungrouped-first" in output
    assert "--ungrouped-second" in output
    assert "--grouped" in output
