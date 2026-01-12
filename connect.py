#!/usr/bin/env python3

import sys
import rospy
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLineEdit, QLabel
from home import call_home_service  # From home.py
from Cartesian import move_robot_cartesian_trajectory  # From Cartesian.py
from joint import joint_angle_publisher  # From joint.py
from loop import main as loop_main  # From loop.py
from asd import main as custom_pose_main  # From asd.py

class RobotControlGUI(QWidget):
    def __init__(self):
        super().__init__()

        # Initialize the GUI layout
        self.initUI()

    def initUI(self):
        # Set up the UI layout
        self.setWindowTitle('Robot Control GUI')
        self.setGeometry(400, 400, 200, 200)

        self.layout = QVBoxLayout()  # Vertical layout for the widgets

        # Create buttons for each action
        self.home_button = QPushButton('Home Arm')
        self.move_cartesian_button = QPushButton('Move to Waypoint')
        self.move_joints_button = QPushButton('Move Joints')
        self.loop_button = QPushButton('Start Loop')
        self.custom_pose_button = QPushButton('Move Custom Pose')

        # Create labels for feedback
        self.status_label = QLabel('Status: Ready')

        # Create input fields for coordinates and joint angles
        self.x_input = QLineEdit(self)
        self.y_input = QLineEdit(self)
        self.z_input = QLineEdit(self)
        self.joint1_input = QLineEdit(self)
        self.joint2_input = QLineEdit(self)
        self.joint3_input = QLineEdit(self)
        self.joint4_input = QLineEdit(self)
        self.joint5_input = QLineEdit(self)
        self.joint6_input = QLineEdit(self)
        self.joint7_input = QLineEdit(self)

        # Custom Pose Inputs (for X, Y, Z, Roll, Pitch, Yaw)
        self.custom_pose_x_input = QLineEdit(self)
        self.custom_pose_y_input = QLineEdit(self)
        self.custom_pose_z_input = QLineEdit(self)
        self.custom_pose_roll_input = QLineEdit(self)
        self.custom_pose_pitch_input = QLineEdit(self)
        self.custom_pose_yaw_input = QLineEdit(self)

        # Add widgets to layout
        self.layout.addWidget(self.home_button)
        self.layout.addWidget(self.move_cartesian_button)
        self.layout.addWidget(self.move_joints_button)
        self.layout.addWidget(self.loop_button)
        self.layout.addWidget(self.custom_pose_button)
        self.layout.addWidget(self.status_label)

        self.layout.addWidget(QLabel('X Coordinate:'))
        self.layout.addWidget(self.x_input)
        self.layout.addWidget(QLabel('Y Coordinate:'))
        self.layout.addWidget(self.y_input)
        self.layout.addWidget(QLabel('Z Coordinate:'))
        self.layout.addWidget(self.z_input)

        self.layout.addWidget(QLabel('Joint 1 Angle:'))
        self.layout.addWidget(self.joint1_input)
        self.layout.addWidget(QLabel('Joint 2 Angle:'))
        self.layout.addWidget(self.joint2_input)
        self.layout.addWidget(QLabel('Joint 3 Angle:'))
        self.layout.addWidget(self.joint3_input)
        self.layout.addWidget(QLabel('Joint 4 Angle:'))
        self.layout.addWidget(self.joint4_input)
        self.layout.addWidget(QLabel('Joint 5 Angle:'))
        self.layout.addWidget(self.joint5_input)
        self.layout.addWidget(QLabel('Joint 6 Angle:'))
        self.layout.addWidget(self.joint6_input)
        self.layout.addWidget(QLabel('Joint 7 Angle:'))
        self.layout.addWidget(self.joint7_input)

        self.layout.addWidget(QLabel('Custom Pose (X, Y, Z, Roll, Pitch, Yaw):'))
        self.layout.addWidget(self.custom_pose_x_input)
        self.layout.addWidget(self.custom_pose_y_input)
        self.layout.addWidget(self.custom_pose_z_input)
        self.layout.addWidget(self.custom_pose_roll_input)
        self.layout.addWidget(self.custom_pose_pitch_input)
        self.layout.addWidget(self.custom_pose_yaw_input)

        # Connect buttons to functions
        self.home_button.clicked.connect(self.home_arm)
        self.move_cartesian_button.clicked.connect(self.move_cartesian)
        self.move_joints_button.clicked.connect(self.move_joints)
        self.loop_button.clicked.connect(self.start_loop)
        self.custom_pose_button.clicked.connect(self.move_custom_pose)

        # Set layout for the window
        self.setLayout(self.layout)

    def home_arm(self):
        """Call the home arm function from home.py."""
        self.status_label.setText('Status: Homing...')
        call_home_service()
        self.status_label.setText('Status: Home Complete')

    def move_cartesian(self):
        """Call the move robot cartesian function from Cartesian.py."""
        self.status_label.setText('Status: Moving to Waypoint...')
        move_robot_cartesian_trajectory()
        self.status_label.setText('Status: Waypoint Reached')

    def move_joints(self):
        """Move the robot joints based on user input using joint.py."""
        try:
            joint_angles = [
                float(self.joint1_input.text()),
                float(self.joint2_input.text()),
                float(self.joint3_input.text()),
                float(self.joint4_input.text()),
                float(self.joint5_input.text()),
                float(self.joint6_input.text()),
                float(self.joint7_input.text())  # Even though the 7th joint may not move
            ]
            self.status_label.setText('Status: Moving Joints...')
            joint_angle_publisher(joint_angles)
            self.status_label.setText('Status: Joints Moved')
        except ValueError:
            self.status_label.setText('Status: Invalid Joint Input')

    def start_loop(self):
        """Start looped movement using loop.py."""
        self.status_label.setText('Status: Starting Loop...')
        loop_main()  # Loop the movements
        self.status_label.setText('Status: Loop Complete')

    def move_custom_pose(self):
        """Move the robot to a custom pose using asd.py."""
        try:
            x = float(self.custom_pose_x_input.text())
            y = float(self.custom_pose_y_input.text())
            z = float(self.custom_pose_z_input.text())
            roll = float(self.custom_pose_roll_input.text())
            pitch = float(self.custom_pose_pitch_input.text())
            yaw = float(self.custom_pose_yaw_input.text())

            self.status_label.setText('Status: Moving Custom Pose...')
            custom_pose_main(x, y, z, roll, pitch, yaw)
            self.status_label.setText('Status: Custom Pose Reached')
        except ValueError:
            self.status_label.setText('Status: Invalid Pose Input')

if __name__ == "__main__":
    rospy.init_node('robot_control_gui')  # Ensure only one init_node is called
    app = QApplication(sys.argv)
    window = RobotControlGUI()
    window.show()
    sys.exit(app.exec_())
