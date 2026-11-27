# yildiz_py

Ubuntu 22.04 ve ROS 2 Humble üzerinde `turtlesim` kullanarak `(3.0, 3.0)` konumundan başlayıp (`0°` yönünde) 5 köşeli yıldız çizen ROS 2 Python paketidir.

## Kurulum ve Derleme

source /opt/ros/humble/setup.bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws
colcon build --packages-select yildiz_py
source ~/ros2_ws/install/setup.bash

## Çalıştırma Komutları

1. Turtlesim düğümünü başlatın:
source /opt/ros/humble/setup.bash
ros2 run turtlesim turtlesim_node

2. Yıldız çizen düğümü çalıştırın (varsayılan `kenar` parametresi `4.0`'dır):
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 run yildiz_py yildiz_cizer --ros-args -p kenar:=4.0

## Ekran Görüntüsü

![Turtlesim Yıldız Çizimi](turtlesim_yildiz.jpeg)
