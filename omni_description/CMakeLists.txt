cmake_minimum_required(VERSION 3.8)
project(omni_description)

find_package(ament_cmake REQUIRED)

# Install package.xml - REQUIRED for ROS 2 to find your package
install(
  FILES package.xml
  DESTINATION share/${PROJECT_NAME}
)

install(
  DIRECTORY
    urdf
    meshes
    launch
    config
    worlds
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
