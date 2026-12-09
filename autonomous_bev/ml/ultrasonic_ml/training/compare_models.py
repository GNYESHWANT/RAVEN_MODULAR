import argparse
import io
import json
from pathlib import Path
from time import perf_counter

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import GroupShuffleSplit
from sklearn.tree import DecisionTreeClassifier

from ..inference.preprocessing import CLASSES, DISTANCES, FLAGS, features

BLOCKED = ('FRONT_BLOCKED', 'PASSAGE_NOT_TRAVERSABLE')


def load_dataset(path: Path):
    df = pd.read_csv(path, dtype={name: str for name in ('configuration_id', 'session_id', 'scenario_id', 'label', 'data_origin')})
    for name in ('configuration_id', 'session_id', 'scenario_id', 'label', 'data_origin'):
        if df[name].isna().any() or df[name].str.strip().eq('').any():
            raise ValueError(f'missing values in {name}')
    if df.configuration_id.nunique() != 1 or set(df.label) != set(CLASSES):
        raise ValueError('use one installation configuration and all seven classes')
    if df.data_origin.nunique() != 1 or df.data_origin.iloc[0] not in ('real', 'synthetic'):
        raise ValueError('dataset must declare one valid data origin')
    stamp = df.timestamp_ns.to_numpy(dtype='int64')
    if np.any(stamp <= 0) or df.duplicated(['session_id', 'timestamp_ns']).any():
        raise ValueError('timestamps must be positive and unique within recording session')
    if df.groupby('session_id').scenario_id.nunique().max() != 1:
        raise ValueError('record each physical scenario in a separate session')
    if np.any((df.label != 'UNKNOWN') & ~df[list(FLAGS)].eq(1).all(axis=1)):
        raise ValueError('incomplete sweeps must be labelled UNKNOWN')
    return df, features(df[list(DISTANCES)], df[list(FLAGS)])


def split(df: pd.DataFrame, seed: int):
    # Group by physical scenario; session integrity is checked by load_dataset.
    groups = df.scenario_id
    if groups.nunique() < 5:
        raise ValueError('at least five distinct physical scenario groups required')
    for train_val, test in GroupShuffleSplit(n_splits=40, test_size=.2, random_state=seed).split(df, groups=groups):
        for tr, va in GroupShuffleSplit(n_splits=15, test_size=.25, random_state=seed).split(train_val, groups=groups.iloc[train_val]):
            partitions = train_val[tr], train_val[va], test
            if all(set(df.label.iloc[idx]) == set(CLASSES) for idx in partitions):
                return partitions
    raise ValueError('could not cover all classes in each split; collect more independent scenarios')


def metric_report(y, predictions) -> dict:
    blocked = np.isin(y, BLOCKED)
    risky = np.asarray(y) != 'CLEAR_PATH'
    clear = predictions == 'CLEAR_PATH'
    return {'classification': classification_report(y, predictions, labels=CLASSES, output_dict=True, zero_division=0),
            'class_order': CLASSES, 'confusion_matrix': confusion_matrix(y, predictions, labels=CLASSES).tolist(),
            'false_clear_rate': float(clear[risky].mean()) if risky.any() else None,
            'blocked_false_clear_rate': float(clear[blocked].mean()) if blocked.any() else None,
            'blocked_detection_recall': float(np.isin(predictions[blocked], BLOCKED).mean()) if blocked.any() else None}


def score(model, x, y, threshold: float) -> dict:
    from ..inference.predict import predict
    probabilities = model.predict_proba(x)
    predictions = model.classes_[probabilities.argmax(axis=1)].astype(object)
    predictions[(probabilities.max(axis=1) < threshold) | ~x[:, 8:].all(axis=1)] = 'UNKNOWN'
    durations = []
    for row in x[:100]:
        start = perf_counter()
        predict(model, np.rint(row[:8]*1000), row[8:].astype(bool), threshold)
        durations.append((perf_counter() - start)*1000)
    serialized = io.BytesIO()
    joblib.dump(model, serialized, compress=3)
    return {**metric_report(y, predictions), 'median_inference_ms': float(np.median(durations)),
            'serialized_model_bytes': serialized.tell()}


def run(dataset: Path, output: Path, seed: int, threshold: float, only: str | None = None) -> dict:
    df, x = load_dataset(dataset)
    y = df.label.to_numpy()
    train, val, test = split(df, seed)
    models = {'random_forest': RandomForestClassifier(n_estimators=100, max_depth=12, random_state=seed),
              'decision_tree': DecisionTreeClassifier(max_depth=8, random_state=seed),
              'extra_trees': ExtraTreesClassifier(n_estimators=100, max_depth=12, random_state=seed)}
    if only:
        models = {only: models[only]}
    validation = {}
    for name, model in models.items():
        model.fit(x[train], y[train])
        validation[name] = score(model, x[val], y[val], threshold)
    def rank(name):
        item = validation[name]
        return (item['blocked_false_clear_rate'], item['false_clear_rate'], -item['blocked_detection_recall'],
                -item['classification']['macro avg']['f1-score'], item['median_inference_ms'], item['serialized_model_bytes'])
    best = min(models, key=rank)
    report = {'selected': best, 'seed': seed, 'threshold': threshold, 'data_origin': df.data_origin.iloc[0],
              'scenario_groups': {k: sorted(set(df.scenario_id.iloc[v])) for k, v in zip(('train', 'validation', 'test'), (train, val, test))},
              'validation': validation, 'test': score(models[best], x[test], y[test], threshold)}
    output.mkdir(parents=True, exist_ok=True)
    joblib.dump({'schema': 1, 'sklearn_version': sklearn.__version__, 'model': models[best], 'configuration_id': df.configuration_id.iloc[0],
                 'data_origin': report['data_origin'], 'threshold': threshold}, output/'ultrasonic.joblib', compress=3)
    (output/'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


def main(only: str | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('dataset', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--threshold', type=float, default=.8)
    args = parser.parse_args()
    if not 0 < args.threshold <= 1:
        parser.error('threshold must be in (0, 1]')
    report = run(args.dataset, args.output, args.seed, args.threshold, only)
    print(f"Selected {report['selected']} ({report['data_origin']}); report: {args.output / 'report.json'}")


if __name__ == '__main__':
    main()
