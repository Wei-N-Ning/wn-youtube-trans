import click


@click.command('server')
def run_server():
    """
    (server mode) Run an HTTP server that serves transcription + summarization requests in a local network
    """
    from gyoutube import server
    server.debug_main()
