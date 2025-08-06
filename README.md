# Claude Code Prompt Manager (CCPM)

A command-line tool for managing and executing prompts through Claude Code with WhatsApp notifications for interaction points.

## Features

- Sequential execution of prompts from text files
- Project-specific configuration with pre/post text additions
- WhatsApp notifications via mudslide when interaction is needed
- Atomic file operations for crash recovery
- Comprehensive error handling and logging

## Installation

### Prerequisites

- Python 3.10 or higher
- mudslide CLI tool (pre-installed and configured)
- Claude Code SDK access

### Install from source

```bash
git clone https://github.com/ccpm/claude-prompt-manager.git
cd claude-prompt-manager
pip install -e .
```

### Install from PyPI (when available)

```bash
pip install ccpm
```

## Quick Start

1. Create a prompts file:

```text
First prompt to execute

Second prompt with
multiple lines

Third prompt after empty line separator
```

2. Create a configuration file:

```json
{
  "project": "MyProject",
  "pre_text": "Context: Production environment\n",
  "post_text": "\nPlease provide detailed implementation.",
  "phone": "+1234567890",
  "block": "Claude needs interaction for $project",
  "finished": "$project prompts completed"
}
```

3. Run CCPM:

```bash
ccpm prompts.txt --config project.json
```

## Development

### Setup Development Environment

```bash
./scripts/install_dev.sh
source venv/bin/activate
```

### Run Tests

```bash
./scripts/run_tests.sh
```

### Format Code

```bash
./scripts/format_code.sh
```

## Configuration

CCPM uses JSON configuration files with the following structure:

- `project`: Project name for notifications
- `pre_text`: Text prepended to each prompt
- `post_text`: Text appended to each prompt
- `phone`: WhatsApp phone number (E.164 format)
- `block`: Message template when Claude needs interaction
- `finished`: Message template when all prompts complete

The `$project` variable in message templates is automatically replaced with the project name.

## Exit Codes

- 0: Success - all prompts executed
- 1: Configuration error
- 2: File not found
- 3: Claude API error
- 4: Network error
- 5: WhatsApp notification error

## License

MIT License - see LICENSE file for details

## Contributing

Please see CONTRIBUTING.md for guidelines on how to contribute to this project.

## Support

For issues and feature requests, please use the [GitHub issue tracker](https://github.com/ccpm/claude-prompt-manager/issues).