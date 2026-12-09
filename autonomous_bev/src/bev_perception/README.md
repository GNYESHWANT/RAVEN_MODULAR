# bev_perception

Front camera segmentation using a user-supplied TorchScript checkpoint.

See the [workspace guide](../../README.md) for setup and mode restrictions.

`perception.launch.py model:=/absolute/road.pt` expects the [offline workflow](../../ml/road_segmentation)'s TorchScript format. `/perception/road_classes` is a `mono8` label image. Labels are not occupancy measurements and must not be used as safety clearance.
