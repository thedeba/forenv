"""Command-line interface for forenv"""

import click
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

from ..loader import load_env, get_env
from ..parser import parse_env_file, dump_env_file
from ..encryption import encrypt_file, decrypt_file, generate_key as generate_encryption_key
from ..validators.env_validator import validate_env, validate_required_vars
from ..exceptions import ForenvError, ValidationError, EncryptionError

console = Console()


@click.group()
def cli():
    """Forenv - Secure Environment Variable Manager"""
    pass


@cli.command()
@click.argument('env_file', default='.env', type=click.Path(exists=True))
@click.option('--output', '-o', help='Output file path')
@click.option('--password', '-p', help='Password for encryption')
def encrypt(env_file, output, password):
    """Encrypt an environment file"""
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Encrypting...", total=None)
            
            if password:
                result = encrypt_file(env_file, output, password=password)
            else:
                result = encrypt_file(env_file, output)
        
        console.print(f"[green]✓[/green] Encrypted: {result}")
        
    except EncryptionError as e:
        console.print(f"[red]✗[/red] Encryption failed: {e}")
        sys.exit(1)


@cli.command()
@click.argument('encrypted_file', type=click.Path(exists=True))
@click.option('--output', '-o', help='Output file path')
@click.option('--password', '-p', help='Password for decryption')
def decrypt(encrypted_file, output, password):
    """Decrypt an environment file"""
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            progress.add_task(description="Decrypting...", total=None)
            
            if password:
                result = decrypt_file(encrypted_file, output, password=password)
            else:
                result = decrypt_file(encrypted_file, output)
        
        console.print(f"[green]✓[/green] Decrypted: {result}")
        
    except EncryptionError as e:
        console.print(f"[red]✗[/red] Decryption failed: {e}")
        sys.exit(1)


@cli.command()
@click.argument('env_file', default='.env', type=click.Path(exists=True))
@click.option('--required', '-r', multiple=True, help='Required variables')
def validate(env_file, required):
    """Validate an environment file"""
    try:
        variables = parse_env_file(Path(env_file))
        
        table = Table(title=f"Validation Results: {env_file}")
        table.add_column("Variable", style="cyan")
        table.add_column("Value", style="green")
        table.add_column("Status", style="yellow")
        
        for var in variables:
            status = "✓" if var.value else "⚠"
            table.add_row(var.key, var.value[:50] + "..." if len(var.value) > 50 else var.value, status)
        
        console.print(table)
        
        if required:
            missing = validate_required_vars(required, silent=True)
            if missing:
                console.print(f"[red]✗ Missing required variables: {', '.join(missing)}[/red]")
                sys.exit(1)
            else:
                console.print("[green]✓ All required variables present[/green]")
        
    except ValidationError as e:
        console.print(f"[red]✗ Validation failed: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.argument('env_file', default='.env', type=click.Path())
def show(env_file):
    """Show contents of environment file"""
    try:
        variables = parse_env_file(Path(env_file))
        
        table = Table(title=f"Environment Variables: {env_file}")
        table.add_column("Key", style="cyan", no_wrap=True)
        table.add_column("Value", style="green")
        table.add_column("Line", style="dim")
        
        for var in variables:
            # Mask sensitive values
            value = var.value
            if any(sensitive in var.key.lower() for sensitive in ['key', 'secret', 'password', 'token']):
                value = '*' * len(value) if len(value) > 8 else '******'
            
            table.add_row(var.key, value, str(var.line_number or ''))
        
        console.print(table)
        
    except ValidationError as e:
        console.print(f"[red]✗ Error: {e}[/red]")
        sys.exit(1)


@cli.command()
def generate_key():
    """Generate a new encryption key"""
    try:
        key_file = Path.cwd() / '.env.key'
        
        if key_file.exists():
            if not click.confirm("Key file already exists. Overwrite?"):
                console.print("[yellow]Cancelled[/yellow]")
                return
        
        key = generate_encryption_key(key_file)
        console.print(f"[green]✓[/green] Generated key: {key_file}")
        console.print("[yellow]⚠ Keep this key secure! Store it in a safe place.[/yellow]")
        
    except Exception as e:
        console.print(f"[red]✗ Failed to generate key: {e}[/red]")
        sys.exit(1)


@cli.command()
@click.option('--env-file', '-e', default='.env', help='Environment file to load')
@click.option('--var', '-v', multiple=True, help='Show specific variables')
def list_vars(env_file, var):
    """List loaded environment variables"""
    try:
        load_env(env_file)
        
        if var:
            variables = [(v, get_env(v)) for v in var]
        else:
            # Get all environment variables
            import os
            variables = [(k, v) for k, v in os.environ.items() 
                        if not k.startswith('_')]  # Filter system vars
        
        table = Table(title="Loaded Environment Variables")
        table.add_column("Key", style="cyan")
        table.add_column("Value", style="green")
        
        for key, value in variables[:20]:  # Limit to 20 for display
            # Mask sensitive values
            if any(sensitive in key.lower() for sensitive in ['key', 'secret', 'password', 'token']):
                value = '***MASKED***'
            table.add_row(key, str(value))
        
        if len(variables) > 20:
            console.print(f"[dim]... and {len(variables) - 20} more[/dim]")
        
        console.print(table)
        
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")
        sys.exit(1)


if __name__ == '__main__':
    cli()