from pathlib import Path
import tempfile
import unittest

try:
    import torch
    import cv2
    import numpy as np
except ImportError:
    torch = None


@unittest.skipIf(torch is None, 'install ML requirements to run PyTorch tests')
class MLTests(unittest.TestCase):
    def test_dataset_train_step_and_export(self):
        from ml.road_segmentation.dataset import RoadDataset
        from ml.road_segmentation.model import RoadNet
        from ml.road_segmentation.train import metrics
        from torch.utils.data import DataLoader
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'images').mkdir()
            (root / 'annotations').mkdir()
            (root / 'train.txt').write_text('sample\n')
            cv2.imwrite(str(root / 'images/sample.jpg'), np.zeros((12, 16, 3), np.uint8))
            mask = np.zeros((12, 16), np.uint8)
            mask[:, 8:] = 1
            cv2.imwrite(str(root / 'annotations/sample.png'), mask)
            loader = DataLoader(RoadDataset(root, 'train'))
            x, y = next(iter(loader))
            model = RoadNet()
            optimizer = torch.optim.SGD(model.parameters(), lr=.01)
            out = model(x)
            self.assertEqual(tuple(out.shape), (1, 7, 192, 320))
            loss = torch.nn.functional.cross_entropy(out, y)
            self.assertTrue(torch.isfinite(loss))
            loss.backward()
            optimizer.step()
            self.assertIn('mean_iou', metrics(model, loader, 'cpu'))
            path = str(root / 'model.pt')
            torch.jit.script(model).save(path)
            torch.testing.assert_close(torch.jit.load(path)(x), model(x))
            mask[0, 0] = 7
            cv2.imwrite(str(root / 'annotations/sample.png'), mask)
            with self.assertRaises(ValueError):
                loader.dataset[0]
