"""
Medical Imaging Dataset - Example Usage
=========================================

Project: Medical Imaging Dataset
Website: https://rskworld.in
Contact: help@rskworld.in, support@rskworld.in
Phone: +91 93305 39277
Founder: Molla Samser
Designer & Tester: Rima Khatun

This script demonstrates how to use the Medical Imaging Dataset
for loading, preprocessing, and visualizing medical images.
"""

from scripts.load_data import MedicalImagingDataset
from scripts.preprocess import preprocess_image, batch_preprocess
from scripts.visualize import visualize_medical_image, plot_statistics


def main():
    """
    Main function demonstrating dataset usage.
    """
    print("=" * 60)
    print("Medical Imaging Dataset - Example Usage")
    print("=" * 60)
    print()
    
    # Initialize dataset
    print("1. Initializing Medical Imaging Dataset...")
    dataset = MedicalImagingDataset(data_path='./data')
    print("   [OK] Dataset initialized")
    print()
    
    # Get dataset information
    print("2. Getting dataset information...")
    info = dataset.get_dataset_info()
    print(f"   X-ray images: {info['xray_count']}")
    print(f"   CT scan images: {info['ct_count']}")
    print(f"   MRI images: {info['mri_count']}")
    print(f"   Total images: {info['total_images']}")
    print()
    
    # Load images
    print("3. Loading images...")
    xray_images, xray_labels = dataset.load_xray_images()
    ct_images, ct_labels = dataset.load_ct_images()
    mri_images, mri_labels = dataset.load_mri_images()
    
    print(f"   [OK] Loaded {len(xray_images)} X-ray images")
    print(f"   [OK] Loaded {len(ct_images)} CT scan images")
    print(f"   [OK] Loaded {len(mri_images)} MRI images")
    print()
    
    # Preprocessing example
    print("4. Preprocessing example...")
    print("   To preprocess an image, use:")
    print("   processed = preprocess_image('path/to/image.png', image_type='xray')")
    print()
    
    # Visualization example
    print("5. Visualization example...")
    print("   To visualize an image, use:")
    print("   visualize_medical_image('path/to/image.png', 'path/to/label.json')")
    print()
    
    # Plot statistics
    print("6. Plotting dataset statistics...")
    try:
        plot_statistics(info)
        print("   [OK] Statistics plot displayed")
    except Exception as e:
        print(f"   [WARNING] Could not display plot: {e}")
    print()
    
    print("=" * 60)
    print("Example usage completed!")
    print("=" * 60)
    print()
    print("For more information, visit: https://rskworld.in")
    print("Contact: help@rskworld.in")


if __name__ == '__main__':
    main()

