#!/usr/bin/env python
import rospy
#from std_srvs.srv import Empty  # Import the Empty service type
from kinova_msgs.srv import AddPoseToCartesianTrajectory  # Import the service type for adding poses to the Cartesian trajectory

def call_home_service():
    rospy.init_node('CARR')  # Initialize the ROS node

    # Wait for the 'add_pose_to_Cartesian_trajectory' service to be available
    rospy.wait_for_service('/j2n6s300_driver/in/add_pose_to_Cartesian_trajectory')

    # Define a list of predefined Cartesian points [X, Y, Z, roll, pitch, yaw]
    waypoints = [
        [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],  # First waypoint (X, Y, Z, roll, pitch, yaw)
        [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],  # Second waypoint
        [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],  # Third waypoint
        [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]   # Fourth waypoint
    ]
    
    try:
        # Create a service proxy for the 'add_pose_to_Cartesian_trajectory' service
        home_arm_service = rospy.ServiceProxy('/j2n6s300_driver/in/add_pose_to_Cartesian_trajectory', AddPoseToCartesianTrajectory)

        # Loop through each waypoint and add it to the Cartesian trajectory
        for point in waypoints:
            # Directly pass the position (X, Y, Z) and orientation (roll, pitch, yaw) to the service
            x, y, z, roll, pitch, yaw = point  # Unpack the point into position and orientation
            
            # Call the service with the position and orientation as separate arguments
            response = home_arm_service(x, y, z, roll, pitch, yaw)
            rospy.loginfo("Pose added to Cartesian trajectory: %s", point)

        rospy.loginfo("All poses successfully added to the trajectory.")
    
    except rospy.ServiceException as e:
        rospy.logerr("Service call failed: %s", e)

if __name__ == '__main__':
    try:
        call_home_service()
    except rospy.ROSInterruptException:
        pass



























