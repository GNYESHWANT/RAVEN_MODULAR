# Road segmentation

Run from the workspace root. Dataset: `images/<id>.jpg`, `annotations/<id>.png` (single-channel uint8 class IDs 0–6), and `train.txt`, `val.txt`, `test.txt` (one ID per line). IDs map in order to road, grass, footpath, curb, building, boundary, other. Split by route/session before assigning IDs to prevent back-to-back video leakage. A compact PyTorch encoder/decoder uses cross-entropy, horizontal flips for training, and best-validation-IoU checkpoint selection. Scores report mean IoU and per-class `[IoU, precision, recall]`; undefined class metrics are null.

```bash
python -m ml.road_segmentation.train ml/datasets ml/checkpoints/road.pth --epochs 10
python -m ml.road_segmentation.evaluate ml/datasets ml/checkpoints/road.pth
python -m ml.road_segmentation.export ml/checkpoints/road.pth ml/checkpoints/road.pt
python -m ml.road_segmentation.inference ml/checkpoints/road.pt example.jpg overlay.jpg
```

Train with `--device cuda` only if the host has compatible PyTorch/CUDA. Deployment uses CPU TorchScript and expects RGB float tensors scaled to 0–1 at 320×192. Use trusted checkpoints. `tests/test_ml.py` performs a synthetic training step, metric computation, rejection of an invalid mask and export round trip. For field validation, evaluate on held-out unmarked roads, lighting and weather and report misses around obstacles separately. No training or accuracy results from real data are available.
