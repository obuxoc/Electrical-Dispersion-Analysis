"""
Utility functions for data loading, signal processing, and analysis.

This module contains shared functions used across the analysis pipeline.
"""

import numpy as np
import pandas as pd
from pathlib import Path
from typing import Tuple, Optional, Dict
import matplotlib.pyplot as plt
from scipy import signal
from scipy.fft import fft, fftfreq, ifft

# Import configuration
import sys
sys.path.append(str(Path(__file__).parent.parent))
import config


def load_oscilloscope_csv(filepath: Path) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Load oscilloscope CSV file.
    
    Parameters
    ----------
    filepath : Path
        Path to CSV file
        
    Returns
    -------
    time : np.ndarray
        Time array [s]
    voltage_input : np.ndarray
        Input voltage (C1) [V]
    voltage_output : np.ndarray
        Output voltage (C2) [V]
    voltage_source : np.ndarray
        Source voltage (C4) [V]
        
    Notes
    -----
    Assumes CSV format from Rohde & Schwarz oscilloscope with columns:
    Time, C1, C2, C4 (or similar)
    """
    # TODO: Implement CSV loading based on actual file structure
    # This is a template - adjust based on actual oscilloscope format
    
    data = pd.read_csv(filepath)
    
    # Extract columns (adjust column names as needed)
    time = data.iloc[:, 0].values
    voltage_input = data.iloc[:, 1].values
    voltage_output = data.iloc[:, 2].values
    
    # Check if C4 exists
    if data.shape[1] > 3:
        voltage_source = data.iloc[:, 3].values
    else:
        voltage_source = None
        
    return time, voltage_input, voltage_output, voltage_source


def compute_fft(time: np.ndarray, signal: np.ndarray, 
                window: Optional[str] = None) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute FFT of a time-domain signal.
    
    Parameters
    ----------
    time : np.ndarray
        Time array [s]
    signal : np.ndarray
        Input signal
    window : str, optional
        Window function to apply ('hann', 'hamming', 'blackman', etc.)
        
    Returns
    -------
    freqs : np.ndarray
        Frequency array [Hz] (positive frequencies only)
    spectrum : np.ndarray
        Complex FFT spectrum (positive frequencies only)
    """
    dt = np.mean(np.diff(time))  # Sampling interval
    N = len(signal)
    
    # Apply window if specified
    if window is not None:
        window_func = np.hanning(N) if window == 'hann' else signal.get_window(window, N)
        signal_windowed = signal * window_func
    else:
        signal_windowed = signal
    
    # Compute FFT
    spectrum = fft(signal_windowed)
    freqs = fftfreq(N, dt)
    
    # Return positive frequencies only
    positive_freq_idx = freqs > 0
    freqs_positive = freqs[positive_freq_idx]
    spectrum_positive = spectrum[positive_freq_idx]
    
    return freqs_positive, spectrum_positive


def compute_transfer_function(freq_input: np.ndarray, spectrum_input: np.ndarray,
                               freq_output: np.ndarray, spectrum_output: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute transfer function H(ω) = Output / Input in frequency domain.
    
    Parameters
    ----------
    freq_input : np.ndarray
        Frequency array for input signal [Hz]
    spectrum_input : np.ndarray
        FFT spectrum of input signal
    freq_output : np.ndarray
        Frequency array for output signal [Hz]
    spectrum_output : np.ndarray
        FFT spectrum of output signal
        
    Returns
    -------
    freq : np.ndarray
        Frequency array [Hz]
    H : np.ndarray
        Complex transfer function H(ω)
        
    Notes
    -----
    Assumes input and output have same frequency grid.
    Adds small regularization to avoid division by zero.
    """
    # Verify frequency grids match
    assert np.allclose(freq_input, freq_output), "Frequency grids must match"
    
    # Compute transfer function with regularization
    H = spectrum_output / (spectrum_input + config.REGULARIZATION)
    
    return freq_input, H


def apply_inverse_filter(freq: np.ndarray, spectrum: np.ndarray, 
                         H: np.ndarray) -> np.ndarray:
    """
    Apply inverse filter (equalizer) to compensate for dispersion and attenuation.
    
    Parameters
    ----------
    freq : np.ndarray
        Frequency array [Hz]
    spectrum : np.ndarray
        FFT spectrum of dispersed signal
    H : np.ndarray
        Transfer function H(ω)
        
    Returns
    -------
    reconstructed_spectrum : np.ndarray
        Reconstructed spectrum after applying H^(-1)
        
    Notes
    -----
    Applies regularization to avoid amplifying noise at low H values.
    """
    # Inverse filter: multiply by 1/H(ω)
    H_inv = 1.0 / (H + config.REGULARIZATION)
    reconstructed_spectrum = spectrum * H_inv
    
    return reconstructed_spectrum


def inverse_fft(spectrum: np.ndarray, N: Optional[int] = None) -> np.ndarray:
    """
    Compute inverse FFT to return to time domain.
    
    Parameters
    ----------
    spectrum : np.ndarray
        Complex FFT spectrum
    N : int, optional
        Number of points in output (zero-padding/truncation)
        
    Returns
    -------
    signal : np.ndarray
        Real-valued time-domain signal
    """
    signal_complex = ifft(spectrum, n=N)
    return np.real(signal_complex)


def detect_bits(time: np.ndarray, signal: np.ndarray, 
                n_bits: int = 8, threshold: Optional[float] = None) -> np.ndarray:
    """
    Detect binary bits from reconstructed signal.
    
    Parameters
    ----------
    time : np.ndarray
        Time array [s]
    signal : np.ndarray
        Reconstructed signal
    n_bits : int
        Number of bits to detect
    threshold : float, optional
        Threshold for bit detection (if None, uses median)
        
    Returns
    -------
    bits : np.ndarray
        Detected bit sequence (0s and 1s)
        
    Notes
    -----
    This is a placeholder - actual implementation depends on signal characteristics.
    """
    # TODO: Implement robust bit detection algorithm
    # This may involve:
    # - Finding bit boundaries
    # - Thresholding
    # - Majority voting within each bit period
    
    if threshold is None:
        threshold = np.median(signal)
    
    # Placeholder: simple thresholding
    bits = (signal > threshold).astype(int)
    
    return bits


def bits_to_ascii(bits: np.ndarray) -> str:
    """
    Convert binary bit array to ASCII character.
    
    Parameters
    ----------
    bits : np.ndarray
        Binary bits (0s and 1s)
        
    Returns
    -------
    char : str
        Decoded ASCII character
    """
    # Convert bits to string
    bit_string = ''.join(bits.astype(int).astype(str))
    
    # Convert binary string to integer
    ascii_value = int(bit_string, 2)
    
    # Convert to character
    char = chr(ascii_value)
    
    return char


def save_figure(fig: plt.Figure, filename: str, dpi: int = 300):
    """
    Save figure to figures directory.
    
    Parameters
    ----------
    fig : matplotlib.figure.Figure
        Figure object
    filename : str
        Filename (without path)
    dpi : int
        Resolution in dots per inch
    """
    filepath = config.FIGURES_DIR / filename
    fig.savefig(filepath, dpi=dpi, bbox_inches='tight')
    print(f"Saved figure: {filepath}")


def save_results(data: Dict, filename: str):
    """
    Save numerical results to CSV file.
    
    Parameters
    ----------
    data : dict
        Dictionary of results
    filename : str
        Filename (without path)
    """
    filepath = config.RESULTS_DIR / filename
    df = pd.DataFrame(data)
    df.to_csv(filepath, index=False)
    print(f"Saved results: {filepath}")


if __name__ == "__main__":
    print("Utilities module loaded successfully.")
    print(f"Configuration imported from: {config.BASE_DIR}")
