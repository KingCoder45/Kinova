

import rospy
import kinova_msgs.msg

# Global variables
arm_joint_number = 7  # Total joints (including the 7th joint, but it won't move)
currentJointCommand = [0] * arm_joint_number  # Current joint positions, 7 joints

def joint_angle_publisher(positions):
    """Publish joint angle positions to the arm."""
    action_address = '/j2n6s300_driver/joints_action/joint_angles/goal'  # Topic where joint angles are published

    # Create the publisher
    pub = rospy.Publisher(action_address, kinova_msgs.msg.JointAngles, queue_size=10)

    # Wait for the publisher to be ready
    rospy.loginfo("Waiting for publisher to be ready...")
    rospy.sleep(1)  # Sleep for 1 second to allow the publisher to connect

    # Create the message to send joint angles
    joint_angles_msg = kinova_msgs.msg.JointAngles()
    
    # Ensure the positions list has exactly 7 elements (even if the 7th joint doesn't move)
    for i in range(arm_joint_number):
        joint_angles_msg.__setattr__(f'joint{i+1}', positions[i])  # Dynamically set joint positions
    
    rospy.loginfo(f"Publishing joint angles: {joint_angles_msg}")
    pub.publish(joint_angles_msg)  # Publish the joint angles message

def getcurrentJointCommand():
    """Wait for the current joint positions (feedback)."""
    topic_address = '/j2n6s300_driver/out/joint_angles'  # Topic without trailing space
    rospy.Subscriber(topic_address, kinova_msgs.msg.JointAngles, setcurrentJointCommand)
    rospy.loginfo(f"Waiting for message on {topic_address}")
    
    try:
        rospy.wait_for_message(topic_address, kinova_msgs.msg.JointAngles, timeout=10)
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
        feedback.joint6,
        feedback.joint7  # Ensure the 7th joint is updated too
    ]
    rospy.loginfo(f"Updated current joint positions: {currentJointCommand}")

def move_joint_separately_relative(degrees):
    """Move each joint separately by the specified degrees, forward and backward."""
    for i in range(1):
        current_angle = currentJointCommand[i]  # Get the current angle of the joint

        # Move joint forward by the specified degrees
        forward_angle = current_angle + degrees[i]
        positions = currentJointCommand.copy()  # Copy the current joint positions
        positions[i] = forward_angle  # Set the forward position for this joint

        # Ensure 7th joint stays at 0 if not in degrees
        if len(positions) < arm_joint_number:
            positions.append(0)  # Add the 7th joint position if it's not in the list already
        
        # Publish the new positions for all joints at once
        joint_angle_publisher(positions)  # Publish the positions list to the publisher
        rospy.loginfo(f"Moved Joint {i+1} forward to {forward_angle} degrees")

        rospy.sleep(1)  # Optional delay between movements
        
        break

        # Move joint backward by the specified degrees
        backward_angle = current_angle - degrees[i]
        positions[i] = backward_angle  # Set the backward position for this joint

        # Ensure 7th joint stays at 0 if not in degrees
        if len(positions) < arm_joint_number:
            positions.append(0)  # Add the 7th joint position if it's not in the list already
        
        # Publish the new positions for all joints at once
        joint_angle_publisher(positions)  # Publish the positions list to the publisher
        rospy.loginfo(f"Moved Joint {i+1} backward to {backward_angle} degrees")

        rospy.sleep(1)  # Optional delay between movements
        break
if __name__ == '__main__':
    rospy.init_node('move_joint_test')

    # Initialize current joint positions
    currentJointCommand = [0] * arm_joint_number  # Assuming the arm starts at 0 degrees

    # Get current joint positions (if needed)
    getcurrentJointCommand()

    # Wait for a moment to ensure current joint positions are received
    rospy.sleep(1)

    # Example: Move each joint by 20 degrees forward and then backward (except for the 7th joint, which stays at 0)
    move_jointi_separately_relative([50.0, 20.0, 20.0, 20.0, 20.0, 20.0, 0.0])  # 7th joint stays at 0
