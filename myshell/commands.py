import os
import sys
import shutil
import glob
import re
from utils import print_error, print_success, print_info, format_size, HAS_COLORAMA, Fore, Style, JOBS
from compressor import compress_file, decompress_file, create_zip, extract_zip, list_zip

COMMANDS = {}

def command(name=None, aliases=None, description=""):
    """Decorator to register commands."""
    def decorator(func):
        cmd_name = name if name else func.__name__.replace('do_', '')
        
        cmd_data = {
            'func': func,
            'description': description,
            'aliases': aliases or []
        }
        
        COMMANDS[cmd_name] = cmd_data
        if aliases:
            for alias in aliases:
                COMMANDS[alias] = cmd_data
        
        return func
    return decorator

# --- Standard Commands (Previous) ---

@command(name='exit', aliases=['quit'], description="Exit the shell.")
def do_exit(args):
    print_info("Goodbye!")
    sys.exit(0)

@command(name='help', description="List all commands and their usage.")
def do_help(args):
    print("Available commands:")
    seen = set()
    for name, data in sorted(COMMANDS.items()):
        if data['func'] in seen:
            continue
        seen.add(data['func'])
        aliases_str = f" ({', '.join(data['aliases'])})" if data['aliases'] else ""
        print(f"  {name}{aliases_str:<10} : {data['description']}")

@command(name='pwd', description="Print current working directory.")
def do_pwd(args):
    print(os.getcwd())

@command(name='cd', description="Change directory.")
def do_cd(args):
    if not args:
        target = os.path.expanduser("~")
    else:
        target = args[0]
    try:
        os.chdir(os.path.expanduser(target))
    except (FileNotFoundError, PermissionError) as e:
        print_error(str(e))

@command(name='ls', aliases=['dir'], description="List directory contents.")
def do_ls(args):
    path = args[0] if args else "."
    if not os.path.exists(path):
        print_error(f"Path not found: {path}")
        return
    if os.path.isfile(path):
        print(f"[FILE] {path} ({format_size(os.path.getsize(path))})")
        return
    items = sorted(os.listdir(path))
    for item in items:
        full = os.path.join(path, item)
        if os.path.isdir(full):
            print(f"[DIR]  {item}")
        else:
             print(f"[FILE] {item:<30} {format_size(os.path.getsize(full))}")

@command(name='clear', aliases=['cls'], description="Clear the screen.")
def do_clear(args):
    os.system('cls' if os.name == 'nt' else 'clear')

@command(name='echo', description="Print text.")
def do_echo(args):
    # args comes as a list of strings, but environment variable substitution happens in shell.py
    print(" ".join(args))

@command(name='mkdir', description="Create directory.")
def do_mkdir(args):
    if not args: return print_error("Usage: mkdir <path>")
    try:
        os.makedirs(args[0], exist_ok=True)
        print_success(f"Directory created: {args[0]}")
    except Exception as e: print_error(str(e))

@command(name='rm', aliases=['del'], description="Remove a file.")
def do_rm(args):
    if not args: return print_error("Usage: rm <file>")
    p = args[0]
    if os.path.isdir(p): return print_error("Is a directory")
    if input(f"Delete {p}? (y/n): ").lower() == 'y':
        os.remove(p)
        print_success("Deleted")

@command(name='cp', aliases=['copy'], description="Copy file.")
def do_cp(args):
    if len(args) < 2: return print_error("Usage: cp <src> <dst>")
    src, dst = args[0], args[1]
    if os.path.isdir(src):
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst) # Simple copy for now to save tokens, previously implemented progress

@command(name='mv', aliases=['move'], description="Move file.")
def do_mv(args):
    if len(args) < 2: return print_error("Usage: mv <src> <dst>")
    shutil.move(args[0], args[1])

@command(name='cat', aliases=['type'], description="Display file content.")
def do_cat(args):
    if not args: return print_error("Usage: cat <file>")
    try:
        with open(args[0], 'r', encoding='utf-8') as f: print(f.read())
    except UnicodeDecodeError:
        print_info("Binary file. Hex preview:")
        with open(args[0], 'rb') as f: print(f.read(256))
    except Exception as e: print_error(str(e))

# --- Compression ---
@command(name='compress', description="Gzip compress file.")
def do_compress(args):
    if not args: return print_error("Usage: compress <file>")
    keep = input("Keep original? (y/n) ").lower() == 'y'
    try: compress_file(args[0], keep)
    except Exception as e: print_error(str(e))

@command(name='decompress', description="Gzip decompress file.")
def do_decompress(args):
    if not args: return print_error("Usage: decompress <file>")
    try: decompress_file(args[0])
    except Exception as e: print_error(str(e))

@command(name='zip', description="Create zip archive.")
def do_zip(args):
    if len(args) < 2: return print_error("Usage: zip <name> <files...>")
    try: create_zip(args[0], args[1:])
    except Exception as e: print_error(str(e))

@command(name='unzip', description="Extract zip archive.")
def do_unzip(args):
    if not args: return print_error("Usage: unzip <archive> [dest]")
    try: extract_zip(args[0], args[1] if len(args) > 1 else None)
    except Exception as e: print_error(str(e))

@command(name='lszip', description="List zip content.")
def do_lszip(args):
    if not args: return print_error("Usage: lszip <archive>")
    try: list_zip(args[0])
    except Exception as e: print_error(str(e))

# --- Priority 2: Env, Jobs, Extra Tools ---

@command(name='set', aliases=['export'], description="Set environment variable. Usage: set VAR=value")
def do_set(args):
    if not args:
        print_error("Usage: set VAR=value")
        return
    
    # Handle "VAR=val" or "VAR val"
    joined = " ".join(args)
    if '=' in joined:
        key, val = joined.split('=', 1)
        os.environ[key.strip()] = val.strip()
    else:
        # User might type "set VAR val"
        if len(args) >= 2:
            os.environ[args[0]] = " ".join(args[1:])
    print_success("Variable set")

@command(name='env', description="List environment variables.")
def do_env(args):
    for k, v in os.environ.items():
        print(f"{k}={v}")

@command(name='jobs', description="List background jobs.")
def do_jobs(args):
    # Clean up finished jobs
    global JOBS
    active_jobs = []
    for job in JOBS:
        if job.is_alive():  # Works for threading.Thread
            active_jobs.append(job)
        else:
            # We could notify finished logic here?
            pass
    JOBS[:] = active_jobs # Update list
    
    if not JOBS:
        print("No active background jobs.")
    else:
        print(f"Active Jobs ({len(JOBS)}):")
        for i, job in enumerate(JOBS):
           print(f"[{i+1}] {job.name} (ID: {job.ident})")

@command(name='tree', description="Display directory tree.")
def do_tree(args):
    path = args[0] if args else "."
    print(path)
    prefix = ""
    
    def walk(directory, prefix):
        entries = sorted(os.listdir(directory))
        entries = [e for e in entries if not e.startswith('.')] # Skip hidden
        count = len(entries)
        for i, entry in enumerate(entries):
            connector = "└── " if i == count - 1 else "├── "
            print(f"{prefix}{connector}{entry}")
            
            full = os.path.join(directory, entry)
            if os.path.isdir(full):
                extension = "    " if i == count - 1 else "│   "
                try:
                    walk(full, prefix + extension)
                except PermissionError:
                    print(f"{prefix}{extension}[Permission Denied]")

    walk(path, "")

@command(name='grep', description="Search text in file. Usage: grep <pattern> <file>")
def do_grep(args):
    if len(args) < 2: return print_error("Usage: grep <pattern> <file>")
    pattern = args[0]
    filename = args[1]
    
    try:
        regex = re.compile(pattern)
        with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
            for i, line in enumerate(f, 1):
                if regex.search(line):
                    print(f"{Fore.CYAN}{filename}:{i}{Style.RESET_ALL}: {line.strip()}")
    except Exception as e:
        print_error(f"Grep error: {str(e)}")

@command(name='wc', description="Word count. Usage: wc <file>")
def do_wc(args):
    if not args: return print_error("Usage: wc <file>")
    fname = args[0]
    try:
        with open(fname, 'rb') as f:
            content = f.read()
            lines = content.count(b'\n')
            words = len(content.split())
            chars = len(content)
            print(f"Lines: {lines}, Words: {words}, Chars: {chars}  {fname}")
    except Exception as e:
        print_error(str(e))

@command(name='find', description="Find files. Usage: find <pattern>")
def do_find(args):
    if not args: return print_error("Usage: find <pattern>")
    pattern = args[0]
    matches = []
    for root, dirs, files in os.walk("."):
        for name in files + dirs:
            if glob.fnmatch.fnmatch(name, pattern):
                print(os.path.join(root, name))
