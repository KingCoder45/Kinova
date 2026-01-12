#!/usr/bin/env python3

import rospy
from kinova_msgs.srv import AddPoseToCartesianTrajectory

SERVICE_NAME = "/j2n6s300_driver/in/add_pose_to_Cartesian_trajectory"


def send_waypoints(waypoints):
    """
    waypoints: list of 6-element lists
    [x, y, z, roll, pitch, yaw]
    """

    if len(waypoints) == 0:
        raise RuntimeError("No waypoints received")

    rospy.loginfo("Waiting for Kinova Cartesian service...")
    rospy.wait_for_service(SERVICE_NAME)

    srv = rospy.ServiceProxy(SERVICE_NAME, AddPoseToCartesianTrajectory)

    for idx, wp in enumerate(waypoints):
        if len(wp) != 6:
            raise RuntimeError(f"Waypoint {idx+1} must have 6 values")

        x, y, z, roll, pitch, yaw = wp
        rospy.loginfo(f"Sending waypoint {idx+1}: {wp}")

        srv(x, y, z, roll, pitch, yaw)

    rospy.loginfo("All waypoints sent successfully")
