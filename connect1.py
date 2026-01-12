#!/usr/bin/env python3

import sys
import rospy
import actionlib
from kinova_msgs.msg import *
from kinova_msgs.msg import *
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLineEdit, QLabel

from home import call_home_service  # From home.py
from Cartesian import move_robot_cartesian_trajectory  # From Cartesian.py
from joint import joint_angle_publisher  # From joint.py
from loop import main as loop_main  # From loop.py
from asd import main as custom_pose_main  # From asd.py


class RobotControlGUI(QWidget):
    def __init__(self):
        super().__init__()

        # Initialize the ROS node only once
        rospy.init_node('robot_control_gui', anonymous=True)

        # Initialize ActionClient for sending joint angle goals
        self.client = actionlib.SimpleActionClient('/j2n6s300_driver/joints_action/joint_angles/goal', ArmJointAnglesAction)
        self.client.wait_for_server()  # Ensure action server is available
        rospy.loginfo("Action server connected")

        # Initialize the UI
        self.initUI()

    def initUI(self):
        # Set up the layout for the window
        self.setWindowTitle('Robot Control GUI')
        self.setGeometry(200, 200, 500, 600)
        self.layout = QVBoxLayout()

        # Create buttons for each action
        self.home_button = QPushButton('Home Arm')
        self.move_cartesian_button = QPushButton('Move to Waypoint')
        self.move_joints_button = QPushButton('Move Joints')
        self.loop_button = QPushButton('Start Loop')
        self.custom_pose_button = QPushButton('Move Custom Pose')

        # Create labels for feedback
        self.status_label = QLabel('Status: Ready')

        # Add the buttons to layout
        self.layout.addWidget(self.home_button)
        self.layout.addWidget(self.move_cartesian_button)
        self.layout.addWidget(self.move_joints_button)
        self.layout.addWidget(self.loop_button)
        self.layout.addWidget(self.custom_pose_button)
        self.layout.addWidget(self.status_label)

        # Create input fields for joint angles and pose inputs
        self.joint_inputs = {}
        for i in range(1, 8):
            self.joint_inputs[f'joint{i}'] = QLineEdit(self)

        self.pose_inputs = {}
        for label in ['X', 'Y', 'Z', 'Roll', 'Pitch', 'Yaw']:
            self.pose_inputs[label] = QLineEdit(self)

        # Add input fields for joint angles
        for i in range(1, 8):
            self.layout.addWidget(QLabel(f'Joint {i} Angle:'))
            self.layout.addWidget(self.joint_inputs[f'joint{i}'])

        # Add input fields for custom pose (X, Y, Z, Roll, Pitch, Yaw)
        self.layout.addWidget(QLabel('Custom Pose (X, Y, Z, Roll, Pitch, Yaw):'))
        for label in ['X', 'Y', 'Z', 'Roll', 'Pitch', 'Yaw']:
            self.layout.addWidget(self.pose_inputs[label])

        # Connect the buttons to their corresponding functions
        self.home_button.clicked.connect(self.home_arm)
        self.move_cartesian_button.clicked.connect(self.move_cartesian)
        self.move_joints_button.clicked.connect(self.move_joints)
        self.loop_button.clicked.connect(self.start_loop)
        self.custom_pose_button.clicked.connect(self.move_custom_pose)

        # Set the layout for the window
        self.setLayout(self.layout)

    def home_arm(self):
        """Home the robot arm."""
        self.status_label.setText('Status: Homing...')
        try:
            call_home_service()  # Ensure home service is correctly triggered
            self.status_label.setText('Status: Home Complete')
        except Exception as e:
            self.status_label.setText(f'Error: {e}')

    def move_cartesian(self):
        """Move the robot to a predefined waypoint."""
        self.status_label.setText('Status: Moving to Waypoint...')
        try:
            move_robot_cartesian_trajectory()  # Ensure correct waypoints
            self.status_label.setText('Status: Waypoint Reached')
        except Exception as e:
            self.status_label.setText(f'Error: {e}')

    def move_joints(self):
        """Move the robot joints based on user input."""
        self.status_label.setText('Status: Moving Joints...')
        try:
            joint_angles = []
            for i in range(1, 8):
                joint_angles.append(float(self.joint_inputs[f'joint{i}'].text()))

            # Create ActionGoal and send to action server
            goal = ArmJointAnglesActionGoal()
            goal.goal.joint_angles = joint_angles
            self.client.send_goal(goal)
            self.client.wait_for_result()  # Wait for the result to be received
            self.status_label.setText('Status: Joints Moved')
        except ValueError:
            self.status_label.setText('Error: Invalid Joint Input')
        except Exception as e:
            self.status_label.setText(f'Error: {e}')

    def start_loop(self):
        """Start a loop of movements."""
        self.status_label.setText('Status: Starting Loop...')
        try:
            loop_main()  # Start loop movement
            self.status_label.setText('Status: Loop Complete')
        except Exception as e:
            self.status_label.setText(f'Error: {e}')

    def move_custom_pose(self):
        """Move the robot to a custom pose."""
        self.status_label.setText('Status: Moving to Custom Pose...')
        try:
            pose_values = {}
            for label in ['X', 'Y', 'Z', 'Roll', 'Pitch', 'Yaw']:
                pose_values[label] = float(self.pose_inputs[label].text())

            # Call custom pose function from asd.py
            custom_pose_main(pose_values['X'], pose_values['Y'], pose_values['Z'],
                             pose_values['Roll'], pose_values['Pitch'], pose_values['Yaw'])

            self.status_label.setText('Status: Custom Pose Reached')
        except ValueError:
            self.status_label.setText('Error: Invalid Pose Input')
        except Exception as e:
            self.status_label.setText(f'Error: {e}')


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RobotControlGUI()
    window.show()
    sys.exit(app.exec_())
