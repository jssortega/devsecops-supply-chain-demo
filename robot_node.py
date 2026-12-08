import rclpy
import humanize
from rclpy.node import Node

rclpy.init()

node = Node('supply_chain_demo')
node.get_logger().info('Supply chain demo')
node.get_logger().info(humanize.intcomma(1000))

node.destroy_node()
rclpy.shutdown()
