"""
Step 4: Decode binary message from reconstructed signals.

This script:
1. Loads reconstructed signals from all frequencies
2. Detects binary bits from reconstructed waveforms
3. Combines bits to decode ASCII message
4. Verifies decoded message matches expected 'i' character
5. Analyzes reconstruction quality

Usage:
    python 04_decode_message.py
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
import config
from src.utils import detect_bits, bits_to_ascii, save_results, save_figure


def load_reconstructed_signals():
    """
    Load previously reconstructed signals.
    
    Returns
    -------
    reconstructed_data : dict
        Dictionary of reconstruction results
    """
    print("Loading reconstructed signals...")
    
    filepath = config.PROCESSED_DATA_DIR / 'reconstructed_signals.npy'
    
    if not filepath.exists():
        raise FileNotFoundError(
            f"Reconstructed signals not found at {filepath}. "
            "Run 03_reconstruct_signal.py first."
        )
    
    reconstructed_data = np.load(filepath, allow_pickle=True).item()
    print(f"  Loaded reconstructed signals for {len(reconstructed_data)} frequencies.\n")
    
    return reconstructed_data


def decode_bits_from_signals(reconstructed_data):
    """
    Decode binary bits from reconstructed signals.
    
    Parameters
    ----------
    reconstructed_data : dict
        Dictionary of reconstruction results
        
    Returns
    -------
    decoded_bits : dict
        Dictionary with frequency as key, containing detected bits
        
    Notes
    -----
    This is a placeholder. Actual implementation depends on:
    - How bits are encoded (pulse presence/absence, amplitude, etc.)
    - Bit timing and synchronization
    - Optimal detection strategy
    """
    print("Decoding bits from reconstructed signals...")
    
    decoded_bits = {}
    
    for freq in sorted(reconstructed_data.keys()):
        print(f"  Processing {freq/1e3:.0f} kHz...")
        
        data = reconstructed_data[freq]
        signal = data['signal_reconstructed']
        time = data['time']
        
        # TODO: Implement robust bit detection
        # This may involve:
        # - Identifying bit boundaries
        # - Thresholding or matched filtering
        # - Extracting one bit per frequency or multiple bits
        
        # Placeholder: simple thresholding
        threshold = np.median(signal)
        detected_bit = 1 if np.mean(signal > threshold) > 0.5 else 0
        
        decoded_bits[freq] = detected_bit
        print(f"    Detected bit: {detected_bit}")
    
    print()
    return decoded_bits


def reconstruct_ascii_message(decoded_bits):
    """
    Reconstruct ASCII message from decoded bits.
    
    Parameters
    ----------
    decoded_bits : dict
        Dictionary of detected bits per frequency
        
    Returns
    -------
    message : str
        Decoded ASCII character
    bit_sequence : str
        Binary bit sequence
        
    Notes
    -----
    Assumes one bit per frequency, MSB first, starting from first '1'.
    May need adjustment based on actual encoding scheme.
    """
    print("Reconstructing ASCII message...")
    
    # Sort frequencies
    freqs_sorted = sorted(decoded_bits.keys())
    
    # Extract bit sequence
    bit_sequence = ''.join([str(decoded_bits[f]) for f in freqs_sorted])
    print(f"  Bit sequence: {bit_sequence}")
    
    # Find first '1' and take 7 bits from there (as per user's note)
    first_one = bit_sequence.find('1')
    if first_one == -1:
        print("  Warning: No '1' bits detected!")
        return None, bit_sequence
    
    # Take 7 bits starting from first '1'
    message_bits = bit_sequence[first_one:first_one+7]
    
    if len(message_bits) < 7:
        print(f"  Warning: Only {len(message_bits)} bits available after first '1'")
        # Pad with zeros if needed
        message_bits = message_bits + '0' * (7 - len(message_bits))
    
    print(f"  Message bits (7 bits from first '1'): {message_bits}")
    
    # Convert to ASCII
    # Prepend assumed leading '0' to make 8 bits
    full_byte = '0' + message_bits
    ascii_value = int(full_byte, 2)
    message = chr(ascii_value)
    
    print(f"  Binary (with leading 0): {full_byte}")
    print(f"  ASCII value: {ascii_value}")
    print(f"  Decoded character: '{message}'")
    print()
    
    return message, bit_sequence


def verify_message(decoded_message):
    """
    Verify decoded message matches expected character.
    
    Parameters
    ----------
    decoded_message : str
        Decoded ASCII character
    """
    print("Verifying decoded message...")
    
    expected = config.MESSAGE_CHAR
    expected_ascii = config.MESSAGE_ASCII
    expected_binary = config.MESSAGE_BINARY
    
    print(f"  Expected: '{expected}' (ASCII {expected_ascii}, binary {expected_binary})")
    
    if decoded_message == expected:
        print(f"  ✓ SUCCESS! Decoded message matches expected character.")
    else:
        print(f"  ✗ MISMATCH! Decoded '{decoded_message}' != expected '{expected}'")
    
    print()


def plot_decoded_message(reconstructed_data, decoded_bits):
    """
    Visualize decoded message alongside reconstructed signals.
    
    Parameters
    ----------
    reconstructed_data : dict
        Dictionary of reconstruction results
    decoded_bits : dict
        Dictionary of detected bits
    """
    print("Creating decoded message visualization...")
    
    freqs_sorted = sorted(decoded_bits.keys())
    n_freqs = len(freqs_sorted)
    
    fig, axes = plt.subplots(n_freqs, 1, figsize=(14, 2*n_freqs))
    
    if n_freqs == 1:
        axes = [axes]
    
    for ax, freq in zip(axes, freqs_sorted):
        data = reconstructed_data[freq]
        time_ms = data['time'] * 1e3
        signal = data['signal_reconstructed']
        bit = decoded_bits[freq]
        
        ax.plot(time_ms, signal, color='blue', alpha=0.7)
        ax.axhline(y=0, color='black', linestyle='--', linewidth=0.5)
        
        ax.set_ylabel('Voltage [V]')
        ax.set_title(f'{freq/1e3:.0f} kHz → Bit: {bit}')
        ax.grid(True, alpha=0.3)
    
    axes[-1].set_xlabel('Time [ms]')
    
    plt.tight_layout()
    save_figure(fig, '04_decoded_bits.png')
    plt.close()


def save_decoding_results(decoded_message, bit_sequence, decoded_bits):
    """
    Save decoding results to file.
    
    Parameters
    ----------
    decoded_message : str
        Decoded ASCII character
    bit_sequence : str
        Full bit sequence
    decoded_bits : dict
        Dictionary of detected bits per frequency
    """
    print("Saving decoding results...")
    
    results = {
        'decoded_character': decoded_message,
        'bit_sequence': bit_sequence,
        'expected_character': config.MESSAGE_CHAR,
        'match': decoded_message == config.MESSAGE_CHAR,
        'frequencies_kHz': [f/1e3 for f in sorted(decoded_bits.keys())],
        'bits': [decoded_bits[f] for f in sorted(decoded_bits.keys())]
    }
    
    # Save as text file
    output_path = config.RESULTS_DIR / 'decoded_message.txt'
    with open(output_path, 'w') as f:
        f.write("="*60 + "\n")
        f.write("MESSAGE DECODING RESULTS\n")
        f.write("="*60 + "\n\n")
        f.write(f"Decoded Character: '{decoded_message}'\n")
        f.write(f"Expected Character: '{config.MESSAGE_CHAR}'\n")
        f.write(f"Match: {results['match']}\n\n")
        f.write(f"Bit Sequence: {bit_sequence}\n")
        f.write(f"Expected Binary: {config.MESSAGE_BINARY}\n\n")
        f.write(f"Frequency-Bit Mapping:\n")
        for freq, bit in zip(results['frequencies_kHz'], results['bits']):
            f.write(f"  {freq:5.1f} kHz → {bit}\n")
    
    print(f"  Saved: {output_path}\n")


def main():
    """Main execution function."""
    print("="*60)
    print("STEP 4: MESSAGE DECODING")
    print("="*60)
    print()
    
    # Load reconstructed signals
    reconstructed_data = load_reconstructed_signals()
    
    # Decode bits
    decoded_bits = decode_bits_from_signals(reconstructed_data)
    
    # Reconstruct message
    decoded_message, bit_sequence = reconstruct_ascii_message(decoded_bits)
    
    # Verify
    if decoded_message:
        verify_message(decoded_message)
    
    # Plot results
    plot_decoded_message(reconstructed_data, decoded_bits)
    
    # Save results
    save_decoding_results(decoded_message, bit_sequence, decoded_bits)
    
    print("="*60)
    print("MESSAGE DECODING COMPLETE")
    print("="*60)
    print(f"Final decoded character: '{decoded_message}'")
    print()


if __name__ == "__main__":
    main()
