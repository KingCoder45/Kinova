#!/usr/bin/env python3
import rospy
import actionlib
import kinova_msgs.msg
import geometry_msgs.msg
import std_msgs.msg
import math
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

    # Define target points
    points = [
        {'x': 0.7138826847076416, 'y': 0.16386140882968903, 'z': 0.3577791154384613, 'rpy': [-1.4523913860321045, 1.1823718547821045, -3.056288242340088]},
        {'x': 0.8265386819839478, 'y': 0.13191525638103485, 'z': 0.3577791154384613, 'rpy': [-1.2688462734222412, 1.1685824394226074, 3.055342435836792]},
        {'x': 0.8079423308372498, 'y': 0.3527505695819855, 'z': 0.3577791154384613, 'rpy': [-1.0429399013519287, 1.0475795269012451, 2.86979341506958]},
        {'x': 0.6611984372138977, 'y': 0.3805002272129059, 'z': 0.3577791154384613, 'rpy': [-1.0401475429534912, 1.0093514919281006, 2.888934373855591]},
        {'x': 0.7138826847076416, 'y': 0.16386140882968903, 'z': 0.3577791154384613, 'rpy': [-1.4523913860321045, 1.1823718547821045, -3.056288242340088]},
    ]

    # Convert RPY to Quaternion for each point
    quaternions = [EulerXYZ2Quaternion(point['rpy']) for point in points]

    # Action Client
    action_address = f'/j2n6s300_driver/pose_action/tool_pose'
    client = actionlib.SimpleActionClient(action_address, kinova_msgs.msg.ArmPoseAction)

    if not client.wait_for_server(rospy.Duration(5.0)):
        print("ERROR: Action server not found.")
        sys.exit(1)

    # Get the number of cycles from user input
    try:
        num_cycles = int(input("Enter the number of cycles: "))
        if num_cycles <= 0:
            print("Number of cycles must be a positive integer.")
            sys.exit(1)
    except ValueError:
        print("Invalid input! Please enter a valid number.")
        sys.exit(1)

    # Loop for the specified number of cycles
    cycle_count = 0
    while not rospy.is_shutdown() and cycle_count < num_cycles:
        print(f"\nStarting Cycle {cycle_count + 1}...")

        for i in range(len(points)):
            # Get the current point's coordinates and quaternion
            point = points[i]
            q = quaternions[i]

            # Move to the current point
            move_arm_to_position(client, point['x'], point['y'], point['z'], q, i + 1)

            # Log message that the point was reached
            rospy.loginfo(f"Reached Point {i + 1}")

        cycle_count += 1
        print(f"Cycle {cycle_count} completed.\n")

        # Optional: sleep time to avoid rapid looping or high CPU usage
        rospy.sleep(1.0)  # Adjust the time if needed

    rospy.loginfo("End of Movement. Goal Reached.")

if __name__ == '__main__':
    main()



