import click


@click.command('version')
def print_version():
    """
    Print the git commit info and exit
    """
    try:
        from gyoutube.generated import __version__
        print(__version__.git_commit_info)
    except ImportError:
        print('unknown version')
