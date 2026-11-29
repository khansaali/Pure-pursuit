# Pure-pursuit
Pure pursuit with speed ranging from 4 to 6
cd ~/f1tenth_gym_ros
docker compose up

Open http://localhost:8080/vnc.html in your browser and click Connect.
In a second terminal, enter the container and launch the sim:
bash
docker ps                                   # find the container name
docker exec -it <container_name> /bin/bash
docker exec -it f1tenth_gym_ros-sim-1 /bin/bash (to enter in the container)
source /opt/ros/foxy/setup.bash
source install/local_setup.bash
ros2 launch f1tenth_gym_ros gym_bridge_launch.py

run metrics and pure pursuit node in diff terminals in container
ros2 run ftg_racer metrics_node --ros-args -p label:=pp_profile_alat5_4laps -p track:=levine
ros2 run ftg_racer pure_pursuit --ros-args -p use_profile:=true -p speed:=6.0 -p a_lat:=5.0

colcon build --packages-select ftg_racer
source install/local_setup.bash
ros2 run ftg_racer pure_pursuit --ros-args -p speed:=3.0

ros2 run ftg_racer metrics_node --ros-args -p label:=final_5.5_4laps -p track:=levine
ros2 run ftg_racer pure_pursuit --ros-args -p speed:=5.5
