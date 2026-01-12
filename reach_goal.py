#!/usr/bin/env python3
import rospy
import actionlib
import kinova_msgs.msg
import geometry_msgs.msg
import std_msgs.msg
import math
import argparse
import sys

def EulerXYZ2Quaternion(EulerXYZ_):
    tx, ty, tz = EulerXYZ_
    sx, cx = math.sin(0.5 * tx), math.cos(0.5 * tx)
    sy, cy = math.sin(0.5 * ty), math.cos(0.5 * ty)
    sz, cz = math.sin(0.5 * tz), math.cos(0.5 * tz)

    qx = sx * cy * cz + cx * sy * sz
    qy = -sx * cy * sz + cx * sy * cz
    qz = sx * sy * cz + cx * cy * sz
    qw = -sx * sy * sz + cx * cy * cz
    return [qx, qy, qz, qw]

def move_arm_to_position(client, target_x, target_y, target_z, q, point_num):
    """Send the goal to the arm."""
    print(f"Sending Goal to Point {point_num}...")
    goal = kinova_msgs.msg.ArmPoseGoal()
    goal.pose.header = std_msgs.msg.Header(frame_id="j2n6s300_link_base")  # Update with your arm's frame_id
    goal.pose.pose.position = geometry_msgs.msg.Point(x=target_x, y=target_y, z=target_z)
    goal.pose.pose.orientation = geometry_msgs.msg.Quaternion(x=q[0], y=q[1], z=q[2], w=q[3])

    client.send_goal(goal)
    client.wait_for_result()
    print(f"Reached Point {point_num}.")
    return f"Reached Point {point_num}"

def main():
    rospy.init_node('kinova_custom_client')

    # Target point 1
    point1 = {
        'x': 0.7138826847076416,
        'y': 0.16386140882968903,
        'z': 0.4620487093925476,
        'rpy': [-1.4523913860321045,  1.1823718547821045, -3.056288242340088]
    }

    # Target point 2
    point2 = {
        'x': 0.8265386819839478,
        'y': 0.13191525638103485,
        'z': 0.3988472819328308,
        'rpy': [-1.2688462734222412, 1.1685824394226074, 3.055342435836792]
    }
    #point 3
    point3 = {
        'x': 0.8079423308372498,
        'y': 0.3527505695819855,
        'z': 0.3577791154384613,
        'rpy': [-1.0429399013519287, 1.0475795269012451, 2.86979341506958]
    }
    #point4
    point4 = {
        'x': 0.6611984372138977,
        'y': 0.3805002272129059,
        'z': 0.35031604766845703,
        'rpy': [-1.0401475429534912, 1.0093514919281006,2.888934373855591]
    }
    

    # Convert RPY to Quaternion for both points
    q1 = EulerXYZ2Quaternion(point1['rpy'])
    q2 = EulerXYZ2Quaternion(point2['rpy'])
    q3 = EulerXYZ2Quaternion(point3['rpy'])
    q4 = EulerXYZ2Quaternion(point4['rpy'])

    # Action Client
    prefix = 'j2n6s300'  # Replace with your actual robot name
    action_address = f'/{prefix}_driver/pose_action/tool_pose'
    client = actionlib.SimpleActionClient(action_address, kinova_msgs.msg.ArmPoseAction)
    
    if not client.wait_for_server(rospy.Duration(5.0)):
        print("ERROR: Action server not found.")
        sys.exit(1)

    # Move to first point and send message
    move_arm_to_position(client, point1['x'], point1['y'], point1['z'], q1, 1)
    rospy.loginfo("Reached Point 1")

    # Move to second point and send message
    move_arm_to_position(client, point2['x'], point2['y'], point2['z'], q2, 2)
    rospy.loginfo("Reached Point 2")
    
    move_arm_to_position(client, point3['x'], point3['y'], point3['z'], q3, 3)
    rospy.loginfo("Reached Point 3")
    
    move_arm_to_position(client, point4['x'], point4['y'], point4['z'], q4, 4)
    rospy.loginfo("Reached Point 4")

    rospy.loginfo("End of Movement. Goal Reached.")

if __name__ == '__main__':
    main()
