#!/usr/bin/env python
import rospy
from kinova_msgs.msg import *

# Callback function to handle force and torque data
def force_torque_callback(msg):
    rospy.loginfo("Received Force/Torque Data:")
    rospy.loginfo("Force: %s", msg.wrench.force)
    rospy.loginfo("Torque: %s", msg.wrench.torque)

def main():
    # Initialize the ROS node
    rospy.init_node('force_torque_listener')

    # Subscribe to the force/torque sensor topic
    rospy.Subscriber('/j2n6s300_driver/force_torque', KinovaPose, force_torque_callback)

    # Keep the node running
    rospy.spin()

if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
