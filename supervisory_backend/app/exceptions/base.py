class AppException(Exception):
    """
    Application exception class for all exceptions in the project.
    """
    def __init__(self, message: str):
      self.message = message
      super().__init__(message)

class RobotAgentNotRegisteredException(AppException):
    """
    Raised when a robot agent is not registered in the fleet, and communication is attempted with it.
    """
    def __init__(self, robot_id: str):
      self.robot_id = robot_id
      super().__init__(f"Robot agent {robot_id} is not registered in the fleet.")

class RobotAgentNotConnectedException(AppException):
    """
    Raised when a robot agent is registered in the fleet, but is not connected and communication is attempted with it, or was disconnected from the fleet during communication.
    """
    def __init__(self, robot_id: str):
      self.robot_id = robot_id
      super().__init__(f"Robot agent {robot_id} is not currently connected or was disconnected from the fleet during communication.")