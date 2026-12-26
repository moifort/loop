"""LeRobot imports every installed package named `lerobot_robot_*`: this one makes `nano_s` known to its commands."""

from lerobot.robots.lekiwi import LeKiwiClient

from nano_s.robot import NanoS, NanoSCommande, NanoSCommandeConfig, NanoSConfig

__all__ = ["NanoS", "NanoSCommande", "NanoSCommandeConfig", "NanoSConfig"]

if not hasattr(LeKiwiClient, "cameras"):  # LeRobot 0.7.1: lerobot-record counts `robot.cameras`, its network client has none
    LeKiwiClient.cameras = property(lambda self: self.config.cameras)
