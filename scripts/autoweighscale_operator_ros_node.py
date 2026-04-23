#!/usr/bin/env python
# -*- coding: utf-8 -*-

import rospy
from autoweighscale_control.autoweighscale_operator_ros import AutoWeighScaleOperatorROS


def main():
    rospy.init_node('autoweighscale_operator_node', anonymous=True)

    # Generate instance
    aws_operator = AutoWeighScaleOperatorROS()

    # Run
    rospy.spin()


if __name__ == '__main__':
    main()
