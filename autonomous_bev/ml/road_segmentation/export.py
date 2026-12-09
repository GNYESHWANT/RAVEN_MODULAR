import argparse
import torch
from .model import RoadNet


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('checkpoint')
    p.add_argument('output')
    args = p.parse_args()
    model = RoadNet().eval()
    model.load_state_dict(torch.load(args.checkpoint, map_location='cpu', weights_only=True))
    probe = torch.rand(1, 3, 192, 320)
    with torch.inference_mode():
        torch.jit.script(model).save(args.output)
        torch.testing.assert_close(torch.jit.load(args.output)(probe), model(probe))


if __name__ == '__main__':
    main()
