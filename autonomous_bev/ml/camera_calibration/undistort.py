import argparse
import cv2
import numpy as np


def main() -> None:
    p = argparse.ArgumentParser()
    for name in ('calibration', 'input', 'output'):
        p.add_argument(name)
    a = p.parse_args()
    image = cv2.imread(a.input)
    with np.load(a.calibration) as c:
        if image is None or image.shape[:2][::-1] != tuple(c['size']):
            p.error('unreadable image or resolution mismatch')
        out = cv2.undistort(image, c['matrix'], c['distortion'])
    if not cv2.imwrite(a.output, out):
        raise OSError('failed to write corrected image')


if __name__ == '__main__':
    main()
