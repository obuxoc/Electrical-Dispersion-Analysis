"""
Configuration file for Electrical Dispersion Analysis project.

Contains all experimental parameters, circuit specifications, and analysis settings.
"""

import numpy as np
from pathlib import Path

# ============================================================================
# PROJECT PATHS
# ============================================================================

# Base directory (root of repository)
BASE_DIR = Path(__file__).parent

# Data directories
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
CALIB_DATA_DIR = RAW_DATA_DIR / "calib"
MESSAGE_DATA_DIR = RAW_DATA_DIR / "message"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Output directories
FIGURES_DIR = BASE_DIR / "figures"
RESULTS_DIR = BASE_DIR / "results"

# ============================================================================
# TRANSMISSION LINE CIRCUIT PARAMETERS
# ============================================================================

# Lumped circuit components
L = 330e-6          # Inductance per section [H] (330 µH)
C = 15e-9           # Capacitance per section [F] (15 nF)
N_SECTIONS = 40     # Number of LC sections in transmission line

# Characteristic impedance (low frequency approximation)
Z0 = np.sqrt(L / C)  # Approximately 148 Ω

# Cut-off frequency
OMEGA_CUTOFF = 2 / np.sqrt(L * C)  # Angular frequency [rad/s]
F_CUTOFF = OMEGA_CUTOFF / (2 * np.pi)  # Frequency [Hz]

# Phase velocity (low frequency approximation)
V_PHASE = 1 / np.sqrt(L * C)  # [sections/s]

# ============================================================================
# EXPERIMENTAL PARAMETERS
# ============================================================================

# Signal generation
V_PEAK = 5.0        # Peak voltage [V]
DUTY_CYCLE = 0.1    # Square pulse duty cycle (10%)

# Frequency sweep
FREQ_MIN = 1e3      # Minimum frequency [Hz] (1 kHz)
FREQ_MAX = 15e3     # Maximum frequency [Hz] (15 kHz)
FREQ_STEP = 1e3     # Frequency step [Hz] (1 kHz)
FREQUENCIES = np.arange(FREQ_MIN, FREQ_MAX + FREQ_STEP, FREQ_STEP)

# Data acquisition
SAMPLING_RATE_ESTIMATE = 100e3  # Approximate sampling rate [Hz] (100 kHz)
                                 # Note: Verify from data analysis

# Oscilloscope channels
CHANNEL_INPUT = "C1"    # Input voltage (transmission line input)
CHANNEL_OUTPUT = "C2"   # Output voltage (transmission line output)
CHANNEL_SOURCE = "C4"   # Function generator source (for reference)

# ============================================================================
# MESSAGE ENCODING
# ============================================================================

# ASCII character transmitted
MESSAGE_CHAR = 'i'
MESSAGE_ASCII = ord(MESSAGE_CHAR)  # 105
MESSAGE_BINARY = format(MESSAGE_ASCII, '08b')  # '01101001'

# Encoding scheme
BIT_ORDER = "MSB"  # Most Significant Bit first
N_BITS = 8         # Total bits in message
N_BITS_DECODE = 7  # Bits to decode (excluding leading 0)

# ============================================================================
# ANALYSIS SETTINGS
# ============================================================================

# FFT parameters
WINDOW_TYPE = "hann"  # Window function for FFT (hann, hamming, blackman, etc.)
NFFT = None           # FFT length (None = auto from data length)

# Transfer function extraction
MIN_AMPLITUDE_THRESHOLD = 1e-6  # Minimum amplitude to avoid division by zero

# Signal reconstruction
FILTER_TYPE = "inverse"  # Type of equalizer ('inverse', 'wiener', etc.)
REGULARIZATION = 1e-10   # Regularization parameter for numerical stability

# ============================================================================
# PLOTTING SETTINGS
# ============================================================================

# Figure settings
FIGURE_DPI = 300
FIGURE_FORMAT = "png"
FIGURE_SIZE = (10, 6)

# Style
PLOT_STYLE = "seaborn-v0_8-darkgrid"  # Matplotlib style

# Colors (use Imperial College colors optionally)
COLOR_INPUT = "#003E74"   # Imperial blue
COLOR_OUTPUT = "#DD2501"  # Imperial red
COLOR_THEORY = "#00A9CE"  # Light blue

# ============================================================================
# FILE NAMING CONVENTIONS
# ============================================================================

def get_calib_filename(frequency_hz):
    """Generate calibration data filename for given frequency."""
    return f"calib_{int(frequency_hz/1000)}kHz.csv"

def get_message_filename(frequency_hz):
    """Generate message data filename for given frequency."""
    return f"message_{int(frequency_hz/1000)}kHz.csv"

# ============================================================================
# VALIDATION
# ============================================================================

# Create directories if they don't exist
for directory in [CALIB_DATA_DIR, MESSAGE_DATA_DIR, PROCESSED_DATA_DIR, 
                  FIGURES_DIR, RESULTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

if __name__ == "__main__":
    print("=" * 60)
    print("ELECTRICAL DISPERSION ANALYSIS - CONFIGURATION")
    print("=" * 60)
    print(f"\nCircuit Parameters:")
    print(f"  L = {L*1e6:.1f} µH")
    print(f"  C = {C*1e9:.1f} nF")
    print(f"  Z0 = {Z0:.1f} Ω")
    print(f"  f_cutoff = {F_CUTOFF/1e3:.2f} kHz")
    print(f"  v_phase = {V_PHASE:.2f} sections/s")
    print(f"\nFrequency Range:")
    print(f"  {FREQ_MIN/1e3:.0f} - {FREQ_MAX/1e3:.0f} kHz ({len(FREQUENCIES)} steps)")
    print(f"\nMessage:")
    print(f"  Character: '{MESSAGE_CHAR}'")
    print(f"  ASCII: {MESSAGE_ASCII}")
    print(f"  Binary: {MESSAGE_BINARY} ({BIT_ORDER})")
    print(f"\nPaths:")
    print(f"  Calibration: {CALIB_DATA_DIR}")
    print(f"  Message: {MESSAGE_DATA_DIR}")
    print(f"  Figures: {FIGURES_DIR}")
    print("=" * 60)
