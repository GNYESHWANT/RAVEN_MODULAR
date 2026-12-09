import argparse
import time
import cv2
import torch
from .dataset import preprocess


def main() -> None:
    p = argparse.ArgumentParser()
    for name in ('model', 'image', 'output'):
        p.add_argument(name)
    args = p.parse_args()
    image = cv2.imread(args.image)
    if image is None:
        p.error('cannot read input image')
    model = torch.jit.load(args.model, map_location='cpu').eval()
    x = preprocess(image)[None]
    with torch.inference_mode():
        model(x)
        start = time.perf_counter()
        mask = model(x).argmax(1)[0].byte().numpy()
        print(f'CPU forward and argmax: {(time.perf_counter()-start)*1000:.1f} ms')
    mask = cv2.resize(mask, (image.shape[1], image.shape[0]), interpolation=cv2.INTER_NEAREST)
    overlay = image.copy()
    overlay[mask == 0] = (0, 255, 0)
    if not cv2.imwrite(args.output, cv2.addWeighted(image, .6, overlay, .4, 0)):
        raise OSError('failed to write overlay')


if __name__ == '__main__':
    main()
