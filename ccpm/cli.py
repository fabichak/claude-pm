"""Command-line interface for CCPM."""

import argparse
import logging
import sys
from pathlib import Path
from typing import List, Optional

from ccpm import __version__

logger = logging.getLogger(__name__)

# Exit codes as specified in PRD
EXIT_SUCCESS = 0
EXIT_CONFIG_ERROR = 1
EXIT_FILE_NOT_FOUND = 2
EXIT_CLAUDE_ERROR = 3
EXIT_NETWORK_ERROR = 4
EXIT_NOTIFICATION_ERROR = 5


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure the argument parser.

    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        prog="ccpm",
        description="Claude Code Prompt Manager - Execute prompts through Claude Code with WhatsApp notifications",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  ccpm prompts.txt --config project.json
  ccpm prompts.txt --config project.json --verbose
  
Exit Codes:
  0 - Success: all prompts executed
  1 - Configuration error
  2 - File not found
  3 - Claude API error
  4 - Network error
  5 - WhatsApp notification error

For more information, visit: https://github.com/ccpm/claude-prompt-manager
        """,
    )

    # Required arguments
    parser.add_argument(
        "prompts",
        type=str,
        help="Path to the prompts file containing prompts separated by empty lines",
    )

    parser.add_argument(
        "--config",
        type=str,
        required=True,
        help="Path to the JSON configuration file",
    )

    # Optional arguments
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging output",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help="Show program version and exit",
    )

    return parser


def validate_arguments(args: argparse.Namespace) -> tuple[Path, Path]:
    """
    Validate command-line arguments and convert to Path objects.

    Args:
        args: Parsed command-line arguments

    Returns:
        Tuple of (prompts_path, config_path) as Path objects

    Raises:
        SystemExit: With appropriate exit code if validation fails
    """
    # Convert to Path objects using absolute paths
    prompts_path = Path(args.prompts).resolve()
    config_path = Path(args.config).resolve()

    # Validate prompts file exists
    if not prompts_path.exists():
        logger.error(f"Prompts file not found: {prompts_path}")
        print(f"Error: Prompts file not found: {args.prompts}", file=sys.stderr)
        print("Please check the file path and try again.", file=sys.stderr)
        sys.exit(EXIT_FILE_NOT_FOUND)

    # Validate config file exists
    if not config_path.exists():
        logger.error(f"Configuration file not found: {config_path}")
        print(f"Error: Configuration file not found: {args.config}", file=sys.stderr)
        print("Please check the file path and try again.", file=sys.stderr)
        sys.exit(EXIT_FILE_NOT_FOUND)

    # Validate files are readable
    if not prompts_path.is_file():
        logger.error(f"Prompts path is not a file: {prompts_path}")
        print(f"Error: {args.prompts} is not a file", file=sys.stderr)
        sys.exit(EXIT_FILE_NOT_FOUND)

    if not config_path.is_file():
        logger.error(f"Config path is not a file: {config_path}")
        print(f"Error: {args.config} is not a file", file=sys.stderr)
        sys.exit(EXIT_FILE_NOT_FOUND)

    return prompts_path, config_path


def setup_logging(verbose: bool) -> None:
    """
    Configure logging based on verbosity level.

    Args:
        verbose: If True, set logging to DEBUG level, otherwise INFO
    """
    log_level = logging.DEBUG if verbose else logging.INFO
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    logging.basicConfig(
        level=log_level,
        format=log_format,
        handlers=[logging.StreamHandler(sys.stderr)],
    )

    # Set third-party loggers to WARNING to reduce noise
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """
    Parse command-line arguments.

    Args:
        argv: List of arguments to parse (defaults to sys.argv)

    Returns:
        Parsed arguments namespace
    """
    parser = create_parser()
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    """
    Main entry point for CCPM CLI.

    Args:
        argv: Command-line arguments (defaults to sys.argv)

    Returns:
        Exit code (0 for success, non-zero for errors)
    """
    try:
        # Parse arguments
        args = parse_args(argv)

        # Setup logging
        setup_logging(args.verbose)
        logger.info(f"Starting CCPM version {__version__}")

        # Validate arguments
        prompts_path, config_path = validate_arguments(args)
        logger.info(f"Prompts file: {prompts_path}")
        logger.info(f"Config file: {config_path}")

        # TODO: Import and run orchestrator
        # from ccpm.orchestrator import Orchestrator
        # orchestrator = Orchestrator()
        # return orchestrator.run(prompts_path, config_path)

        # Temporary success return
        logger.info("CLI interface ready - orchestrator not yet implemented")
        return EXIT_SUCCESS

    except KeyboardInterrupt:
        logger.info("Process interrupted by user")
        print("\nProcess interrupted by user", file=sys.stderr)
        return EXIT_SUCCESS

    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        print(f"Error: An unexpected error occurred: {e}", file=sys.stderr)
        return EXIT_CONFIG_ERROR


if __name__ == "__main__":
    sys.exit(main())