#!/usr/bin/env python
import rospy
from sensor_msgs.msg import *

# Callback function to handle joint states (angles)
def joint_state_callback(msg):
    rospy.loginfo("Received Joint States:")
    rospy.loginfo("Positions: %s", msg.position)
    rospy.loginfo("Velocities: %s", msg.velocity)
    rospy.loginfo("Efforts: %s", msg.effort)

def main():
    # Initialize the ROS node
    rospy.init_node('joint_state_listener')

    # Subscribe to the joint_states topic to get joint data
    rospy.Subscriber('/j2n6s300_driver/out/joint_states', JointState, joint_state_callback)

    # Keep the node running
    rospy.spin()

if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
