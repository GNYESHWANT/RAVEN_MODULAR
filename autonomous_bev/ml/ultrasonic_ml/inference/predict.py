from pathlib import Path

import joblib
import sklearn
from .confidence import acceptable
from .preprocessing import CLASSES, features


def load_artifact(path: str | Path, configuration: str, allow_synthetic: bool = False) -> dict:
    # Only load operator-approved local artifacts: pickle/joblib can execute code.
    artifact = joblib.load(path)
    model = artifact.get('model')
    if (artifact.get('schema') != 1 or artifact.get('configuration_id') != configuration
            or artifact.get('sklearn_version') != sklearn.__version__
            or artifact.get('data_origin') not in ({'real', 'synthetic'} if allow_synthetic else {'real'})
            or getattr(model, 'n_features_in_', None) != 16
            or set(getattr(model, 'classes_', ())) != set(CLASSES)):
        raise ValueError('incompatible model, version, installation or data origin')
    return artifact


def predict(model, distance, valid, threshold: float) -> tuple[str, float]:
    x = features(distance, valid)
    if x.shape != (16,) or not all(valid):
        return 'UNKNOWN', 0.
    probability = model.predict_proba(x.reshape(1, -1))[0]
    index = int(probability.argmax())
    confidence = float(probability[index])
    return (str(model.classes_[index]), confidence) if acceptable(confidence, threshold) else ('UNKNOWN', 0.)
