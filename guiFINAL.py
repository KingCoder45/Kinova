#!/usr/bin/env python3

import sys
import rospy
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLineEdit,
    QLabel, QGridLayout, QScrollArea
)
from PyQt5.QtCore import Qt

from kinova_msgs.msg import KinovaPose

from home import call_home_service
from waypt import send_waypoints
from joint4 import move_arm_action_goal
from loop import main as loop_main
from asd import move_custom_pose


class RobotControlGUI(QWidget):

    def __init__(self):
        super().__init__()

        rospy.init_node("robot_control_gui", anonymous=False)

        self.robot_prefix = "j2n6s300"
        self.pose_topic = f"/{self.robot_prefix}_driver/out/cartesian_command"

        self.init_ui()

    # ================= UI =================
    def init_ui(self):
        self.setWindowTitle("Kinova JACO Control Panel")

        # ? Allow resize + maximize
        self.setMinimumSize(600, 600)
        self.resize(900, 800)

        # ========== Scroll Area ==========
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)

        container = QWidget()
        layout = QVBoxLayout(container)

        # ---------- STATUS ----------
        self.status = QLabel("Status: Ready")
        layout.addWidget(self.status)

        # ---------- CURRENT POSE ----------
        layout.addWidget(QLabel("Current Robot Pose"))

        self.current_pose_label = QLabel("X: --  Y: --  Z: --  R: --  P: --  Y: --")
        self.current_pose_label.setAlignment(Qt.AlignLeft)
        layout.addWidget(self.current_pose_label)

        pose_btn = QPushButton("Get Current Pose")
        pose_btn.clicked.connect(self.get_current_pose)
        layout.addWidget(pose_btn)

        # ---------- HOME ----------
        home_btn = QPushButton("Home Arm")
        home_btn.clicked.connect(self.home_arm)
        layout.addWidget(home_btn)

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

        wp_btn = QPushButton("Execute Waypoints")
        wp_btn.clicked.connect(self.execute_waypoints)
        layout.addWidget(wp_btn)

        # ---------- JOINT CONTROL ----------
        layout.addWidget(QLabel("Joint Angles (radians)"))

        joint_grid = QGridLayout()
        self.joint_inputs = []

        for i in range(7):
            joint_grid.addWidget(QLabel(f"Joint {i+1}"), i, 0)
            edit = QLineEdit("0.0")
            self.joint_inputs.append(edit)
            joint_grid.addWidget(edit, i, 1)

        layout.addLayout(joint_grid)

        joint_btn = QPushButton("Move Joints")
        joint_btn.clicked.connect(self.move_joints)
        layout.addWidget(joint_btn)

        # ---------- CUSTOM POSE ----------
        layout.addWidget(QLabel("Custom Pose (meters + degrees)"))

        pose_grid = QGridLayout()
        self.pose_fields = {}

        labels = ["X", "Y", "Z", "Roll", "Pitch", "Yaw"]
        for i, name in enumerate(labels):
            pose_grid.addWidget(QLabel(name), i, 0)
            edit = QLineEdit("0.0")
            self.pose_fields[name] = edit
            pose_grid.addWidget(edit, i, 1)

        layout.addLayout(pose_grid)

        pose_btn = QPushButton("Move Custom Pose")
        pose_btn.clicked.connect(self.move_custom_pose_gui)
        layout.addWidget(pose_btn)

        # ---------- LOOP ----------
        loop_btn = QPushButton("Start Loop")
        loop_btn.clicked.connect(self.start_loop)
        layout.addWidget(loop_btn)

        # ========== Finalize Scroll ==========
        scroll.setWidget(container)

        main_layout = QVBoxLayout(self)
        main_layout.addWidget(scroll)

        self.setLayout(main_layout)

    # ================= CALLBACKS =================
    def get_current_pose(self):
        try:
            pose = rospy.wait_for_message(
                self.pose_topic,
                KinovaPose,
                timeout=2.0
            )

            text = (
                f"X: {pose.X:.3f}  "
                f"Y: {pose.Y:.3f}  "
                f"Z: {pose.Z:.3f}\n"
                f"R: {pose.ThetaX:.3f}  "
                f"P: {pose.ThetaY:.3f}  "
                f"Y: {pose.ThetaZ:.3f}"
            )

            self.current_pose_label.setText(text)
            self.status.setText("Current pose updated")

        except Exception as e:
            self.status.setText(f"Pose read error: {e}")

    def home_arm(self):
        self.status.setText("Homing...")
        call_home_service()
        self.status.setText("Arm Homed")

    def execute_waypoints(self):
        waypoints = [[float(e.text()) for e in row] for row in self.wp_edits]
        self.status.setText("Executing waypoints...")
        send_waypoints(waypoints)
        self.status.setText("Waypoints done")

    def move_joints(self):
        angles = [float(j.text()) for j in self.joint_inputs]
        self.status.setText("Moving joints...")
        move_arm_action_goal(angles)
        self.status.setText("Joints moved")

    def move_custom_pose_gui(self):
        p = {k: float(v.text()) for k, v in self.pose_fields.items()}
        self.status.setText("Moving custom pose...")

        move_custom_pose(
            prefix=self.robot_prefix,
            x=p["X"],
            y=p["Y"],
            z=p["Z"],
            roll=p["Roll"],
            pitch=p["Pitch"],
            yaw=p["Yaw"],
            unit="degree",
            relative=False
        )

        self.status.setText("Custom pose reached")

    def start_loop(self):
        self.status.setText("Running loop...")
        loop_main()
        self.status.setText("Loop complete")


# ================= MAIN =================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    gui = RobotControlGUI()
    gui.show()
    sys.exit(app.exec_())
