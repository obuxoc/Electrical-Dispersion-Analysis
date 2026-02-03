"""
Step 3: Reconstruct original signal by applying inverse transfer function.

This script:
1. Loads transfer functions H(ω) from calibration
2. Loads dispersed message signals
3. Applies equalizer H^(-1)(ω) to compensate for dispersion and attenuation
4. Reconstructs original transmitted waveform
5. Compares raw vs reconstructed signals

Usage:
    python 03_reconstruct_signal.py
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
import config
from src.utils import (load_oscilloscope_csv, compute_fft, apply_inverse_filter,
                      inverse_fft, save_results, save_figure)


def load_transfer_functions():
    """
    Load previously extracted transfer functions.
    
    Returns
    -------
    transfer_functions : dict
        Dictionary of transfer function data
    """
    print("Loading transfer functions...")
    
    filepath = config.PROCESSED_DATA_DIR / 'transfer_functions.npy'
    
    if not filepath.exists():
        raise FileNotFoundError(
            f"Transfer functions not found at {filepath}. "
            "Run 02_extract_transfer_function.py first."
        )
    
    transfer_functions = np.load(filepath, allow_pickle=True).item()
    print(f"  Loaded transfer functions for {len(transfer_functions)} frequencies.\n")
    
    return transfer_functions


def reconstruct_signal_at_frequency(freq, transfer_functions):
    """
    Reconstruct signal at a specific carrier frequency.
    
    Parameters
    ----------
    freq : float
        Carrier frequency [Hz]
    transfer_functions : dict
        Dictionary of transfer function data
        
    Returns
    -------
    time : np.ndarray
        Time array
    signal_raw : np.ndarray
        Raw dispersed output signal
    signal_reconstructed : np.ndarray
        Reconstructed signal after equalization
    """
    print(f"  Reconstructing signal at {freq/1e3:.0f} kHz...")
    
    # Load message data
    filename = config.get_message_filename(freq)
    filepath = config.MESSAGE_DATA_DIR / filename
    
    if not filepath.exists():
        print(f"    Warning: {filename} not found. Skipping.")
        return None, None, None
    
    time, v_in, v_out, v_src = load_oscilloscope_csv(filepath)
    
    # Remove DC offset
    v_out = v_out - np.mean(v_out)
    
    # Compute FFT of dispersed output signal
    freqs, spectrum_out = compute_fft(time, v_out, window=config.WINDOW_TYPE)
    
    # Get transfer function for this carrier frequency
    if freq not in transfer_functions:
        print(f"    Warning: Transfer function for {freq} Hz not available.")
        return time, v_out, v_out  # Return raw signal as both
    
    H_data = transfer_functions[freq]
    H = H_data['H_complex']
    
    # TODO: Interpolate H to match frequency grid of message data
    # For now, assume they match (may need adjustment)
    
    # Apply inverse filter (equalizer)
    spectrum_reconstructed = apply_inverse_filter(freqs, spectrum_out, H)
    
    # Transform back to time domain
    signal_reconstructed = inverse_fft(spectrum_reconstructed, N=len(time))
    
    return time, v_out, signal_reconstructed


def reconstruct_all_messages(transfer_functions):
    """
    Reconstruct signals for all message frequencies.
    
    Parameters
    ----------
    transfer_functions : dict
        Dictionary of transfer function data
        
    Returns
    -------
    reconstructed_data : dict
        Dictionary with frequency as key, containing reconstruction results
    """
    reconstructed_data = {}
    
    print("Reconstructing signals...")
    
    for freq in config.FREQUENCIES:
        time, raw, reconstructed = reconstruct_signal_at_frequency(freq, transfer_functions)
        
        if time is not None:
            reconstructed_data[freq] = {
                'time': time,
                'signal_raw': raw,
                'signal_reconstructed': reconstructed
            }
    
    print(f"Reconstructed signals for {len(reconstructed_data)} frequencies.\n")
    return reconstructed_data


def plot_reconstruction_comparison(reconstructed_data):
    """
    Plot comparison of raw vs reconstructed signals.
    
    Parameters
    ----------
    reconstructed_data : dict
        Dictionary of reconstruction results
    """
    print("Plotting reconstruction comparisons...")
    
    # Select a few frequencies to visualize
    plot_freqs = [1000, 5000, 10000, 15000]  # 1, 5, 10, 15 kHz
    plot_freqs = [f for f in plot_freqs if f in reconstructed_data]
    
    n_plots = len(plot_freqs)
    fig, axes = plt.subplots(n_plots, 1, figsize=(14, 3*n_plots))
    
    if n_plots == 1:
        axes = [axes]
    
    for ax, freq in zip(axes, plot_freqs):
        data = reconstructed_data[freq]
        time_ms = data['time'] * 1e3  # Convert to ms
        
        ax.plot(time_ms, data['signal_raw'], alpha=0.7, 
               label='Raw (dispersed)', color='red')
        ax.plot(time_ms, data['signal_reconstructed'], alpha=0.7,
               label='Reconstructed', color='blue')
        
        ax.set_xlabel('Time [ms]')
        ax.set_ylabel('Voltage [V]')
        ax.set_title(f'Signal Reconstruction - {freq/1e3:.0f} kHz')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    save_figure(fig, '03_reconstruction_comparison.png')
    plt.close()


def save_reconstructed_data(reconstructed_data):
    """
    Save reconstructed signals for decoding step.
    
    Parameters
    ----------
    reconstructed_data : dict
        Dictionary of reconstruction results
    """
    print("Saving reconstructed data...")
    
    output_path = config.PROCESSED_DATA_DIR / 'reconstructed_signals.npy'
    np.save(output_path, reconstructed_data, allow_pickle=True)
    print(f"  Saved: {output_path}\n")


def main():
    """Main execution function."""
    print("="*60)
    print("STEP 3: SIGNAL RECONSTRUCTION")
    print("="*60)
    print()
    
    # Load transfer functions
    transfer_functions = load_transfer_functions()
    
    # Reconstruct all message signals
    reconstructed_data = reconstruct_all_messages(transfer_functions)
    
    # Plot comparisons
    plot_reconstruction_comparison(reconstructed_data)
    
    # Save for next step
    save_reconstructed_data(reconstructed_data)
    
    print("="*60)
    print("SIGNAL RECONSTRUCTION COMPLETE")
    print("="*60)
    print(f"Reconstructed signals for {len(reconstructed_data)} frequencies")
    print()
    print("Next step: Run 04_decode_message.py")


if __name__ == "__main__":
    main()
