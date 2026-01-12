#!/usr/bin/env python

import rospy
from std_msgs.msg import String  # Import the message type you're expecting

def callback(data):
    # This callback function is executed when a message is received from the topic
    rospy.loginfo("Received message: %s", data.data)

def listener():
    # Initialize the ROS node (name it 'listener')
    rospy.init_node('listener', anonymous=True)

    # Create a subscriber that will listen to the custom topic 'my_custom_topic'
    # It subscribes to the topic and uses the callback to process messages
    rospy.Subscriber('my_custom_topic', String, callback)

    # Keep the node running and processing incoming messages
    rospy.spin()

if __name__ == '__main__':
    listener()  # Start the subscriber
