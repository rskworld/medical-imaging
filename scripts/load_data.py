"""
Medical Imaging Dataset - Data Loader
======================================

Project: Medical Imaging Dataset
Website: https://rskworld.in
Contact: help@rskworld.in, support@rskworld.in
Phone: +91 93305 39277
Founder: Molla Samser
Designer & Tester: Rima Khatun

This module provides functionality to load medical imaging data including
X-rays, CT scans, and MRI images with their diagnostic labels.
"""

import numpy as np
from PIL import Image
import json
from pathlib import Path
try:
    import pydicom
    DICOM_AVAILABLE = True
except ImportError:
    DICOM_AVAILABLE = False
    print("Warning: pydicom not available. DICOM files cannot be loaded.")


DICOM_EXTENSIONS = {'.dcm', '.dicom'}
FORMAT_EXTENSIONS = {
    'png': {'.png'},
    'jpg': {'.jpg', '.jpeg'},
    'jpeg': {'.jpg', '.jpeg'},
    'dcm': DICOM_EXTENSIONS,
    'dicom': DICOM_EXTENSIONS,
}
IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg'} | DICOM_EXTENSIONS


class MedicalImagingDataset:
    """
    Class to load and manage medical imaging dataset.
    
    Attributes:
        data_path (str): Path to the dataset directory
        xray_path (str): Path to X-ray images
        ct_path (str): Path to CT scan images
        mri_path (str): Path to MRI images
    """
    
    def __init__(self, data_path='./data'):
        """
        Initialize the MedicalImagingDataset.
        
        Args:
            data_path (str): Root path to the dataset directory
        """
        self.data_path = Path(data_path)
        self.xray_path = self.data_path / 'xray'
        self.ct_path = self.data_path / 'ct_scan'
        self.mri_path = self.data_path / 'mri'
        
    def load_xray_images(self, image_format=None):
        """Return X-ray images and labels; optionally filter by PNG, JPG, or DICOM."""
        return self._load_images(self.xray_path, image_format)

    def load_ct_images(self, image_format=None):
        """Return CT images and labels; optionally filter by PNG, JPG, or DICOM."""
        return self._load_images(self.ct_path, image_format)

    def load_mri_images(self, image_format=None):
        """Return MRI images and labels; optionally filter by PNG, JPG, or DICOM."""
        return self._load_images(self.mri_path, image_format)

    def _load_images(self, modality_path, image_format):
        if image_format is None:
            extensions = IMAGE_EXTENSIONS
        else:
            image_format = image_format.lower().lstrip('.')
            if image_format not in FORMAT_EXTENSIONS:
                raise ValueError(f"Unsupported image format: {image_format}")
            extensions = FORMAT_EXTENSIONS[image_format]

        images_dir = modality_path / 'images'
        labels_dir = modality_path / 'labels'
        images, labels = [], []

        if not images_dir.is_dir():
            print(f"Warning: Images directory not found at {images_dir}")
            return images, labels

        for image_file in sorted(images_dir.iterdir()):
            suffix = image_file.suffix.lower()
            if not image_file.is_file() or suffix not in extensions:
                continue
            if suffix in DICOM_EXTENSIONS:
                image = self._load_dicom(image_file, first_frame=modality_path == self.xray_path)
            else:
                image = self._load_image(image_file)
            if image is None:
                continue

            label = None
            label_file = labels_dir / f"{image_file.stem}.json"
            if label_file.is_file():
                try:
                    with label_file.open(encoding='utf-8') as f:
                        label = json.load(f)
                except (ValueError, OSError) as e:
                    print(f"Warning: Could not load label file {label_file}: {e}")
            images.append(image)
            labels.append(label)

        return images, labels
    
    def _load_image(self, image_path):
        """
        Load a standard image file (PNG, JPG).
        
        Args:
            image_path (Path): Path to the image file
            
        Returns:
            numpy.ndarray: Image array or None if loading fails
        """
        try:
            with Image.open(image_path) as image:
                return np.array(image)
        except Exception as e:
            print(f"Error loading image {image_path}: {e}")
            return None
    
    def _load_dicom(self, dicom_path, first_frame=False):
        """
        Load a DICOM file.
        
        Args:
            dicom_path (Path): Path to the DICOM file
            first_frame (bool): Return only the first frame of a multi-frame image
            
        Returns:
            numpy.ndarray: Image array or None if loading fails
        """
        if not DICOM_AVAILABLE:
            print("pydicom is not available. Cannot load DICOM files.")
            return None
        
        try:
            dicom_data = pydicom.dcmread(str(dicom_path))
            image = dicom_data.pixel_array
            if first_frame and int(dicom_data.get('NumberOfFrames') or 1) > 1:
                image = image[0]
            if dicom_data.get('PhotometricInterpretation') == 'MONOCHROME1':
                image = image.min() + (image.max() - image)
            return image
        except Exception as e:
            print(f"Error loading DICOM file {dicom_path}: {e}")
            return None
    
    def get_dataset_info(self):
        """
        Get information about the dataset.
        
        Returns:
            dict: Dictionary containing dataset statistics
        """
        info = {
            'xray_count': 0,
            'ct_count': 0,
            'mri_count': 0,
            'total_images': 0
        }
        
        for key, modality_path in [('xray_count', self.xray_path),
                                   ('ct_count', self.ct_path),
                                   ('mri_count', self.mri_path)]:
            images_dir = modality_path / 'images'
            if images_dir.is_dir():
                info[key] = sum(f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
                                for f in images_dir.iterdir())
        
        info['total_images'] = info['xray_count'] + info['ct_count'] + info['mri_count']
        
        return info


if __name__ == '__main__':
    # Example usage
    dataset = MedicalImagingDataset(data_path='./data')
    
    # Get dataset information
    info = dataset.get_dataset_info()
    print("Dataset Information:")
    print(f"X-ray images: {info['xray_count']}")
    print(f"CT scan images: {info['ct_count']}")
    print(f"MRI images: {info['mri_count']}")
    print(f"Total images: {info['total_images']}")
    
    # Load images
    xray_images, xray_labels = dataset.load_xray_images()
    ct_images, ct_labels = dataset.load_ct_images()
    mri_images, mri_labels = dataset.load_mri_images()
    
    print(f"\nLoaded {len(xray_images)} X-ray images")
    print(f"Loaded {len(ct_images)} CT scan images")
    print(f"Loaded {len(mri_images)} MRI images")
