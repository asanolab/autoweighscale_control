#!/usr/bin/env python
# -*- coding: utf-8 -*-

from __future__ import print_function
import rospy
import time
from std_msgs.msg import Bool
from std_msgs.msg import UInt16
from std_msgs.msg import Float32


# auto weigh scale operation via ROS msg
class AutoWeighScaleOperatorROS(object):
    def __init__(self):
        self.rate = rospy.Rate(10)
        self.is_weighing = False
        self.is_weighing_finished = False
        self.is_bucket_open = False
        self.zero_correction_after_weighing_flag = False
        self.bucket_open_after_weighing_flag = False
        self.current_weight = 0.0  # [g]
        self.target_weight = 0.0   # [g]

        # publisher
        self.pub_in_operation                   = rospy.Publisher('/autoweighscale/write/in_operation', Bool, queue_size=1)
        self.pub_bucket_open                    = rospy.Publisher('/autoweighscale/write/bucket_open', Bool, queue_size=1)
        self.pub_zero_correction_after_weighing = rospy.Publisher('/autoweighscale/write/zero_correction_after_weighing', Bool, queue_size=1)
        self.pub_bucket_open_after_weighing     = rospy.Publisher('/autoweighscale/write/bucket_open_after_weighing', Bool, queue_size=1)

        self.pub_complete       = rospy.Publisher('/autoweighscale_operator/complete_auto_weigh', Bool, queue_size=1)
        self.pub_is_weighing    = rospy.Publisher('/autoweighscale_operator/is_weighing', Bool, queue_size=1)
        self.pub_current_weight = rospy.Publisher('/autoweighscale_operator/current_weight', Float32, queue_size=1)
        self.pub_target_weight  = rospy.Publisher('/autoweighscale_operator/target_weight', Float32, queue_size=1)

        # subscriber
        rospy.Subscriber('/autoweighscale/read/is_weighing',                    Bool, self.is_weighing_cb, queue_size=1)
        rospy.Subscriber('/autoweighscale/read/is_weighing_finished',           Bool, self.is_weighing_finished_cb, queue_size=1)
        rospy.Subscriber('/autoweighscale/read/is_bucket_open',                 Bool, self.is_bucket_open_cb, queue_size=1)
        rospy.Subscriber('/autoweighscale/read/zero_correction_after_weighing', Bool, self.zero_correction_after_weighing_cb, queue_size=1)
        rospy.Subscriber('/autoweighscale/read/bucket_open_after_weighing',     Bool, self.bucket_open_after_weighing_cb, queue_size=1)
        rospy.Subscriber('/autoweighscale/read/current_weight_raw', UInt16, self.current_weight_raw_cb, queue_size=1)
        rospy.Subscriber('/autoweighscale/read/target_weight_raw',  UInt16, self.target_weight_raw_cb, queue_size=1)

        rospy.Subscriber('/autoweighscale_operator/start_auto_weigh',         Bool, self.start_auto_weigh_cb, queue_size=1)
        rospy.Subscriber('/autoweighscale_operator/start_auto_weigh_oneshot', Bool, self.start_auto_weigh_oneshot_cb, queue_size=1)
        rospy.Subscriber('/autoweighscale_operator/stop_auto_weigh',          Bool, self.stop_auto_weigh_cb, queue_size=1)
        rospy.Subscriber('/autoweighscale_operator/bucket_open',              Bool, self.bucket_open_cb, queue_size=1)

        time.sleep(0.5)  # wait for pub/sub register


    # callback
    def is_weighing_cb(self, cb_msg):
        self.is_weighing = cb_msg.data

        pub_msg = Bool(data=self.is_weighing)
        self.pub_is_weighing.publish(pub_msg)


    def is_weighing_finished_cb(self, cb_msg):
        self.is_weighing_finished = cb_msg.data

        pub_msg = Bool(data=self.is_weighing_finished)
        self.pub_complete.publish(pub_msg)


    def is_bucket_open_cb(self, msg):
        self.is_bucket_open = msg.data


    def zero_correction_after_weighing_cb(self, msg):
        self.zero_correction_after_weighing_flag = msg.data


    def bucket_open_after_weighing_cb(self, msg):
        self.bucket_open_after_weighing_flag = msg.data


    def current_weight_raw_cb(self, cb_msg):
        current_weight_raw = cb_msg.data
        if (current_weight_raw > 10000):  # digit error check
            current_weight_raw = 0.0
        self.current_weight = current_weight_raw / 100.0  # convert to [g]

        pub_msg = Float32(data=self.current_weight)
        self.pub_current_weight.publish(pub_msg)


    def target_weight_raw_cb(self, cb_msg):
        self.target_weight = cb_msg.data / 100.0  # convert to [g]

        pub_msg = Float32(data=self.target_weight)
        self.pub_target_weight.publish(pub_msg)


    def start_auto_weigh_cb(self, msg):
        if msg.data:
            self.start_operation()


    def start_auto_weigh_oneshot_cb(self, msg):
        if msg.data:
            self.start_auto_weigh_oneshot()


    def stop_auto_weigh_cb(self, msg):
        if msg.data:
            self.stop_operation()


    def bucket_open_cb(self, cb_msg):
        if cb_msg.data:
            pub_msg = Bool(data=True)
            self.pub_bucket_open.publish(pub_msg)


    # functions
    def start_operation(self):
        rospy.loginfo('Start weighing')
        msg = Bool(data=True)
        self.pub_in_operation.publish(msg)


    def stop_operation(self):
        rospy.loginfo('Stop weighing')
        msg = Bool(data=False)

        for i in range(10):
            self.pub_in_operation.publish(msg)
            rospy.loginfo('Publishing')
            self.rate.sleep()


    def start_auto_weigh_oneshot(self):
        rospy.loginfo('Executing auto_weigh_oneshot')
        self.start_operation()

        # フラグがonになるタイミングをチェック
        # 値はバックグラウンドで更新され続ける(rospyの仕様)
        while not self.is_weighing_finished:
            rospy.loginfo('Weighing')
            time.sleep(1)  # 3 sec だとflag onのタイミングを逃してしまう.

        self.stop_operation()


    def bucket_open_after_weighing_on(self):
        msg = Bool(data=True)
        self.pub_bucket_open_after_weighing.publish(msg)


    def bucket_open_after_weighing_off(self):
        msg = Bool(data=False)
        self.pub_bucket_open_after_weighing.publish(msg)


    def get_current_weight(self):
        return self.current_weight
