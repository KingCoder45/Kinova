#!/usr/bin/env python3
import sys
import rospy
from kinova_msgs.msg import PoseVelocity
from kinova_msgs.srv import HomeArm  # Import the HomeArm service
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QSlider, QLineEdit, QFormLayout
from PyQt5.QtCore import Qt
from geometry_msgs.msg import Point, Quaternion
import math
import actionlib
from kinova_msgs.msg import ArmPoseAction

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

# Action Client for arm movements
action_address = f'/j2n6s300_driver/pose_action/tool_pose'
client = actionlib.SimpleActionClient(action_address, ArmPoseAction)

# Waypoints for loop movement (initial empty waypoints list)
waypoints = []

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
    goal = ArmPoseGoal()  # Use ArmPoseGoal from kinova_msgs
    goal.pose.header = std_msgs.msg.Header(frame_id="j2n6s300_link_base")  # Update with your arm's frame_id
    goal.pose.pose.position = Point(x=target_x, y=target_y, z=target_z)
    goal.pose.pose.orientation = Quaternion(x=q[0], y=q[1], z=q[2], w=q[3])

    client.send_goal(goal)
    client.wait_for_result()

def call_home_service():
    """Home the arm."""
    rospy.wait_for_service('/j2n6s300_driver/in/home_arm')
    try:
        home_arm_service = rospy.ServiceProxy('/j2n6s300_driver/in/home_arm', HomeArm)  # Correct service call
        home_arm_service()  # Call the service
        rospy.loginfo("Home arm service successfully called.")
    except rospy.ServiceException as e:
        rospy.logerr(f"Service call failed: {e}")

def get_current_pose():
    """Fetch current pose of the robot."""
    topic = '/j2n6s300_driver/out/cartesian_command'
    try:
        data = rospy.wait_for_message(topic, kinova_msgs.msg.KinovaPose, timeout=2.0)
        return data.pose.position
    except rospy.ROSException:
        print("Error: Could not read current pose.")
        return None

class RobotControlGUI(QWidget):
    def __init__(self):
        super().__init__()

        self.initUI()

    def initUI(self):
        # Set up the layout
        self.setWindowTitle('Robot Control GUI')
        layout = QVBoxLayout()

        # Create buttons for movement control
        self.homeButton = QPushButton('Home Arm')
        self.moveForwardButton = QPushButton('Move Forward')
        self.moveBackwardButton = QPushButton('Move Backward')
        self.moveLeftButton = QPushButton('Move Left')
        self.moveRightButton = QPushButton('Move Right')
        self.moveUpButton = QPushButton('Move Up')
        self.moveDownButton = QPushButton('Move Down')
        self.rotateClockwiseButton = QPushButton('Rotate Clockwise')
        self.rotateCounterClockwiseButton = QPushButton('Rotate Counterclockwise')
        self.startLoopButton = QPushButton('Start Loop')
        self.getCurrentPoseButton = QPushButton('Get Current Pose')
        self.addWaypointButton = QPushButton('Add Waypoint')

        # Labels for status
        self.statusLabel = QLabel('Velocity: (0, 0, 0)', self)
        self.poseLabel = QLabel('Current Pose: Not available')
        self.waypointsLabel = QLabel('Waypoints: Not available')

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

        # Input fields for waypoint data (x, y, z, roll, pitch, yaw)
        self.waypointXInput = QLineEdit(self)
        self.waypointYInput = QLineEdit(self)
        self.waypointZInput = QLineEdit(self)
        self.waypointRollInput = QLineEdit(self)
        self.waypointPitchInput = QLineEdit(self)
        self.waypointYawInput = QLineEdit(self)

        # Layout for waypoint input form
        waypointFormLayout = QFormLayout()
        waypointFormLayout.addRow("X:", self.waypointXInput)
        waypointFormLayout.addRow("Y:", self.waypointYInput)
        waypointFormLayout.addRow("Z:", self.waypointZInput)
        waypointFormLayout.addRow("Roll:", self.waypointRollInput)
        waypointFormLayout.addRow("Pitch:", self.waypointPitchInput)
        waypointFormLayout.addRow("Yaw:", self.waypointYawInput)

        # Connect buttons to functions
        self.homeButton.clicked.connect(self.home_arm)
        self.moveForwardButton.clicked.connect(self.move_forward)
        self.moveBackwardButton.clicked.connect(self.move_backward)
        self.moveLeftButton.clicked.connect(self.move_left)
        self.moveRightButton.clicked.connect(self.move_right)
        self.moveUpButton.clicked.connect(self.move_up)
        self.moveDownButton.clicked.connect(self.move_down)
        self.rotateClockwiseButton.clicked.connect(self.rotate_clockwise)
        self.rotateCounterClockwiseButton.clicked.connect(self.rotate_counter_clockwise)
        self.startLoopButton.clicked.connect(self.start_loop)
        self.getCurrentPoseButton.clicked.connect(self.get_current_pose)
        self.addWaypointButton.clicked.connect(self.add_waypoint)

        # Connect sliders to functions
        self.velocitySliderX.valueChanged.connect(self.update_velocity)
        self.velocitySliderY.valueChanged.connect(self.update_velocity)
        self.velocitySliderZ.valueChanged.connect(self.update_velocity)

        # Add all widgets to layout
        layout.addWidget(self.homeButton)
        layout.addWidget(self.moveForwardButton)
        layout.addWidget(self.moveBackwardButton)
        layout.addWidget(self.moveLeftButton)
        layout.addWidget(self.moveRightButton)
        layout.addWidget(self.moveUpButton)
        layout.addWidget(self.moveDownButton)
        layout.addWidget(self.rotateClockwiseButton)
        layout.addWidget(self.rotateCounterClockwiseButton)
        layout.addWidget(self.startLoopButton)
        layout.addWidget(self.getCurrentPoseButton)
        layout.addWidget(self.addWaypointButton)
        layout.addWidget(self.statusLabel)
        layout.addWidget(self.poseLabel)
        layout.addWidget(self.waypointsLabel)
        layout.addLayout(waypointFormLayout)
        layout.addWidget(self.velocitySliderX)
        layout.addWidget(self.velocitySliderY)
        layout.addWidget(self.velocitySliderZ)

        self.setLayout(layout)

    def home_arm(self):
        """Home the arm."""
        self.statusLabel.setText('Status: Homing...')
        call_home_service()
        self.statusLabel.setText('Status: Arm Home Complete')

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

    def start_loop(self):
        self.statusLabel.setText('Status: Loop Started')
        for point in waypoints:
            q = EulerXYZ2Quaternion(point['rpy'])
            move_arm_to_position(client, point['x'], point['y'], point['z'], q, len(waypoints))
        self.statusLabel.setText('Status: Loop Complete')

    def get_current_pose(self):
        pose = get_current_pose()
        if pose:
            self.poseLabel.setText(f'Current Pose: ({pose.x}, {pose.y}, {pose.z})')

    def add_waypoint(self):
        # Get user input for the new waypoint
        x = float(self.waypointXInput.text())
        y = float(self.waypointYInput.text())
        z = float(self.waypointZInput.text())
        roll = float(self.waypointRollInput.text())
        pitch = float(self.waypointPitchInput.text())
        yaw = float(self.waypointYawInput.text())

        # Add the waypoint to the list
        waypoints.append({'x': x, 'y': y, 'z': z, 'rpy': [roll, pitch, yaw]})
        self.waypointsLabel.setText(f'Waypoints: {len(waypoints)} added')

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


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = RobotControlGUI()
    ex.show()
    sys.exit(app.exec_())
