# CCPM Examples

This directory contains example files to help you get started with Claude Code Prompt Manager.

## Configuration Files

### basic_config.json
Minimal configuration with just the required fields. Use this as a starting template.

### advanced_config.json
Full configuration example showing:
- Pre-text with context and objectives
- Post-text with requirements and constraints
- Custom notification messages with emojis
- Variable substitution with $project

## Prompt Files

### simple_prompts.txt
Basic single-line prompts separated by empty lines.

### multiline_prompts.txt
Examples of multi-line prompts showing how CCPM handles complex prompt content.

## Usage

1. Copy an example configuration file and customize it:
```bash
cp examples/basic_config.json myproject.json
# Edit myproject.json with your settings
```

2. Create or use an example prompts file:
```bash
cp examples/simple_prompts.txt myprompts.txt
# Add your prompts to myprompts.txt
```

3. Run CCPM:
```bash
ccpm myprompts.txt --config myproject.json
```

## Configuration Field Reference

- `project`: Your project name (used in notifications)
- `pre_text`: Text added before each prompt
- `post_text`: Text added after each prompt
- `phone`: WhatsApp number in E.164 format (+country + number)
- `block`: Message sent when Claude needs interaction
- `finished`: Message sent when all prompts complete

The `$project` variable in message templates is replaced with your project name.