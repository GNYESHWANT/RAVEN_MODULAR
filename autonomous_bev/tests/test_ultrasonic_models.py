from math import pi
from pathlib import Path
import tempfile
import unittest

try:
    import sklearn
    import pandas
except ImportError:
    sklearn = None


@unittest.skipIf(sklearn is None, 'install ml/ultrasonic_ml/requirements.txt')
class UltrasonicModelTests(unittest.TestCase):
    def test_synthetic_grouped_comparison_and_deployment_guard(self):
        from ml.ultrasonic_ml.data_collection.synthetic import generate
        from ml.ultrasonic_ml.inference.predict import load_artifact, predict
        from ml.ultrasonic_ml.training.compare_models import run
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            fixture = path/'fixture.csv'
            generate(fixture)
            report = run(fixture, path, 42, .8)
            self.assertEqual(set(report['validation']), {'random_forest', 'decision_tree', 'extra_trees'})
            groups = list(map(set, report['scenario_groups'].values()))
            self.assertEqual(len(set.union(*groups)), sum(map(len, groups)))
            self.assertEqual(len(report['test']['confusion_matrix']), 7)
            with self.assertRaises(ValueError):
                load_artifact(path/'ultrasonic.joblib', 'synthetic_fixture_v1')
            model = load_artifact(path/'ultrasonic.joblib', 'synthetic_fixture_v1', True)['model']
            self.assertEqual(predict(model, [0]+[800]*7, [False]+[True]*7, .8), ('UNKNOWN', 0.))
            with self.assertRaises(ValueError):
                predict(model, [0]*8, [True]*8, .8)

    def test_geometry_and_consensus(self):
        from ml.ultrasonic_ml.inference.confidence import Consensus, acceptable
        from ml.ultrasonic_ml.inference.geometry import local_clearance
        d, v = [100]*8, [True]*8
        mounts = {'left': {'x_m': 0., 'y_m': .7, 'yaw_rad': pi/2, 'fov_rad': .3},
                  'right': {'x_m': 0., 'y_m': -.7, 'yaw_rad': -pi/2, 'fov_rad': .3}}
        self.assertEqual(local_clearance(d, v, None, .2), ('uncalibrated', None))
        self.assertEqual(local_clearance(d, v, mounts, .2)[0], 'observed_side_clearance_low')
        self.assertEqual(local_clearance([800]*8, v, mounts, .2)[0], 'local_margin_observed_only')
        self.assertFalse(acceptable(.6, .8))
        policy = Consensus(2)
        self.assertEqual(policy.update('NARROW_PASSAGE'), 'UNKNOWN')
        self.assertEqual(policy.update('NARROW_PASSAGE'), 'NARROW_PASSAGE')
        self.assertEqual(policy.update('UNKNOWN'), 'UNKNOWN')
