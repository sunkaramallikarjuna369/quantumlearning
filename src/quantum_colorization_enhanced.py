"""
Enhanced Quantum Pseudo-Colorization Demo

This enhanced version produces clearer, more vibrant colorized images with:
- 8-color palette (3 qubits) for richer colors
- Soft blending mode for smoother results
- Larger image sizes (32x32 or 64x64)
- Better performance with simulator reuse
- Command-line options for customization

Educational concepts demonstrated:
- Rotation gates (RY) encoding classical data
- Multi-qubit entanglement with CNOT gates
- Quantum measurement and probability distributions
- Soft blending using quantum probabilities
"""

import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from braket.circuits import Circuit
from braket.devices import LocalSimulator
from tqdm import tqdm
import os
import sys
import argparse
import colorsys

try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass


def generate_color_palette(num_colors=8):
    """
    Generate a vibrant color palette using HSV color space.
    
    Args:
        num_colors: Number of colors to generate (4, 8, or 16)
    
    Returns:
        Dictionary mapping color codes to RGB arrays
    """
    palette = {}
    for i in range(num_colors):
        hue = i / num_colors
        saturation = 0.9
        value = 0.95
        
        r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)
        rgb = np.array([int(r * 255), int(g * 255), int(b * 255)])
        
        num_bits = int(np.ceil(np.log2(num_colors)))
        code = format(i, f'0{num_bits}b')
        palette[code] = rgb
    
    return palette


COLOR_PALETTE_8 = generate_color_palette(8)


def load_and_preprocess_image(image_path, target_size=(32, 32)):
    """
    Load an image and preprocess it for quantum colorization.
    
    Args:
        image_path: Path to the input image
        target_size: Target size (height, width)
    
    Returns:
        numpy array of normalized pixel intensities [0, 1]
    """
    print(f"Loading image from: {image_path}")
    img = Image.open(image_path)
    
    if img.mode != 'L':
        img = img.convert('L')
    
    img = img.resize(target_size, Image.Resampling.LANCZOS)
    
    img_array = np.array(img, dtype=np.float32) / 255.0
    
    print(f"Image shape: {img_array.shape}")
    print(f"Pixel intensity range: [{img_array.min():.3f}, {img_array.max():.3f}]")
    
    return img_array


def create_colorization_circuit(intensity, num_color_qubits=3):
    """
    Create an enhanced quantum circuit for colorizing a single pixel.
    
    Circuit structure (4 qubits for 8 colors):
    - q0: Intensity qubit (encodes grayscale value)
    - q1, q2, q3: Color qubits (3 bits = 8 colors)
    
    Args:
        intensity: Grayscale intensity value [0, 1]
        num_color_qubits: Number of color qubits (2=4 colors, 3=8 colors, 4=16 colors)
    
    Returns:
        Braket Circuit object
    """
    circuit = Circuit()
    
    theta_intensity = np.pi * intensity
    circuit.ry(0, theta_intensity)
    
    for i in range(num_color_qubits):
        circuit.cnot(0, i + 1)
        
        theta_color = np.pi * (0.3 + 0.7 * intensity + 0.1 * i)
        circuit.ry(i + 1, theta_color)
        
        if i > 0:
            circuit.cnot(i, i + 1)
    
    return circuit


def simulate_pixel_colorization(intensity, device, shots=1000, num_color_qubits=3, mode='soft', palette=None):
    """
    Simulate the quantum colorization circuit for a single pixel.
    
    Args:
        intensity: Grayscale intensity value [0, 1]
        device: Braket LocalSimulator instance (reused for performance)
        shots: Number of measurement shots
        num_color_qubits: Number of color qubits
        mode: 'hard' (most probable color) or 'soft' (probability-weighted blend)
        palette: Color palette dictionary
    
    Returns:
        RGB color array
    """
    if palette is None:
        palette = COLOR_PALETTE_8
    
    circuit = create_colorization_circuit(intensity, num_color_qubits)
    
    task = device.run(circuit, shots=shots)
    result = task.result()
    
    counts = result.measurement_counts
    
    color_counts = {}
    for state, count in counts.items():
        if len(state) >= num_color_qubits + 1:
            color_bits = state[-(num_color_qubits+1):-1]
            color_code = color_bits[::-1]
            color_counts[color_code] = color_counts.get(color_code, 0) + count
    
    if mode == 'hard':
        if color_counts:
            most_probable_color = max(color_counts.items(), key=lambda x: x[1])[0]
            return palette.get(most_probable_color, palette['000'])
    else:  # soft blending
        total_counts = sum(color_counts.values())
        blended_color = np.zeros(3, dtype=np.float32)
        
        for color_code, count in color_counts.items():
            probability = count / total_counts
            color = palette.get(color_code, palette['000'])
            blended_color += probability * color
        
        return blended_color.astype(np.uint8)


def colorize_image(grayscale_image, shots=1000, num_color_qubits=3, mode='soft', palette=None):
    """
    Colorize an entire grayscale image using quantum circuits.
    
    Args:
        grayscale_image: 2D numpy array of grayscale intensities [0, 1]
        shots: Number of measurement shots per pixel
        num_color_qubits: Number of color qubits (2, 3, or 4)
        mode: 'hard' or 'soft' blending
        palette: Color palette dictionary
    
    Returns:
        3D numpy array of RGB color image
    """
    if palette is None:
        palette = generate_color_palette(2 ** num_color_qubits)
    
    height, width = grayscale_image.shape
    color_image = np.zeros((height, width, 3), dtype=np.uint8)
    
    num_colors = 2 ** num_color_qubits
    
    print(f"\n{'='*60}")
    print(f"Enhanced Quantum Colorization Process")
    print(f"{'='*60}")
    print(f"Image size: {height}x{width} = {height*width} pixels")
    print(f"Color qubits: {num_color_qubits} ({num_colors} colors)")
    print(f"Blending mode: {mode}")
    print(f"Measurement shots per pixel: {shots}")
    print(f"\nColor Palette ({num_colors} colors):")
    for i, (code, rgb) in enumerate(list(palette.items())[:8]):  # Show first 8
        print(f"  {code}: RGB{tuple(rgb)}")
    if num_colors > 8:
        print(f"  ... and {num_colors - 8} more colors")
    
    print(f"\nInitializing quantum simulator...")
    device = LocalSimulator()
    
    print(f"\nProcessing pixels...")
    for i in tqdm(range(height), desc="Rows"):
        for j in range(width):
            intensity = grayscale_image[i, j]
            
            rgb_color = simulate_pixel_colorization(
                intensity, device, shots, num_color_qubits, mode, palette
            )
            color_image[i, j] = rgb_color
    
    print(f"\nColorization complete!")
    
    return color_image


def visualize_quantum_circuit_example(output_dir, num_color_qubits=3):
    """
    Create and visualize an example quantum colorization circuit.
    
    Args:
        output_dir: Directory to save the circuit diagram
        num_color_qubits: Number of color qubits
    """
    print(f"\n{'='*60}")
    print(f"Example Quantum Circuit for Single Pixel")
    print(f"{'='*60}")
    
    example_intensity = 0.7
    circuit = create_colorization_circuit(example_intensity, num_color_qubits)
    
    num_colors = 2 ** num_color_qubits
    print(f"\nCircuit for pixel with intensity = {example_intensity}")
    print(f"\nCircuit Structure ({1 + num_color_qubits} qubits, {num_colors} colors):")
    print(f"  q0: Intensity qubit (encodes grayscale value)")
    for i in range(num_color_qubits):
        print(f"  q{i+1}: Color bit {i+1}")
    
    print(f"\nGates Applied:")
    print(f"  1. RY(θ) on q0: Encodes intensity as rotation angle")
    for i in range(num_color_qubits):
        print(f"  {2+i*3}. CNOT(q0, q{i+1}): Entangles intensity with color bit {i+1}")
        print(f"  {3+i*3}. RY(θ{i+1}) on q{i+1}: Rotates color bit {i+1}")
        if i > 0:
            print(f"  {4+i*3}. CNOT(q{i}, q{i+1}): Creates interference between color bits")
    
    print(f"\n{circuit}")
    
    os.makedirs(output_dir, exist_ok=True)
    circuit_path = os.path.join(output_dir, 'colorization_circuit_enhanced.txt')
    with open(circuit_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(f"Enhanced Quantum Colorization Circuit\n")
        f.write(f"Pixel intensity: {example_intensity}\n")
        f.write(f"Color qubits: {num_color_qubits} ({2**num_color_qubits} colors)\n")
        f.write(f"{'='*60}\n\n")
        f.write(str(circuit))
    
    print(f"\nCircuit diagram saved to: {circuit_path}")


def visualize_results(grayscale_image, color_image, output_dir, mode='soft'):
    """
    Visualize the grayscale input and colorized output.
    
    Args:
        grayscale_image: Original grayscale image
        color_image: Quantum-colorized image
        output_dir: Directory to save visualizations
        mode: Blending mode used
    """
    os.makedirs(output_dir, exist_ok=True)
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    axes[0].imshow(grayscale_image, cmap='gray', vmin=0, vmax=1, interpolation='nearest')
    axes[0].set_title(f'Original Grayscale Image\n{grayscale_image.shape[0]}x{grayscale_image.shape[1]}', 
                     fontsize=12, fontweight='bold')
    axes[0].axis('off')
    
    axes[1].imshow(color_image, interpolation='nearest')
    axes[1].set_title(f'Quantum-Colorized Image ({mode} mode)\n{color_image.shape[0]}x{color_image.shape[1]}', 
                     fontsize=12, fontweight='bold')
    axes[1].axis('off')
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'quantum_colorization_enhanced_results.png')
    plt.savefig(output_path, dpi=200, bbox_inches='tight')
    print(f"\nVisualization saved to: {output_path}")
    plt.close()
    
    grayscale_path = os.path.join(output_dir, 'grayscale_input_enhanced.png')
    color_path = os.path.join(output_dir, 'quantum_colorized_output_enhanced.png')
    
    Image.fromarray((grayscale_image * 255).astype(np.uint8), mode='L').save(grayscale_path)
    
    Image.fromarray(color_image, mode='RGB').save(color_path)
    
    upscaled_path = os.path.join(output_dir, 'quantum_colorized_output_enhanced_upscaled.png')
    upscale_factor = max(1, 512 // max(color_image.shape[0], color_image.shape[1]))
    upscaled_size = (color_image.shape[1] * upscale_factor, color_image.shape[0] * upscale_factor)
    Image.fromarray(color_image, mode='RGB').resize(upscaled_size, Image.Resampling.NEAREST).save(upscaled_path)
    
    print(f"Grayscale image saved to: {grayscale_path}")
    print(f"Colorized image saved to: {color_path}")
    print(f"Upscaled colorized image saved to: {upscaled_path}")


def main():
    """
    Main function to demonstrate enhanced quantum colorization.
    """
    parser = argparse.ArgumentParser(description='Enhanced Quantum Image Colorization')
    parser.add_argument('--size', type=int, default=32, 
                       help='Image size (default: 32 for 32x32)')
    parser.add_argument('--colors', type=int, default=8, choices=[4, 8, 16],
                       help='Number of colors in palette (default: 8)')
    parser.add_argument('--shots', type=int, default=1000,
                       help='Measurement shots per pixel (default: 1000)')
    parser.add_argument('--mode', type=str, default='soft', choices=['hard', 'soft'],
                       help='Blending mode: hard (most probable) or soft (probability-weighted)')
    parser.add_argument('--input', type=str, default=None,
                       help='Input image path (default: use sample image)')
    
    args = parser.parse_args()
    
    print("="*60)
    print("Enhanced Quantum Pseudo-Colorization Demo")
    print("="*60)
    print("\nThis enhanced version produces clearer, more vibrant images with:")
    print(f"  - {args.colors}-color palette for richer colors")
    print(f"  - {args.mode.capitalize()} blending mode for {'smooth' if args.mode == 'soft' else 'discrete'} results")
    print(f"  - {args.size}x{args.size} image size")
    print(f"  - {args.shots} measurement shots per pixel\n")
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    if args.input:
        input_image = args.input
    else:
        input_image = os.path.join(project_root, 'images/input/sample_grayscale.jpg')
    
    output_dir = os.path.join(project_root, 'images/output')
    
    num_color_qubits = int(np.log2(args.colors))
    palette = generate_color_palette(args.colors)
    
    grayscale_image = load_and_preprocess_image(input_image, target_size=(args.size, args.size))
    
    visualize_quantum_circuit_example(output_dir, num_color_qubits)
    
    color_image = colorize_image(grayscale_image, args.shots, num_color_qubits, args.mode, palette)
    
    visualize_results(grayscale_image, color_image, output_dir, args.mode)
    
    print(f"\n{'='*60}")
    print("Enhanced Quantum Colorization Demo Complete!")
    print(f"{'='*60}")
    print("\nKey Improvements:")
    print(f"1. {args.colors}-color palette provides richer color variety")
    print(f"2. {args.mode.capitalize()} blending creates {'smoother, clearer' if args.mode == 'soft' else 'more distinct'} colors")
    print(f"3. {args.size}x{args.size} image size for better detail")
    print(f"4. Optimized performance with simulator reuse")
    print("\nTry different settings:")
    print("  python quantum_colorization_enhanced.py --size 64 --colors 16 --mode soft")
    print("  python quantum_colorization_enhanced.py --size 32 --colors 8 --shots 2000")


if __name__ == '__main__':
    main()
