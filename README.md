# MyShell - Windows-Native Custom Shell

A fully functional, pure Python command-line shell designed for Windows, featuring built-in file compression tools.

## Features

### Core Shell
- **Windows-Native**: Runs natively on Windows using standard `python`.
- **Colored Output**: Visual cues for directories, files, errors, and success messages.
- **Command History**: Persistent history across sessions (stored in `~/.shell_history`).
- **I/O Redirection**: Support for `>` (overwrite) and `>>` (append).
- **Background Jobs**: Run commands in background using `&`.

### Built-in Commands
- **File System**: `ls`, `cd`, `pwd`, `mkdir`, `rm`, `tree`, `find`
- **File Ops**: `cp` (copy), `mv` (move), `cat` (view), `grep` (search), `wc` (word count)
- **System**: `clear`, `help`, `exit`, `set`, `env`, `jobs`

### Compression (Unique Feature)
- **Gzip**: `compress <file>`, `decompress <file.gz>` (with ratio stats)
- **Zip**: `zip <archive> <files...>`, `unzip <archive> [dest]`, `lszip <archive>`

## Installation

No external dependencies are required for basic usage. `colorama` is recommended for colored output.

1.  Ensure Python 3.x is installed.
2.  Install dependencies (optional but recommended):
    ```bash
    pip install -r requirements.txt
    ```
3.  Run the shell from the project root:
    ```bash
    python shell.py
    ```
    Alternatively, as a module:
    ```bash
    python -m myshell.shell
    ```

## Usage Examples

### Parsing and Redirection
```bash
user@PC:~/Desktop$ echo "Hello World" > hello.txt
user@PC:~/Desktop$ cat hello.txt
Hello World
```

### Compression
```bash
user@PC:~/Desktop$ compress bigfile.txt
Original size: 10.0 MB
Compressed size: 2.5 MB
Compression ratio: 75.0%
Keep original? (y/n): n
Original file removed.
```

### Background Jobs
```bash
user@PC:~/Desktop$ ping google.com &
[Job started] run_command ping google.com (ID: 12345)
user@PC:~/Desktop$ jobs
[1] run_command ping google.com (ID: 12345)
```

## Testing
Run the automated test suite:
```bash
python tests.py
```

## Structure
- `myshell/shell.py`: Main entry point, parser, and loop.
- `myshell/commands.py`: Built-in command implementations.
- `myshell/compressor.py`: Gzip and Zip logic.
- `myshell/utils.py`: Helpers for color, history, and jobs.
