import gzip
import zipfile
import os
import shutil
from utils import print_error, print_success, print_info, format_size

def compress_file(src_path, keep_original=True):
    """Compresses a file using gzip."""
    if not os.path.exists(src_path):
        raise FileNotFoundError(f"File not found: {src_path}")
        
    dst_path = src_path + ".gz"
    
    with open(src_path, 'rb') as f_in:
        with gzip.open(dst_path, 'wb') as f_out:
            shutil.copyfileobj(f_in, f_out)
            
    original_size = os.path.getsize(src_path)
    compressed_size = os.path.getsize(dst_path)
    ratio = (1 - compressed_size / original_size) * 100 if original_size > 0 else 0
    
    print_info(f"Original size: {format_size(original_size)}")
    print_info(f"Compressed size: {format_size(compressed_size)}")
    print_info(f"Compression ratio: {ratio:.1f}%")
    
    if not keep_original:
        os.remove(src_path)
        print_success(f"Original file removed.")
        
    return dst_path

def decompress_file(src_path):
    """Decompresses a gzip file."""
    if not os.path.exists(src_path):
        raise FileNotFoundError(f"File not found: {src_path}")
        
    if not src_path.endswith('.gz'):
        # Try to infer output name or just complain? 
        # Requirement says "Handle errors (corrupted files, not a gzip file)"
        # We will assume user knows what they are doing or strictly enforce extension?
        # Let's strictly enforce or warn.
        pass

    dst_path = src_path[:-3] if src_path.endswith('.gz') else src_path + ".decoded"
    
    try:
        with gzip.open(src_path, 'rb') as f_in:
            with open(dst_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
    except gzip.BadGzipFile:
        raise ValueError("Not a valid gzip file")
        
    final_size = os.path.getsize(dst_path)
    print_success(f"Decompressed to {dst_path}")
    print_info(f"Size: {format_size(final_size)}")
    return dst_path

def create_zip(archive_name, files):
    """Creates a zip archive from a list of files."""
    if not archive_name.endswith('.zip'):
        archive_name += '.zip'
        
    total_original = 0
    
    with zipfile.ZipFile(archive_name, 'w', zipfile.ZIP_DEFLATED) as zf:
        for file_path in files:
            if os.path.isdir(file_path):
                for root, dirs, files_in_dir in os.walk(file_path):
                    for f in files_in_dir:
                        full_path = os.path.join(root, f)
                        arcname = os.path.relpath(full_path, start=os.path.dirname(file_path))
                        print(f"Adding {full_path} as {arcname}...")
                        zf.write(full_path, arcname)
                        total_original += os.path.getsize(full_path)
            else:
                if os.path.exists(file_path):
                    print(f"Adding {file_path}...")
                    zf.write(file_path, os.path.basename(file_path))
                    total_original += os.path.getsize(file_path)
                else:
                    print_error(f"File not found: {file_path}")

    compressed_size = os.path.getsize(archive_name)
    saved = total_original - compressed_size
    print_success(f"Archive created: {archive_name}")
    print_info(f"Total size saved: {format_size(saved)}")

def extract_zip(archive_name, dest_dir=None):
    """Extracts a zip archive."""
    if not os.path.exists(archive_name):
        raise FileNotFoundError(f"Archive not found: {archive_name}")
        
    if not zipfile.is_zipfile(archive_name):
        raise ValueError("Not a valid zip file")
        
    target = dest_dir if dest_dir else "."
    
    with zipfile.ZipFile(archive_name, 'r') as zf:
        file_list = zf.namelist()
        print_info(f"Extracting {len(file_list)} files to {target}...")
        for f in file_list:
            print(f"  {f}")
            zf.extract(f, target)
            
    print_success("Extraction complete.")

def list_zip(archive_name):
    """Lists contents of a zip archive."""
    if not os.path.exists(archive_name):
        raise FileNotFoundError(f"Archive not found: {archive_name}")
    
    if not zipfile.is_zipfile(archive_name):
        raise ValueError("Not a valid zip file")
        
    print(f"{'File Name':<40} {'Size':<10} {'Ratio':<10}")
    print("-" * 65)
    
    with zipfile.ZipFile(archive_name, 'r') as zf:
        for info in zf.infolist():
            size = format_size(info.file_size)
            ratio = f"{(1 - info.compress_size/info.file_size)*100:.0f}%" if info.file_size > 0 else "0%"
            print(f"{info.filename:<40} {size:<10} {ratio:<10}")
