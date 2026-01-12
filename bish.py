#!/usr/bin/env python3
"""A simplified helper program to test joint movement for a 7-joint Kinova JACO arm (without gripper)."""

import rospy
from kinova_msgs.msg import JointAngles

# Global variables
arm_joint_number = 7  # Total joints (including the 7th joint, but it won't move)
currentJointCommand = [0] * arm_joint_number  # Current joint positions, 7 joints

def joint_angle_publisher():
    """Publish joint angle goals to the corresponding topics."""
    # Create a publisher for the joint angles
    joint_angle_pub = rospy.Publisher('/j2n6s300_driver/in/joint_angles', JointAngles, queue_size=10)
    
    # Wait for the publisher to connect
    rospy.loginfo("Waiting for publisher to connect...")
    rospy.sleep(1)  # Short delay for topic connection

    # Create a JointAngles message
    joint_angles_msg = JointAngles()

    # Directly assign positions to each joint
    joint_angles_msg.joint1 = 20.0  # Position for joint 1
    joint_angles_msg.joint2 = 30.0  # Position for joint 2
    joint_angles_msg.joint3 = 40.0  # Position for joint 3
    joint_angles_msg.joint4 = 50.0  # Position for joint 4
    joint_angles_msg.joint5 = 60.0  # Position for joint 5
    joint_angles_msg.joint6 = 70.0  # Position for joint 6
    joint_angles_msg.joint7 = 0.0   # Position for joint 7 (set to 0 or any value you prefer)

    # Publish the joint angles
    rospy.loginfo(f"Publishing joint positions: {joint_angles_msg.joint1}, {joint_angles_msg.joint2}, {joint_angles_msg.joint3}, {joint_angles_msg.joint4}, {joint_angles_msg.joint5}, {joint_angles_msg.joint6}, {joint_angles_msg.joint7}")
    joint_angle_pub.publish(joint_angles_msg)

def getcurrentJointCommand():
    """Wait for the current joint positions (feedback)."""
    topic_address = '/j2n6s300_driver/out/joint_angles'  # Topic where the current positions are being published
    rospy.Subscriber(topic_address, JointAngles, setcurrentJointCommand)
    rospy.loginfo(f"Waiting for message on {topic_address}")
    
    try:
        rospy.wait_for_message(topic_address, JointAngles, timeout=10)
        rospy.loginfo('Position listener obtained message for joint positions.')
    except rospy.ROSException as e:
        rospy.logerr(f"Error: {e}")
        rospy.signal_shutdown("Shutting down due to error.")

def setcurrentJointCommand(feedback):
    """Set current joint positions from feedback."""
    global currentJointCommand
    currentJointCommand = [
        feedback.joint1, 
        feedback.joint2, 
        feedback.joint3, 
        feedback.joint4, 
        feedback.joint5, 
        feedback.joint6
    ]
    rospy.loginfo(f"Updated current joint positions: {currentJointCommand}")

def move_joint_separately_relative(degrees):
    """Move each joint separately by the specified degrees, forward and backward."""
    for i in range(len(degrees)):
        current_angle = currentJointCommand[i]  # Get the current angle of the joint

        # Move joint forward by the specified degrees
        forward_angle = current_angle + degrees[i]
        rospy.loginfo(f"Moving Joint {i+1} forward by {degrees[i]} degrees")
        
        # Publish the joint angles directly (no array)
        joint_angle_publisher()
        rospy.sleep(1)  # Optional delay between movements

        # Move joint backward by the specified degrees
        backward_angle = current_angle - degrees[i]
        rospy.loginfo(f"Moving Joint {i+1} backward by {degrees[i]} degrees")

        # Publish the joint angles directly (no array)
        joint_angle_publisher()
        rospy.sleep(1)  # Optional delay between movements

if __name__ == '__main__':
    rospy.init_node('move_joint_test')

    # Initialize current joint positions
    currentJointCommand = [0] * arm_joint_number  # Assuming the arm starts at 0 degrees

    # Get current joint positions (if needed)
    getcurrentJointCommand()

    # Wait for a moment to ensure current joint positions are received
    rospy.sleep(1)

    # Example: Move each joint by 20 degrees forward and then backward (except for the 7th joint, which stays at 0)
    move_joint_separately_relative([20, 20, 20, 20, 20, 20, 0])  # 7th joint stays at 0
