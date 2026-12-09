"""Render stored held-out metrics without touching training data."""
import argparse
import json
from pathlib import Path


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument('report', type=Path)
    p.add_argument('--plot', type=Path)
    a = p.parse_args()
    report = json.loads(a.report.read_text())
    print(json.dumps({'data_origin': report['data_origin'], **report['test']}, indent=2))
    if a.plot:
        import matplotlib.pyplot as plt
        import seaborn as sns
        test = report['test']
        fig, ax = plt.subplots(figsize=(10, 7))
        sns.heatmap(test['confusion_matrix'], annot=True, fmt='d', xticklabels=test['class_order'], yticklabels=test['class_order'], ax=ax)
        ax.set(xlabel='Predicted', ylabel='Ground truth', title=f"Held-out confusion matrix ({report['data_origin']})")
        fig.tight_layout()
        fig.savefig(a.plot)


if __name__ == '__main__':
    main()
