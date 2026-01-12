#!/usr/bin/env python

import rospy
from std_msgs.msg import String  # Import the message type you want to use (String in this case)

def talker():
    # Initialize the ROS node (name it 'talker')
    rospy.init_node('talker', anonymous=True)

    # Create a publisher that will publish messages to a custom topic
    # 'my_custom_topic' is the name of the topic you're creating
    pub = rospy.Publisher('my_custom_topic', String, queue_size=10)

    # Set the rate at which you want to publish (e.g., 10 Hz)
    rate = rospy.Rate(10)

    while not rospy.is_shutdown():
        # Create a message to send
        message = "Hello, ROS! Current time: %s" % rospy.get_time()

        # Log the message to console (optional)
        rospy.loginfo(message)

        # Publish the message to the custom topic
        pub.publish(message)

        # Sleep to maintain the publishing rate
        rate.sleep()

if __name__ == '__main__':
    try:
        talker()  # Start the publisher
    except rospy.ROSInterruptException:
        pass
