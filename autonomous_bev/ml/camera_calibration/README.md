# Camera calibration

For each camera capture diverse checkerboard views at a fixed focus and resolution. Example for nine-by-six inner corners and a measured 25 mm square:

```bash
python -m ml.camera_calibration.calibrate front_views calibration/front.npz --columns 9 --rows 6 --square-metres .025
python -m ml.camera_calibration.undistort calibration/front.npz test.jpg corrected.jpg
```

Inspect RMS and undistorted held-out images. NPZ files are for offline use; acquisition does not yet publish CameraInfo. Intrinsic calibration does not measure a baseline, synchronise frames, or establish camera-to-base extrinsics.
