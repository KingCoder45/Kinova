#!/usr/bin/env python3

import sys
import rospy
from kinova_msgs.msg import PoseVelocity
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QSlider
from PyQt5.QtCore import Qt

# Initialize ROS node
rospy.init_node('robot_control_gui', anonymous=True)

# Create a publisher for the Cartesian velocity
cartesian_velocity_pub = rospy.Publisher('/j2n6s300_driver/in/cartesian_velocity', PoseVelocity, queue_size=10)

# Create a PoseVelocity message for velocity commands
cmd = PoseVelocity()

# Set initial velocities to zero
cmd.twist_linear_x = 0.0
cmd.twist_linear_y = 0.0
cmd.twist_linear_z = 0.0
cmd.twist_angular_x = 0.0
cmd.twist_angular_y = 0.0
cmd.twist_angular_z = 0.0

class RobotControlGUI(QWidget):
    def __init__(self):
        super().__init__()

        self.initUI()

    def initUI(self):
        # Set up the layout
        self.setWindowTitle('Robot Control GUI')
        layout = QVBoxLayout()

        # Add buttons for movement control
        self.forwardButton = QPushButton('Move Forward', self)
        self.backwardButton = QPushButton('Move Backward', self)
        self.leftButton = QPushButton('Move Left', self)
        self.rightButton = QPushButton('Move Right', self)
        self.upButton = QPushButton('Move Up', self)
        self.downButton = QPushButton('Move Down', self)
        self.rotateClockwiseButton = QPushButton('Rotate Clockwise', self)
        self.rotateCounterClockwiseButton = QPushButton('Rotate Counterclockwise', self)

        # Add a label for feedback
        self.statusLabel = QLabel('Velocity: (0, 0, 0)', self)

        # Add sliders to control velocity
        self.velocitySliderX = QSlider(Qt.Horizontal, self)
        self.velocitySliderY = QSlider(Qt.Horizontal, self)
        self.velocitySliderZ = QSlider(Qt.Horizontal, self)

        # Set slider ranges and initial positions
        self.velocitySliderX.setRange(-100, 100)
        self.velocitySliderY.setRange(-100, 100)
        self.velocitySliderZ.setRange(-100, 100)
        self.velocitySliderX.setValue(0)
        self.velocitySliderY.setValue(0)
        self.velocitySliderZ.setValue(0)

        # Connect buttons to functions
        self.forwardButton.clicked.connect(self.move_forward)
        self.backwardButton.clicked.connect(self.move_backward)
        self.leftButton.clicked.connect(self.move_left)
        self.rightButton.clicked.connect(self.move_right)
        self.upButton.clicked.connect(self.move_up)
        self.downButton.clicked.connect(self.move_down)
        self.rotateClockwiseButton.clicked.connect(self.rotate_clockwise)
        self.rotateCounterClockwiseButton.clicked.connect(self.rotate_counter_clockwise)

        # Connect sliders to functions
        self.velocitySliderX.valueChanged.connect(self.update_velocity)
        self.velocitySliderY.valueChanged.connect(self.update_velocity)
        self.velocitySliderZ.valueChanged.connect(self.update_velocity)

        # Add all widgets to layout
        layout.addWidget(self.forwardButton)
        layout.addWidget(self.backwardButton)
        layout.addWidget(self.leftButton)
        layout.addWidget(self.rightButton)
        layout.addWidget(self.upButton)
        layout.addWidget(self.downButton)
        layout.addWidget(self.rotateClockwiseButton)
        layout.addWidget(self.rotateCounterClockwiseButton)
        layout.addWidget(self.statusLabel)
        layout.addWidget(self.velocitySliderX)
        layout.addWidget(self.velocitySliderY)
        layout.addWidget(self.velocitySliderZ)

        self.setLayout(layout)

    def move_forward(self):
        cmd.twist_linear_x = 1.0
        cmd.twist_linear_y = 0.0
        cmd.twist_linear_z = 0.0
        cmd.twist_angular_z = 0.0
        cartesian_velocity_pub.publish(cmd)
        self.update_status()

    def move_backward(self):
        cmd.twist_linear_x = -1.0
        cmd.twist_linear_y = 0.0
        cmd.twist_linear_z = 0.0
        cmd.twist_angular_z = 0.0
        cartesian_velocity_pub.publish(cmd)
        self.update_status()

    def move_left(self):
        cmd.twist_linear_x = 0.0
        cmd.twist_linear_y = 1.0
        cmd.twist_linear_z = 0.0
        cmd.twist_angular_z = 0.0
        cartesian_velocity_pub.publish(cmd)
        self.update_status()

    def move_right(self):
        cmd.twist_linear_x = 0.0
        cmd.twist_linear_y = -1.0
        cmd.twist_linear_z = 0.0
        cmd.twist_angular_z = 0.0
        cartesian_velocity_pub.publish(cmd)
        self.update_status()

    def move_up(self):
        cmd.twist_linear_x = 0.0
        cmd.twist_linear_y = 0.0
        cmd.twist_linear_z = 1.0
        cmd.twist_angular_z = 0.0
        cartesian_velocity_pub.publish(cmd)
        self.update_status()

    def move_down(self):
        cmd.twist_linear_x = 0.0
        cmd.twist_linear_y = 0.0
        cmd.twist_linear_z = -1.0
        cmd.twist_angular_z = 0.0
        cartesian_velocity_pub.publish(cmd)
        self.update_status()

    def rotate_clockwise(self):
        cmd.twist_linear_x = 0.0
        cmd.twist_linear_y = 0.0
        cmd.twist_linear_z = 0.0
        cmd.twist_angular_z = -1.0
        cartesian_velocity_pub.publish(cmd)
        self.update_status()

    def rotate_counter_clockwise(self):
        cmd.twist_linear_x = 0.0
        cmd.twist_linear_y = 0.0
        cmd.twist_linear_z = 0.0
        cmd.twist_angular_z = 1.0
        cartesian_velocity_pub.publish(cmd)
        self.update_status()

    def update_velocity(self):
        # Update velocities based on slider values
        cmd.twist_linear_x = self.velocitySliderX.value() / 100.0
        cmd.twist_linear_y = self.velocitySliderY.value() / 100.0
        cmd.twist_linear_z = self.velocitySliderZ.value() / 100.0
        cartesian_velocity_pub.publish(cmd)
        self.update_status()

    def update_status(self):
        # Update the status label with current velocities
        self.statusLabel.setText(f'Velocity: ({cmd.twist_linear_x}, {cmd.twist_linear_y}, {cmd.twist_linear_z})')

def main():
    app = QApplication(sys.argv)
    ex = RobotControlGUI()
    ex.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
