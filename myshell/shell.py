import os
import sys
import shlex
import socket
import platform
import atexit
import threading
from contextlib import contextmanager
from commands import COMMANDS
from utils import print_error, print_info, HAS_COLORAMA, Fore, Style, JOBS

HISTORY_FILE = os.path.expanduser("~/.shell_history")
HISTORY = []

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                for line in f:
                    HISTORY.append(line.strip())
        except Exception:
            pass

def save_history():
    try:
        to_save = HISTORY[-100:]
        with open(HISTORY_FILE, 'w') as f:
            for line in to_save:
                f.write(line + "\n")
    except Exception:
        pass

atexit.register(save_history)

def add_to_history(cmd):
    if cmd and (not HISTORY or HISTORY[-1] != cmd):
        HISTORY.append(cmd)

def get_history_command(index_str):
    try:
        idx = int(index_str)
        if idx < 0: real_idx = len(HISTORY) + idx
        else: real_idx = idx - 1
        if 0 <= real_idx < len(HISTORY): return HISTORY[real_idx]
    except ValueError: pass
    return None

def get_prompt():
    user = os.environ.get('USERNAME', 'user')
    machine = platform.node()
    cwd = os.getcwd()
    home = os.path.expanduser("~")
    try:
        if cwd.startswith(home): cwd = "~" + cwd[len(home):]
    except ValueError: pass
        
    if HAS_COLORAMA:
        return f"{Fore.CYAN}{user}@{machine}{Style.RESET_ALL}:{Fore.YELLOW}{cwd}{Style.RESET_ALL}$ "
    else:
        return f"{user}@{machine}:{cwd}$ "

@contextmanager
def redirect_stdout(path, append=False):
    if not path:
        yield
        return
    mode = 'a' if append else 'w'
    old_stdout = sys.stdout
    try:
        with open(path, mode, encoding='utf-8') as f:
            sys.stdout = f
            yield
    except Exception as e:
        sys.stdout = old_stdout
        print_error(f"Redirection error: {str(e)}")
        yield
    finally:
        sys.stdout = old_stdout

def expand_variables(args):
    expanded = []
    for arg in args:
        # Expand $VAR
        if '$' in arg:
            # Simple replacement
            for key, val in os.environ.items():
                if f"${key}" in arg:
                    arg = arg.replace(f"${key}", val)
        expanded.append(arg)
    return expanded

def parse_input(user_input):
    try:
        parts = shlex.split(user_input, posix=False)
    except ValueError:
        print_error("Error parsing input: mismatched quotes")
        return None, [], None, False

    if not parts:
        return None, [], None, False

    if parts[0].startswith('!'):
        if parts[0] == '!!': expanded = get_history_command("-1")
        else: expanded = get_history_command(parts[0][1:])
        if expanded:
            print_info(f"Repeating: {expanded}")
            return parse_input(expanded)
        else:
            print_error(f"History event not found: {parts[0]}")
            return None, [], None, False

    # Check for background flag &
    is_background = False
    if parts[-1] == '&':
        is_background = True
        parts = parts[:-1]
    
    cmd = parts[0]
    raw_args = parts[1:]
    
    clean_args = []
    redirects = {'out': None, 'append': False}
    
    i = 0
    while i < len(raw_args):
        arg = raw_args[i]
        if arg == '>':
            if i + 1 < len(raw_args):
                redirects['out'] = raw_args[i+1]
                redirects['append'] = False
                i += 2
                continue
            else:
                print_error("Syntax error: > requires a filename")
                return None, [], None, False
        elif arg == '>>':
            if i + 1 < len(raw_args):
                redirects['out'] = raw_args[i+1]
                redirects['append'] = True
                i += 2
                continue
            else:
                print_error("Syntax error: >> requires a filename")
                return None, [], None, False
        elif arg.startswith('>') and len(arg) > 1:
             redirects['out'] = arg[1:]
             redirects['append'] = False
             i += 1
        else:
            clean_args.append(arg)
            i += 1
            
    # Expand variables
    clean_args = expand_variables(clean_args)
            
    return cmd, clean_args, redirects, is_background

def run_command(cmd_name, args, redirects):
    if cmd_name in COMMANDS:
        func = COMMANDS[cmd_name]['func']
        try:
            out_path = redirects['out'] if redirects else None
            append_mode = redirects['append'] if redirects else False
            with redirect_stdout(out_path, append_mode):
                func(args)
        except Exception as e:
            print_error(f"Command execution error: {str(e)}")
    else:
        # System command
        import subprocess
        try:
            cmd_line = subprocess.list2cmdline([cmd_name] + args)
            out_file = None
            if redirects and redirects['out']:
                 mode = 'a' if redirects['append'] else 'w'
                 out_file = open(redirects['out'], mode)
            subprocess.run(cmd_line, shell=True, stdout=out_file if out_file else None)
            if out_file: out_file.close()
        except Exception as e:
            print_error(f"System command execution error: {str(e)}")

def main():
    if HAS_COLORAMA:
        print(f"{Fore.GREEN}Welcome to MyShell ({platform.system()} {platform.release()}){Style.RESET_ALL}")
    else:
        print(f"Welcome to MyShell")
    print("Type 'help' for available commands.")
    load_history()
    
    while True:
        try:
            prompt = get_prompt()
            user_input = input(prompt).strip()
            if not user_input: continue
            
            add_to_history(user_input)
            
            cmd_name, args, redirects, is_background = parse_input(user_input)
            if not cmd_name: continue
            
            if is_background:
                # Run in thread
                t = threading.Thread(target=run_command, args=(cmd_name, args, redirects), name=f"{cmd_name} {' '.join(args)}")
                t.daemon = True # Allow exit even if running? Or wait? Shell usually waits for background jobs on exit unless disowned.
                t.start()
                JOBS.append(t)
                print(f"[Job started] {t.name} (ID: {t.ident})")
            else:
                run_command(cmd_name, args, redirects)

        except KeyboardInterrupt:
            print("\nType 'exit' to quit.")
        except EOFError:
            print()
            sys.exit(0)

if __name__ == "__main__":
    main()
