#!/usr/bin/env python
import rospy
from kinova_msgs.srv import *
from kinova_msgs.msg import KinovaPose
from geometry_msgs.msg import Pose

# Function to create and send a Cartesian trajectory
def move_robot_cartesian_trajectory():
    rospy.wait_for_service('/j2n6s300_driver/in/add_pose_to_Cartesian_trajectory')
    try:
        send_trajectory_service = rospy.ServiceProxy('/j2n6s300_driver/in/add_pose_to_Cartesian_trajectory', AddPoseToCartesianTrajectory)
        
        # Create the list of poses for the Cartesian trajectory
        trajectory_poses = []

        # Define multiple waypoints (each as a Cartesian pose [X, Y, Z, roll, pitch, yaw])
        waypoints = [
            [0.3, 0.2, 0.1, 0.0, 0.0, 0.0],  # First waypoint
            [0.4, 0.3, 0.2, 0.0, 0.0, 0.0],  # Second waypoint
            [0.5, 0.2, 0.3, 0.0, 0.0, 0.0],  # Third waypoint
            [0.6, 0.1, 0.4, 0.0, 0.0, 0.0]   # Fourth waypoint
        ]
        
        # Convert each waypoint into a KinovaPose message
        for point in waypoints:
            pose = KinovaPose()
            pose.pose.position.x = point[0]
            pose.pose.position.y = point[1]
            pose.pose.position.z = point[2]
            pose.pose.orientation.x = point[3]
            pose.pose.orientation.y = point[4]
            pose.pose.orientation.z = point[5]
            
            trajectory_poses.append(pose)  # Add the pose to the trajectory list

        # Send the trajectory (list of poses) to the robot
        response = send_trajectory_service(trajectory_poses)
        rospy.loginfo("Trajectory sent successfully: %s", response)
    
    except rospy.ServiceException as e:
        rospy.logerr("Service call failed: %s", e)

def main():
    # Initialize the ROS node
    rospy.init_node('kinova_move_cartesian_trajectory')

    # Send the Cartesian trajectory
    move_robot_cartesian_trajectory()

if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
