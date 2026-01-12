import rospy
import kinova_msgs.msg
import actionlib

class JointMover:
    def __init__(self):
        rospy.init_node('joint_mover')

        # Create action client to send joint goals
        self.client = actionlib.SimpleActionClient('/jaco_arm_driver/follow_joint_trajectory', kinova_msgs.msg.ArmJointAnglesAction)

        # Wait for server to be available
        rospy.loginfo("Waiting for the action server to start...")
        self.client.wait_for_server()

        rospy.loginfo("Connected to the action server.")

    def move_single_joint(self, joint_index, angle):
        # Get current joint positions and create new joint angles
        joint_positions = [275.0452575683594, 167.95370483398438, 57.84980392456055, -119.69971466064453, 82.79104614257812, 76.00141906738281, 0]
        
        # Update the joint position based on the index and angle
        joint_positions[joint_index] += angle

        # Prepare the goal message
        goal = kinova_msgs.msg.ArmJointAnglesGoal()

        # Assign the updated joint positions to the goal message using .joint_angle
        goal.angles.joint1 = joint_positions[0]
        goal.angles.joint2 = joint_positions[1]
        goal.angles.joint3 = joint_positions[2]
        goal.angles.joint4 = joint_positions[3]
        goal.angles.joint5 = joint_positions[4]
        goal.angles.joint6 = joint_positions[5]
        goal.angles.joint7 = joint_positions[6]

        # Send the goal to the action server
        self.client.send_goal(goal, feedback_cb=self.feedback_callback)
        rospy.loginfo(f"Moving Joint {joint_index + 1} to {joint_positions[joint_index]} degrees.")

        # Wait for the result
        self.client.wait_for_result()

    def feedback_callback(self, feedback):
        rospy.loginfo(f"Feedback: {feedback}")

if __name__ == '__main__':
    try:
        joint_mover = JointMover()
        joint_mover.move_single_joint(0, 20)  # Move Joint 1 (index 0) by 20 degrees
    except rospy.ROSInterruptException:
        pass
