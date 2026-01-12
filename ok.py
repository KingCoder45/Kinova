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
    """Convert Euler angles (Roll, Pitch, Yaw) to a quaternion."""
    tx, ty, tz = EulerXYZ_
    sx, cx = math.sin(0.5 * tx), math.cos(0.5 * tx)
    sy, cy = math.sin(0.5 * ty), math.cos(0.5 * ty)
    sz, cz = math.sin(0.5 * tz), math.cos(0.5 * tz)

    qx = sx * cy * cz + cx * sy * sz
    qy = -sx * cy * sz + cx * sy * cz
    qz = sx * sy * cz + cx * cy * sz
    qw = -sx * sy * sz + cx * cy * cz
    return [qx, qy, qz, qw]

def get_current_pose(prefix):
    """Wait for one message from the robot to get the current position."""
    topic = f'/{prefix}_driver/out/cartesian_command'
    try:
        data = rospy.wait_for_message(topic, kinova_msgs.msg.KinovaPose, timeout=2.0)
        return data
    except rospy.ROSException:
        print(f"Error: Could not read current pose from {topic}")
        sys.exit(1)

def send_goal(client, target_x, target_y, target_z, q):
    """Send a goal to the robot arm with the specified position and orientation."""
    goal = kinova_msgs.msg.ArmPoseGoal()
    goal.pose.header = std_msgs.msg.Header(frame_id="base_link")
    goal.pose.pose.position = geometry_msgs.msg.Point(x=target_x, y=target_y, z=target_z)
    goal.pose.pose.orientation = geometry_msgs.msg.Quaternion(x=q[0], y=q[1], z=q[2], w=q[3])

    print("Sending Goal...")
    client.send_goal(goal)
    client.wait_for_result()
    print("Done.")

def main():
    parser = argparse.ArgumentParser(description='Move Kinova arm with Verbose and Relative options')
    parser.add_argument('robot', type=str, help='e.g., j2n6s300')
    parser.add_argument('unit', choices=['degree', 'radian'], help='unit for RPY')
    parser.add_argument('poses', nargs=4, type=float, help='4 sets of X Y Z Roll Pitch Yaw')
    parser.add_argument('-v', '--verbose', action='store_true', help='display detailed pose info')
    parser.add_argument('-r', '--relative', action='store_true', help='move relative to current position')
    
    args = parser.parse_args()
    prefix = args.robot

    rospy.init_node('kinova_custom_client')

    # Split the input poses into four sets of 6 values each
    poses = [args.poses[i:i+6] for i in range(0, len(args.poses), 6)]

    # Action Client
    action_address = f'/{prefix}_driver/pose_action/tool_pose'
    client = actionlib.SimpleActionClient(action_address, kinova_msgs.msg.ArmPoseAction)
    
    if not client.wait_for_server(rospy.Duration(5.0)):
        print("ERROR: Action server not found.")
        sys.exit(1)

    for i, pose in enumerate(poses):
        target_x, target_y, target_z = pose[0], pose[1], pose[2]
        target_rpy = pose[3:]

        # Handle Relative Movement
        if args.relative:
            print(f"Fetching current pose for relative movement (Pose {i+1})...")
            current = get_current_pose(prefix)
            target_x += current.X
            target_y += current.Y
            target_z += current.Z
            target_rpy[0] += current.ThetaX if args.unit == 'radian' else math.degrees(current.ThetaX)
            target_rpy[1] += current.ThetaY if args.unit == 'radian' else math.degrees(current.ThetaY)
            target_rpy[2] += current.ThetaZ if args.unit == 'radian' else math.degrees(current.ThetaZ)

        # Convert RPY to Radians if input was degrees
        final_rpy_rad = [math.radians(a) if args.unit == 'degree' else a for a in target_rpy]
        q = EulerXYZ2Quaternion(final_rpy_rad)

        if args.verbose:
            print(f"\n--- VERBOSE INFO ---")
            print(f"Mode: {'Relative' if args.relative else 'Absolute'}")
            print(f"Pose {i+1}: Target XYZ (meters): {target_x:.3f}, {target_y:.3f}, {target_z:.3f}")
            print(f"Pose {i+1}: Target Quaternion: {q}")
            print(f"--------------------\n")

        # Send the goal for this pose
        send_goal(client, target_x, target_y, target_z, q)

if __name__ == '__main__':
    main()
