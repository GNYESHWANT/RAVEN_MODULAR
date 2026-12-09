import argparse
from pathlib import Path
import cv2
import numpy as np


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('images', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--columns', type=int, required=True)
    p.add_argument('--rows', type=int, required=True)
    p.add_argument('--square-metres', type=float, required=True)
    a = p.parse_args()
    if min(a.columns, a.rows) < 3 or not np.isfinite(a.square_metres) or a.square_metres <= 0:
        p.error('invalid checkerboard dimensions')
    grid = np.zeros((a.rows*a.columns, 3), np.float32)
    grid[:, :2] = np.mgrid[:a.columns, :a.rows].T.reshape(-1, 2) * a.square_metres
    points, size = [], None
    for path in sorted(a.images.glob('*.jpg')):
        gray = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if gray is None:
            continue
        current = gray.shape[::-1]
        if size is not None and current != size:
            p.error('mixed image resolutions')
        size = current
        found, corners = cv2.findChessboardCornersSB(gray, (a.columns, a.rows))
        if found:
            points.append(corners)
    if len(points) < 10:
        p.error('at least ten successful detections required')
    error, matrix, distortion, _, _ = cv2.calibrateCamera([grid]*len(points), points, size, None, None)
    np.savez(a.output, matrix=matrix, distortion=distortion, size=size)
    print(f'{len(points)} views; reprojection RMS {error:.3f} px')


if __name__ == '__main__':
    main()
