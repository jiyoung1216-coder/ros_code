#!/usr/bin/env python3
import time

from gz.transport13 import Node
from gz.msgs10.laserscan_pb2 import LaserScan
from gz.msgs10.twist_pb2 import Twist

# --- 파라미터 ---
SCAN_TOPIC   = "/lidar" 
CMDVEL_TOPIC = "/cmd_vel" 
MIN_DIST     = 0.8    # 회피 임계값 [m]
LIN_FWD      = 0.3    # 전진 속도 [m/s]
ANG_TURN     = 0.8    # 회전 속도 [rad/s]

node = Node()
pub  = node.advertise(CMDVEL_TOPIC, Twist)

def scan_cb(msg: LaserScan):
    # 가장 가까운 거리 계산
    rngs = msg.ranges
    min_r = min(rngs) if len(rngs) > 0 else float("inf")

    # 간단한 룰: 가까우면 제자리 회전, 아니면 전진
    tw = Twist()
    if min_r < MIN_DIST:
        tw.linear.x  = 0.0
        tw.angular.z = ANG_TURN
    else:
        tw.linear.x  = LIN_FWD
        tw.angular.z = 0.0

    ok = pub.publish(tw)
    if not ok:
        print("WARN: publish() failed")

def main():
    # LaserScan 구독 시작
    if node.subscribe(LaserScan, SCAN_TOPIC, scan_cb):
        print(f"Subscribed to LaserScan: {SCAN_TOPIC}")
    else:
        print(f"ERROR: failed to subscribe {SCAN_TOPIC}")
        return

    # 루프 유지
    try:
        while True:
            time.sleep(0.02)
    except KeyboardInterrupt:
        pass
    print("Shutting down")

if __name__ == "__main__":
    main()