# --- Engine Configuration ---
# The maximum number of concurrent transforms (subprocess) to run at once.
# This is a critical setting to prevent being flagged as a DoS attack
# and to manage system resources.
MAX_CONCURRENT_TRANSFORMS = 5

# --- TUI Configuration ---
# The title to be displayed in the TUI.
APP_TITLE = "Intelligent OSINT Framework"

# --- Tool Paths ---
# If tools are not in the system's PATH, specify their full paths here.
# For tools cloned into the 'tools' directory.
SUBLIST3R_PATH = "tools/sublist3r/sublist3r.py"
SHERLOCK_PATH = "tools/sherlock/sherlock/sherlock.py"
DNSRECON_PATH = "tools/dnsrecon/dnsrecon.py"
