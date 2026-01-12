import rospy
from kinova_msgs.msg import ArmJointAnglesActionGoal
from std_msgs.msg import Header
from actionlib_msgs.msg import GoalID

def move_arm_action_goal(joint_angles, movement):
    # Initialize the ROS node
    rospy.init_node('move_arm_action_goal', anonymous=True)

    # Create a publisher for the action goal
    pub = rospy.Publisher('/j2n6s300_driver/joints_action/joint_angles/goal', ArmJointAnglesActionGoal, queue_size=10)

    # Wait for the publisher to be ready
    rospy.loginfo("Waiting for publisher to be ready...")
    while pub.get_num_connections() == 0:
        rospy.sleep(1)

    rospy.loginfo("Publisher is ready, sending action goal.")

    # Create the message to be sent
    action_goal_msg = ArmJointAnglesActionGoal()

    # Fill in the header information
    action_goal_msg.header = Header()
    action_goal_msg.header.seq = 0
    action_goal_msg.header.stamp = rospy.Time.now()
    action_goal_msg.header.frame_id = ''

    # Fill in the goal_id information (optional)
    action_goal_msg.goal_id = GoalID()
    action_goal_msg.goal_id.stamp = rospy.Time.now()
    action_goal_msg.goal_id.id = ''  # You can provide a unique ID if needed

    # Function to publish the action goal for joint angles
    def publish_goal(joint_angles):
        action_goal_msg.goal.angles.joint1 = joint_angles[0]
        action_goal_msg.goal.angles.joint2 = joint_angles[1]
        action_goal_msg.goal.angles.joint3 = joint_angles[2]
        action_goal_msg.goal.angles.joint4 = joint_angles[3]
        action_goal_msg.goal.angles.joint5 = joint_angles[4]
        action_goal_msg.goal.angles.joint6 = joint_angles[5]
        action_goal_msg.goal.angles.joint7 = joint_angles[6]

        # Publish the message
        rospy.loginfo(f"Publishing joint angles: {joint_angles}")
        pub.publish(action_goal_msg)

    # Update joint angles based on the user's movement input
    for joint_index in range(7):
        joint_angles[joint_index] += movement[joint_index]

    # Publish the updated goal
    publish_goal(joint_angles)
    rospy.loginfo(f"Movement completed. Current joint angles: {joint_angles}")

    # Keep the node running
    rospy.spin()

if __name__ == '__main__':
    try:
        # Initial joint angles (you can set these based on the robot's current configuration)
        joint_angles = [-84.66960906982422, 167.3557891845703, 57.32851791381836, 240.7323760986328, 82.68323516845703, 75.72116088867188, 0.0]

        # Get user input for movement
        movement = []
        for i in range(7):
            try:
                angle_change = float(input(f"Enter movement for joint {i + 1} (in degrees, positive or negative): "))
                movement.append(angle_change)
            except ValueError:
                rospy.logwarn(f"Invalid input for joint {i + 1}, setting movement to 0.")
                movement.append(0.0)

        # Call the function to move the arm based on the user's input
        move_arm_action_goal(joint_angles, movement)
    except rospy.ROSInterruptException:
        pass
