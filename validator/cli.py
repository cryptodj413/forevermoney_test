from __future__ import annotations

import sys
from typing import Optional

import typer

from validator.core.client import MinerClient
from validator.core.schemas import PredictRequest

app = typer.Typer(add_completion=False, help="Validator CLI - minimal SN98 validator client.")


@app.callback()
def _root() -> None:
	"""
	Root command group for validator CLI.
	"""
	return None

@app.command("predict")
def predict_cmd(
    url: str = typer.Option("http://localhost:8000", help="Miner base URL."),
    strategy: str = typer.Option("echo", help="Strategy name to call."),
    message: Optional[str] = typer.Option("hello world", help="Echo message payload."),
    timeout: float = typer.Option(10.0, help="Request timeout (seconds)."),
) -> None:
    request = PredictRequest(strategy=strategy, payload={"message": message})
    client = MinerClient(base_url=url, timeout_seconds=timeout)
    try:
        response = client.predict(request)
    except Exception as e:
        typer.secho("Request failed", fg=typer.colors.RED, bold=True)
        typer.echo(f"Error: {str(e)}")
        raise typer.Exit(code=1)

    typer.secho("Miner response validated", fg=typer.colors.GREEN, bold=True)
    typer.echo(f"strategy: {response.strategy}")
    typer.echo(f"success:  {response.success}")
    typer.echo(f"trace_id: {response.trace_id}")
    typer.echo(f"ts:       {response.ts}")
    typer.echo("output:")
    for k, v in response.output.items():
        typer.echo(f"  - {k}: {v}")


def main() -> None:
    app()


if __name__ == "__main__":
    main()