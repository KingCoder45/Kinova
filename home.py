#!/usr/bin/env python
import rospy
from kinova_msgs.srv import *
#from std_srvs.srv import Empty  # Import the Empty service type


def call_home_service():
    rospy.init_node('home_arm_client')  # Initialize the ROS node

    # Wait for the 'home_arm' service to be available
    rospy.wait_for_service('/j2n6s300_driver/in/home_arm')
    try:
        # Create a service proxy for the 'home_arm' service
        home_arm_service = rospy.ServiceProxy('/j2n6s300_driver/in/home_arm', HomeArm)
        
        # Call the service (this will return once the service is done)
        response = home_arm_service()
        rospy.loginfo("Home arm service successfully called.")
    
    except rospy.ServiceException as e:
        rospy.logerr("Service call failed: %s" % e)

if __name__ == '__main__':
    try:
        call_home_service()
    except rospy.ROSInterruptException:
        pass





