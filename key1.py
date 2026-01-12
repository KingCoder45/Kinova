#!/usr/bin/env python3

import rospy
from kinova_msgs.msg import *  # Import the correct message type
from pynput.keyboard import *
import sys
import tty
import termios

# Initialize ROS node
rospy.init_node('move_arm_by_cartesian_velocity', anonymous=True)

# Create a publisher for the Cartesian velocity
cartesian_velocity_pub = rospy.Publisher('/j2n6s300_driver/in/cartesian_velocity', PoseVelocity, queue_size=10)

# Create a PoseVelocity message for velocity commands
cmd = PoseVelocity()

# Set default velocities to zero
cmd.twist_linear_x = 0.0
cmd.twist_linear_y = 0.0
cmd.twist_linear_z = 0.0
cmd.twist_angular_x = 0.0
cmd.twist_angular_y = 0.0
cmd.twist_angular_z = 0.0

# Function to disable terminal echoing (no key press output to terminal)
def disable_echo():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    tty.setraw(fd)
    return old_settings

# Function to re-enable terminal echoing
def enable_echo(old_settings):
    fd = sys.stdin.fileno()
    termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

# Disable terminal echoing
old_settings = disable_echo()

def on_press(key):
    """
    Function that gets called when a key is pressed.
    """
    try:
        # Handle key presses for movements
        if hasattr(key, 'char') and key.char:  # Check if the key has a 'char' attribute
            if key.char == 'w':  # Move forward in the X direction (+X)
                cmd.twist_linear_x = 1.0  # Move forward with 1.0 m/s
            elif key.char == 's':  # Move backward in the X direction (-X)
                cmd.twist_linear_x = -1.0  # Move backward with 1.0 m/s
            elif key.char == 'a':  # Move forward in the Y direction (+Y)
                cmd.twist_linear_y = 1.0  # Move forward with 1.0 m/s
            elif key.char == 'd':  # Move backward in the Y direction (-Y)
                cmd.twist_linear_y = -1.0  # Move backward with 1.0 m/s
            elif key.char == 'r':  # Move upward in the Z direction (+Z)
                cmd.twist_linear_z = 1.0  # Move up with 1.0 m/s
            elif key.char == 'f':  # Move downward in the Z direction (-Z)
                cmd.twist_linear_z = -1.0  # Move down with 1.0 m/s
            elif key.char == 't':  # Rotate clockwise around the Z-axis (+Rot Z)
                cmd.twist_angular_z = -1.0  # Rotate clockwise with 1.0 rad/s
            elif key.char == 'g':  # Rotate counterclockwise around the Z-axis (-Rot Z)
                cmd.twist_angular_z = 1.0  # Rotate counterclockwise with 1.0 rad/s
            elif key.char == 'y':  # Move in the X direction slower (+X)
                cmd.twist_linear_x = 1.0  # Move forward with 0.2 m/s
            elif key.char == 'h':  # Move in the X direction slower (-X)
                cmd.twist_linear_x = -1.0  # Move backward with 0.2 m/s
            elif key.char == 'u':  # Rotate clockwise around the Y-axis (+Rot Y)
                cmd.twist_angular_y = -1.0  # Rotate around Y-axis clockwise
            elif key.char == 'j':  # Rotate counterclockwise around the Y-axis (-Rot Y)
                cmd.twist_angular_y = 1.0  # Rotate around Y-axis counterclockwise
            elif key.char == 'i':  # Rotate clockwise around the X-axis (+Rot X)
                cmd.twist_angular_x = -1.0  # Rotate around X-axis clockwise
            elif key.char == 'k':  # Rotate counterclockwise around the X-axis (-Rot X)
                cmd.twist_angular_x = 1.0  # Rotate around X-axis counterclockwise
    except AttributeError:
        pass

    # Publish the Cartesian velocity command
    cartesian_velocity_pub.publish(cmd)

def on_release(key):
    """
    Function that gets called when a key is released.
    """
    # Handle key releases properly
    try:
        if hasattr(key, 'char') and key.char in ['w', 's', 'a', 'd', 'r', 'f', 't', 'g', 'y', 'h', 'u', 'j', 'i', 'k']:
            # Reset velocity when key is released
            cmd.twist_linear_x = 0.0
            cmd.twist_linear_y = 0.0
            cmd.twist_linear_z = 0.0
            cmd.twist_angular_x = 0.0
            cmd.twist_angular_y = 0.0
            cmd.twist_angular_z = 0.0
            cartesian_velocity_pub.publish(cmd)  # Stop the movement
    except AttributeError:
        pass

    if key == Key.esc:  # Stop listener on ESC key press
        enable_echo(old_settings)  # Re-enable echoing before exiting
        return False

# Start listening for keyboard input
with Listener(on_press=on_press, on_release=on_release) as listener:
    listener.join()
