import click
import dotenv

from gyoutube.cli.cmd import video_transcription_pipe_v1
from gyoutube.cli.functions import functions, init_functions
from gyoutube.cli.misc import print_version
from gyoutube.cli.server import run_server


@click.group()
def cli():
    pass


def init_cli():
    init_functions()

    cli.add_command(functions)
    cli.add_command(video_transcription_pipe_v1)
    cli.add_command(print_version)
    cli.add_command(run_server)


if __name__ == '__main__':
    dotenv.load_dotenv()
    init_cli()
    cli()
