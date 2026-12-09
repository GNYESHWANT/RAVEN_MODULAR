# Ultrasonic ML: collect, train and evaluate

Run commands from `autonomous_bev/`. Install `python -m pip install -r ml/ultrasonic_ml/requirements.txt`. Use the **same exact scikit-learn version** on the deployment computer. Only load trusted local joblib files, which can execute code. The Arduino does not run ML.

## Record and label

Source the ROS overlay, start the configured bridge, and capture one stationary or controlled, homogeneous scenario per session. The scenario ID must refer to the physical setup, not the class name; reuse that ID for repeated sessions in the same setup. Use independent locations/layouts for each class. Annotate from measured widths, clearances, physical obstructions and independent scene observations, not from model predictions. Document ground-truth thresholds and collect angled and curved approaches, both side clearances, different surfaces, invalid echoes and full sensor outages. Note that missing sweeps are absent from CSV; test outages independently through the watchdog.

```bash
python -m ml.ultrasonic_ml.data_collection.record_dataset ml/ultrasonic_ml/datasets/raw/run01.csv \
  --session run01 --scenario courtyard_wall_layout_a --configuration car_mount_v1
python -m ml.ultrasonic_ml.data_collection.label_dataset ml/ultrasonic_ml/datasets/raw/run01.csv \
  ml/ultrasonic_ml/datasets/labelled/run01.csv --label LEFT_CLEARANCE_LOW
```

Combine labelled CSVs with one header (e.g. `pandas.concat`) for a single installation ID and origin. Use `visualize_data recording.csv plot.png` via `python -m ml.ultrasonic_ml.data_collection.visualize_data` to inspect echoes. Labels are `CLEAR_PATH`, `NARROW_PASSAGE`, `LEFT_CLEARANCE_LOW`, `RIGHT_CLEARANCE_LOW`, `FRONT_BLOCKED`, `PASSAGE_NOT_TRAVERSABLE`, `UNKNOWN`. Incomplete sweeps are always labelled `UNKNOWN` in this runtime profile.

## Train and compare

```bash
python -m ml.ultrasonic_ml.training.compare_models labelled.csv ml/ultrasonic_ml/models --seed 42 --threshold .8
python -m ml.ultrasonic_ml.training.evaluate ml/ultrasonic_ml/models/report.json --plot confusion.png
python -m ml.ultrasonic_ml.training.export_model ml/ultrasonic_ml/models/ultrasonic.joblib deploy.joblib \
  --configuration-id car_mount_v1
```

Use `training.train_random_forest` or `training.train_decision_tree` in place of `training.compare_models` for a single-model run. The grouped splitter keeps repeated physical setups together and requires all seven labels in each partition. Freeze the generated group IDs and hold out new sites before making deployment claims. Selection prioritizes blocked false-clears, overall false-clears, blocked recall and macro F1 on validation; latency and compressed serialized size are tie-breakers. Size is a storage proxy, not RAM usage. Test scores measure the confidence-gated classifier **before** temporal filtering and the runtime swept-path gate. Check the confusion matrix and per-class precision/recall alongside those rates. Low false-clear rate alone can be achieved by abstaining often.

For a plumbing check only, run `python -m ml.ultrasonic_ml.data_collection.synthetic /tmp/fixture.csv`, then compare on that file. Fixture artifacts are rejected by default; the deployment export command rejects synthetic artifacts. No real measurements are bundled and no field performance has been established.
