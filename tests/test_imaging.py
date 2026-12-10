from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from pydicom.dataset import FileDataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian, SecondaryCaptureImageStorage, generate_uid

from scripts import (
    MedicalImagingDataset,
    apply_window_level,
    batch_preprocess,
    compare_preprocessing,
    preprocess_image,
    visualize_batch,
)


class DatasetTests(TestCase):
    def test_loading_formats_and_matching_labels_for_each_modality(self):
        pixels = np.arange(12, dtype=np.uint8).reshape(3, 4)
        with TemporaryDirectory() as directory:
            dataset = MedicalImagingDataset(directory)
            for modality, load in [('xray', dataset.load_xray_images),
                                   ('ct_scan', dataset.load_ct_images),
                                   ('mri', dataset.load_mri_images)]:
                with self.subTest(modality=modality):
                    images = Path(directory, modality, 'images')
                    labels = images.with_name('labels')
                    images.mkdir(parents=True)
                    labels.mkdir()
                    Image.fromarray(pixels).save(images / 'a.PNG')
                    Image.fromarray(pixels).save(images / 'b.jpeg')
                    (labels / 'a.json').write_text('{"diagnosis": "Sample"}')
                    (labels / 'c.json').write_text('not JSON')
                    self._save_dicom(images / 'c.dcm', pixels)

                    all_images, all_labels = load()
                    self.assertEqual(len(all_images), 3)
                    self.assertEqual(all_labels, [{'diagnosis': 'Sample'}, None, None])
                    self.assertEqual(load('png')[1], [{'diagnosis': 'Sample'}])
                    self.assertEqual(load('JPG')[1], [None])
                    dicom_images, dicom_labels = load('DICOM')
                    self.assertEqual(dicom_labels, [None])
                    np.testing.assert_array_equal(dicom_images[0], pixels)
            self.assertEqual(dataset.get_dataset_info()['total_images'], 9)

    @patch('scripts.visualize.plt.show')
    def test_multiframe_xray_loads_first_frame_for_visualization(self, show):
        first = np.arange(20, dtype=np.uint8).reshape(4, 5)
        frames = np.stack([first, first + 20])
        with TemporaryDirectory() as directory:
            for modality in ('xray', 'ct_scan'):
                image_dir = Path(directory, modality, 'images')
                image_dir.mkdir(parents=True)
                self._save_dicom(image_dir / 'multi.dcm', frames)

            dataset = MedicalImagingDataset(directory)
            xray_images, labels = dataset.load_xray_images('DICOM')
            np.testing.assert_array_equal(xray_images[0], first)
            np.testing.assert_array_equal(dataset.load_ct_images('DICOM')[0][0], frames)
            try:
                visualize_batch(xray_images, labels)
                show.assert_called_once()
            finally:
                plt.close('all')

    def test_monochrome1_inverts_pixel_order_and_preserves_dtype(self):
        pixels = np.array([[-32768, -50], [0, 32767]], dtype=np.int16)
        with TemporaryDirectory() as directory:
            image_dir = Path(directory, 'xray', 'images')
            image_dir.mkdir(parents=True)
            self._save_dicom(image_dir / 'inverted.dcm', pixels, 'MONOCHROME1')
            images, _ = MedicalImagingDataset(directory).load_xray_images('DICOM')
            self.assertEqual(images[0].dtype, pixels.dtype)
            np.testing.assert_array_equal(images[0], [[32767, 49], [-1, -32768]])

    @staticmethod
    def _save_dicom(path, pixels, photometric='MONOCHROME2'):
        meta = FileMetaDataset()
        meta.MediaStorageSOPClassUID = SecondaryCaptureImageStorage
        meta.MediaStorageSOPInstanceUID = generate_uid()
        meta.TransferSyntaxUID = ExplicitVRLittleEndian
        dataset = FileDataset(str(path), {}, file_meta=meta, preamble=b'\0' * 128)
        dataset.Rows, dataset.Columns = pixels.shape[-2:]
        if pixels.ndim == 3:
            dataset.NumberOfFrames = pixels.shape[0]
        dataset.SamplesPerPixel = 1
        dataset.PhotometricInterpretation = photometric
        dataset.BitsAllocated = dataset.BitsStored = pixels.dtype.itemsize * 8
        dataset.HighBit = dataset.BitsStored - 1
        dataset.PixelRepresentation = int(pixels.dtype.kind == 'i')
        dataset.PixelData = pixels.tobytes()
        dataset.save_as(str(path))


class PreprocessingTests(TestCase):
    def test_batch_accepts_paths_and_rgb_arrays(self):
        rgb = np.arange(12 * 12 * 3, dtype=np.uint8).reshape(12, 12, 3)
        with TemporaryDirectory() as directory:
            path = Path(directory, 'sample.png')
            Image.fromarray(rgb).save(path)
            for modality in ('xray', 'ct_scan', 'mri'):
                with self.subTest(modality=modality):
                    path_result, array_result = batch_preprocess([path, rgb], modality)
                    np.testing.assert_array_equal(path_result, preprocess_image(path, modality))
                    self.assertEqual(array_result.shape, rgb.shape[:2])
                    self.assertGreaterEqual(array_result.min(), 0)
                    self.assertLessEqual(array_result.max(), 1)

    def test_window_level_handles_uint8_and_narrow_windows(self):
        np.testing.assert_array_equal(
            apply_window_level(np.array([0, 50, 250, 255], dtype=np.uint8)),
            [95, 127, 255, 255],
        )
        np.testing.assert_array_equal(
            apply_window_level(np.array([49, 50, 51]), window=1),
            [0, 127, 255],
        )
        with self.assertRaises(ValueError):
            apply_window_level(np.array([50]), window=0)


class VisualizationTests(TestCase):
    def tearDown(self):
        plt.close('all')

    @patch('scripts.visualize.plt.show')
    def test_batch_with_one_image_or_no_images(self, show):
        visualize_batch([])
        show.assert_not_called()
        visualize_batch([np.zeros((8, 8))])
        show.assert_called_once()
        axes = plt.gcf().axes
        self.assertEqual([len(ax.images) for ax in axes], [1, 0, 0])

    @patch('scripts.visualize.plt.show')
    @patch('scripts.preprocess.preprocess_image', return_value=np.zeros((8, 8)))
    def test_comparison_uses_modality_not_substrings_in_parent_path(self, preprocess, show):
        with TemporaryDirectory(prefix='project-') as directory:
            for modality in ('xray', 'mri', 'ct_scan'):
                path = Path(directory, modality, 'images', 'sample.png')
                path.parent.mkdir(parents=True)
                Image.fromarray(np.zeros((8, 8), dtype=np.uint8)).save(path)
                compare_preprocessing(path)
                preprocess.assert_called_with(path, image_type=modality)

    @patch('scripts.visualize.plt.show')
    @patch('scripts.preprocess.preprocess_image', return_value=np.zeros((8, 8)))
    def test_comparison_prefers_the_nearest_modality_folder(self, preprocess, show):
        with TemporaryDirectory() as directory:
            for ancestor, modality in [('mri', 'ct_scan'), ('ct_scan', 'mri'), ('mri', 'xray')]:
                with self.subTest(ancestor=ancestor, modality=modality):
                    path = Path(directory, ancestor, modality, 'images', 'sample.png')
                    path.parent.mkdir(parents=True)
                    Image.fromarray(np.zeros((8, 8), dtype=np.uint8)).save(path)
                    compare_preprocessing(path)
                    preprocess.assert_called_with(path, image_type=modality)
