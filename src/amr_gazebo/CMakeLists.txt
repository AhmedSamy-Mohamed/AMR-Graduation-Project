cmake_minimum_required(VERSION 3.20)
project(amr_gazebo)

find_package(ament_cmake REQUIRED)

install(DIRECTORY worlds launch config
  DESTINATION share/${PROJECT_NAME})

ament_package()
