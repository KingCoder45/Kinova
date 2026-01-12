#!/usr/bin/env python3

import sys
import rospy
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QLineEdit, QGridLayout, QVBoxLayout
)

from home import call_home_service
from joint4 import move_arm_action_goal
from waypt import send_waypoints


class RobotGUI(QWidget):

    def __init__(self):
        super().__init__()

        # ? ONE ROS NODE ONLY
        rospy.init_node("robot_control_gui", anonymous=False)

        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Kinova JACO Control GUI")
        self.setGeometry(200, 100, 650, 700)

        layout = QVBoxLayout()

        self.status = QLabel("Status: Ready")
        layout.addWidget(self.status)

        # ---------- HOME ----------
        btn_home = QPushButton("Home Arm")
        btn_home.clicked.connect(self.home_arm)
        layout.addWidget(btn_home)

        # ---------- JOINT CONTROL ----------
        layout.addWidget(QLabel("Joint Angles (rad):"))

        self.joint_edits = []
        joint_grid = QGridLayout()

        for i in range(7):
            joint_grid.addWidget(QLabel(f"Joint {i+1}"), i, 0)
            edit = QLineEdit("0.0")
            self.joint_edits.append(edit)
            joint_grid.addWidget(edit, i, 1)

        layout.addLayout(joint_grid)

        btn_joint = QPushButton("Move Joints")
        btn_joint.clicked.connect(self.move_joints)
        layout.addWidget(btn_joint)

        # ---------- WAYPOINTS ----------
        layout.addWidget(QLabel("6 Cartesian Waypoints"))

        self.wp_edits = []
        wp_grid = QGridLayout()
        headers = ["X", "Y", "Z", "Roll", "Pitch", "Yaw"]

        for c, h in enumerate(headers):
            wp_grid.addWidget(QLabel(h), 0, c)

        for r in range(6):
            row = []
            for c in range(6):
                edit = QLineEdit("0.0")
                wp_grid.addWidget(edit, r + 1, c)
                row.append(edit)
            self.wp_edits.append(row)

        layout.addLayout(wp_grid)

        btn_wp = QPushButton("Execute Waypoints")
        btn_wp.clicked.connect(self.execute_waypoints)
        layout.addWidget(btn_wp)

        self.setLayout(layout)

    # ================= CALLBACKS =================

    def home_arm(self):
        try:
            self.status.setText("Homing arm...")
            call_home_service()
            self.status.setText("Arm homed")
        except Exception as e:
            self.status.setText(f"Home error: {e}")

    def move_joints(self):
        try:
            angles = [float(e.text()) for e in self.joint_edits]
            self.status.setText("Moving joints...")
            move_arm_action_goal(angles)
            self.status.setText("Joints moved")
        except Exception as e:
            self.status.setText(f"Joint error: {e}")

    def execute_waypoints(self):
        try:
            waypoints = []
            for row in self.wp_edits:
                wp = [float(e.text()) for e in row]
                waypoints.append(wp)

            self.status.setText("Sending waypoints...")
            send_waypoints(waypoints)
            self.status.setText("Waypoints executed")

        except Exception as e:
            self.status.setText(f"Waypoint error: {e}")


# ================= MAIN =================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = RobotGUI()
    gui.show()
    sys.exit(app.exec_())
