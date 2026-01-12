#!/usr/bin/env python
import rospy
from geometry_msgs.msg import *

def publish_velocity_command():
    # Publisher to send velocity commands to the robot arm
    pub = rospy.Publisher('/j2n6s300_driver/in/joint_velocity', Twist, queue_size=10)
    rate = rospy.Rate(10)  # 10 Hz
    
    while not rospy.is_shutdown():
        velocity_msg = Twist()
        velocity_msg.linear.x = 0.1  # Example: move forward with a velocity of 0.1 m/s
        pub.publish(velocity_msg)
        rospy.loginfo("Published velocity command: %s", velocity_msg)
        rate.sleep()

def main():
    # Initialize the ROS node
    rospy.init_node('publishvelocity')

    # Publish velocity commands to control the robot arm
    publish_velocity_command()

if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
