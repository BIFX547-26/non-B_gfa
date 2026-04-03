"""
Build script for compiling C extensions for non-B DNA motif detection.

This script compiles the C source code from non-B_gfa/ into a shared library
that can be loaded by Python using ctypes.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


def get_shared_lib_name():
    """Get the appropriate shared library name for the platform."""
    system = platform.system()
    if system == "Windows":
        return "libnonb.dll"
    elif system == "Darwin":
        return "libnonb.dylib"
    else:
        return "libnonb.so"


def get_compiler_flags():
    """Get appropriate compiler flags for the platform."""
    system = platform.system()
    
    base_flags = ["-O2", "-fPIC", "-shared"]
    
    if system == "Windows":
        # Use gcc/mingw on Windows
        return base_flags + ["-lm"]
    elif system == "Darwin":
        # macOS
        return base_flags + ["-undefined", "dynamic_lookup"]
    else:
        # Linux
        return base_flags + ["-lm"]


def compile_c_library():
    """Compile the C source files into a shared library."""
    
    # Paths
    script_dir = Path(__file__).parent.parent.parent
    c_source_dir = script_dir / "non-B_gfa"
    output_dir = script_dir / "nonb_dna" / "_c_extensions"
    
    if not c_source_dir.exists():
        print(f"Error: C source directory not found: {c_source_dir}")
        return False
    
    # Get all C files except gfa.c (which has main())
    c_files = []
    for c_file in c_source_dir.glob("*.c"):
        if c_file.name != "gfa.c":  # Skip main program file
            c_files.append(str(c_file))
    
    if not c_files:
        print("Error: No C source files found")
        return False
    
    # Output library path
    lib_name = get_shared_lib_name()
    output_lib = output_dir / lib_name
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Compiler command
    compiler = "gcc"
    flags = get_compiler_flags()
    
    cmd = [compiler] + flags + ["-o", str(output_lib)] + c_files
    
    print(f"Compiling C library...")
    print(f"Command: {' '.join(cmd)}")
    print(f"Source files: {len(c_files)}")
    print(f"Output: {output_lib}")
    
    try:
        result = subprocess.run(cmd, 
                               capture_output=True, 
                               text=True,
                               cwd=str(c_source_dir))
        
        if result.returncode == 0:
            print(f"✓ Successfully compiled {lib_name}")
            
            if output_lib.exists():
                size = output_lib.stat().st_size
                print(f"✓ Library size: {size:,} bytes")
                return True
            else:
                print(f"Error: Library file not created")
                return False
        else:
            print(f"✗ Compilation failed with return code {result.returncode}")
            if result.stderr:
                print(f"Error output:\n{result.stderr}")
            return False
            
    except FileNotFoundError:
        print(f"Error: Compiler '{compiler}' not found")
        print("Please install gcc/mingw:")
        print("  - Windows: Install MinGW or TDM-GCC")
        print("  - macOS: Install Xcode Command Line Tools")
        print("  - Linux: sudo apt-get install build-essential")
        return False
    except Exception as e:
        print(f"Error during compilation: {e}")
        return False


def verify_library():
    """Verify the compiled library can be loaded."""
    import ctypes
    
    script_dir = Path(__file__).parent.parent.parent
    output_dir = script_dir / "nonb_dna" / "_c_extensions"
    lib_name = get_shared_lib_name()
    lib_path = output_dir / lib_name
    
    if not lib_path.exists():
        print(f"Error: Library not found at {lib_path}")
        return False
    
    try:
        print(f"\nVerifying library...")
        lib = ctypes.CDLL(str(lib_path))
        
        # Try to access some expected functions
        expected_functions = ['findIR', 'findMR', 'findDR', 'findGQ', 
                             'findZDNA', 'findSTR', 'findAPR']
        
        found = []
        for func_name in expected_functions:
            try:
                func = getattr(lib, func_name)
                found.append(func_name)
            except AttributeError:
                pass
        
        if found:
            print(f"✓ Library loaded successfully")
            print(f"✓ Found functions: {', '.join(found)}")
            return True
        else:
            print(f"Warning: Library loaded but no expected functions found")
            return False
            
    except Exception as e:
        print(f"Error loading library: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Building C Extensions for non-B DNA Detection")
    print("=" * 60)
    print()
    
    success = compile_c_library()
    
    if success:
        verify_library()
        print()
        print("=" * 60)
        print("Build complete!")
        print("=" * 60)
        sys.exit(0)
    else:
        print()
        print("=" * 60)
        print("Build failed!")
        print("=" * 60)
        sys.exit(1)
