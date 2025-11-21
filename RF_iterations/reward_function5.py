"""reward_function5.py

Iteration 5 — off-track penalty tuning with look-ahead pre-turn braking.

Summary
- Stronger penalties for off-track and pre-turn braking logic (detects a short
    straight followed by a sharp turn ahead and reduces speed before the bend).
    Uses markers for center distance reward shaping and steering restraints.

Key params used
- distance_from_center, all_wheels_on_track, is_offtrack, track_width,
    steering_angle, speed, waypoints, closest_waypoints, heading, progress
"""

import math

def reward_function(params):
   
    # Inputs
    distance_from_center = params["distance_from_center"]
    all_wheels_on_track = params["all_wheels_on_track"]
    is_offtrack = params["is_offtrack"]
    track_width = params["track_width"]
    steering = abs(params["steering_angle"])
    speed = params["speed"]
    waypoints = params["waypoints"]
    i, j = params["closest_waypoints"]
    heading = params["heading"]
    progress = params["progress"] if "progress" in params else 0.0
    steps = params["steps"] if "steps" in params else 1
    if steps <= 0:
        steps = 1
        
    #   Hard fails
    if is_offtrack or not all_wheels_on_track:
        return 1e-3

    # Base reward
    reward = 1.0
    reward += 2.0 * (progress / steps)

    # Centering reward (0 at edge, 1 at center)
    half_w = 0.5 * track_width
    center_ratio = 1.0 - (distance_from_center / half_w)
    if center_ratio < 0.0:
        center_ratio = 0.0
    reward += 0.5 * center_ratio

    # Local track heading and heading error
    dx = waypoints[j][0] - waypoints[i][0]
    dy = waypoints[j][1] - waypoints[i][1]
    track_heading = math.degrees(math.atan2(dy, dx))
    heading_error = abs((track_heading - heading + 180) % 360 - 180)

    if heading_error < 5:
        reward += 0.5
    elif heading_error > 15:
        reward *= 0.7

    # Turn severity from neighboring segments
    n = len(waypoints)
    k = (i - 1) % n
    m = (j + 1) % n

    dx1 = waypoints[i][0] - waypoints[k][0]
    dy1 = waypoints[i][1] - waypoints[k][1]
    h1 = math.degrees(math.atan2(dy1, dx1))

    dx2 = waypoints[m][0] - waypoints[j][0]
    dy2 = waypoints[m][1] - waypoints[j][1]
    h2 = math.degrees(math.atan2(dy2, dx2))

    turn_severity = abs((h2 - h1 + 180) % 360 - 180)

    # Speed gating
    aligned = (heading_error < 5 and steering < 10)
    if turn_severity < 8:
        if aligned:
            reward += 0.35 * speed
    elif turn_severity < 18:
        if speed > 2.3:
            reward *= 0.85
    else:
        if speed > 2.0:
            reward *= 0.75

    # Steering restraint
    if steering > 20:
        reward *= 0.85
    if steering > 25:
        reward *= 0.7

    # Lap bonus
    if progress > 99.0:
        reward += 5.0

    if reward < 1e-3:
        reward = 1e-3
    return float(reward)
