import sys

def get_printers():
    """
    Returns a list of available printer names.
    """
    printers = []
    
    try:
        if sys.platform == "win32":
            import win32print
            printers = [printer[2] for printer in win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL)]
        
        elif sys.platform == "darwin" or sys.platform.startswith("linux"):
            import subprocess
            # For macOS and Linux, use lpstat
            command_output = subprocess.check_output(["lpstat", "-p"], text=True)
            for line in command_output.splitlines():
                # Output is typically "printer <name> is ..."
                if line.startswith("printer "):
                    printers.append(line.split()[1])
        
        else:
            print(f"Unsupported platform: {sys.platform}")

    except ImportError:
        if sys.platform == "win32":
            print("Error: pywin32 is not installed. Please install it using 'pip install pywin32'")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        
    return printers

if __name__ == "__main__":
    available_printers = get_printers()
    
    if available_printers:
        print("Available printers:")
        for printer in available_printers:
            print(f"- {printer}")
    else:
        print("No printers found.")