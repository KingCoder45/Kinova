import rospy
import actionlib
import kinova_msgs.msg
import geometry_msgs.msg
import tkinter as tk
from tkinter import messagebox

# Import functions from your existing files
from abc import * # Import from abc.py
from asd import *  # Import from asd.py
from loop import *  # Import from loop.py

class KinovaGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("Kinova Arm Control")

        # Initialize ROS node
        rospy.init_node('kinova_gui', anonymous=True)

        # Initialize the action client
        self.client = actionlib.SimpleActionClient('/j2n6s300_driver/pose_action/tool_pose', kinova_msgs.msg.ArmPoseAction)
        self.client.wait_for_server()  # Wait for the action server to be available

        # Set up GUI components
        self.create_widgets()

    def create_widgets(self):
        # Create a label and entry fields for the user to input coordinates
        self.label = tk.Label(self.master, text="Enter coordinates (X, Y, Z):")
        self.label.pack()

        self.x_label = tk.Label(self.master, text="X:")
        self.x_label.pack()
        self.x_entry = tk.Entry(self.master)
        self.x_entry.pack()

        self.y_label = tk.Label(self.master, text="Y:")
        self.y_label.pack()
        self.y_entry = tk.Entry(self.master)
        self.y_entry.pack()

        self.z_label = tk.Label(self.master, text="Z:")
        self.z_label.pack()
        self.z_entry = tk.Entry(self.master)
        self.z_entry.pack()

        # Button to move the arm
        self.move_button = tk.Button(self.master, text="Move Arm", command=self.on_move_button_click)
        self.move_button.pack()

        # Button to call home (use call_home_service from abc.py)
        self.home_button = tk.Button(self.master, text="Home Arm", command=self.on_home_button_click)
        self.home_button.pack()

    def on_move_button_click(self):
        # Get the coordinates from the entry fields
        try:
            target_x = float(self.x_entry.get())
            target_y = float(self.y_entry.get())
            target_z = float(self.z_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid input. Please enter numeric values for X, Y, and Z.")
            return

        # Create a goal message to move the arm
        goal = kinova_msgs.msg.ArmPoseGoal()
        goal.pose.pose.position = geometry_msgs.msg.Point(x=target_x, y=target_y, z=target_z)

        # Optionally, set the orientation (Here we set a default orientation)
        goal.pose.orientation.x = 0.0
        goal.pose.orientation.y = 0.0
        goal.pose.orientation.z = 0.0
        goal.pose.orientation.w = 1.0  # No rotation (identity quaternion)

        # Send the goal to the action server
        self.client.send_goal(goal)
        self.client.wait_for_result()  # Wait for the result

        # Check the result and display a success message
        if self.client.get_state() == actionlib.GoalStatus.SUCCEEDED:
            messagebox.showinfo("Success", f"Arm moved to position: X={target_x}, Y={target_y}, Z={target_z}")
        else:
            messagebox.showerror("Error", "Failed to move the arm.")

    def on_home_button_click(self):
        # Call the home function from abc.py
        try:
            call_home_service()  # This will call the function from abc.py
            messagebox.showinfo("Success", "Arm is homing.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to home the arm: {e}")


if __name__ == '__main__':
    # Create and run the GUI
    root = tk.Tk()
    gui = KinovaGUI(root)
    root.mainloop()
