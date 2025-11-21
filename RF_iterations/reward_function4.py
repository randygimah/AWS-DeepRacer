"""reward_function4.py

Iteration 4 — combined waypoint + speed shaping.

Summary
- Combines distance-from-center shaping, heading alignment, and speed gating
    based on turn severity. Keeps per-step progress reward and lap completion
    bonus. Hard-fails on off-track.

Key params used
- distance_from_center, track_width, all_wheels_on_track, is_offtrack,
    steering_angle, speed, waypoints, closest_waypoints, heading, progress, steps
"""

import math

def reward_function(params):
  
    distance_from_center = params["distance_from_center"]
    track_width = params["track_width"]
    all_wheels_on_track = params["all_wheels_on_track"]
    is_offtrack = params["is_offtrack"]
    steering = abs(params["steering_angle"])
    speed = params["speed"]
    waypoints = params["waypoints"]
    i, j = params["closest_waypoints"]
    heading = params["heading"]
    progress = params.get("progress", 0.0)
    steps = max(params.get("steps", 1), 1)
    
      # Hard fails
    if is_offtrack or not all_wheels_on_track:
        return 1e-3

    reward = 1.0
    reward += 2.0 * (progress / steps)

    half_w = 0.5 * track_width
    center_ratio = max(0.0, 1.0 - (distance_from_center / half_w))
    reward += 0.5 * center_ratio

    # Local track direction at current spot (for heading error)
    dx = waypoints[j][0] - waypoints[i][0]
    dy = waypoints[j][1] - waypoints[i][1]
    track_dir = math.degrees(math.atan2(dy, dx))
    heading_error = abs((track_dir - heading + 180) % 360 - 180)

    if heading_error < 5:
        reward += 0.5
    elif heading_error > 15:
        reward *= 0.7

    # Turn severity from neighboring segments
    n = len(waypoints)
    k = (i - 1) % n
    l = (j + 1) % n

    def seg_dir(a, b):
        return math.degrees(math.atan2(waypoints[b][1] - waypoints[a][1],
                                       waypoints[b][0] - waypoints[a][0]))

    dir_prev = seg_dir(k, i)
    dir_next = seg_dir(j, l)
    turn_severity = abs((dir_next - dir_prev + 180) % 360 - 180)

    # Speed gating
    aligned = (heading_error < 5 and steering < 10)
    straightish = (turn_severity < 8)
    medium_turn = (8 <= turn_severity < 18)

    if aligned and straightish:
        reward += 0.35 * speed
    elif medium_turn:
        if speed > 2.3:
            reward *= 0.85
    else:  # sharp
        if speed > 2.0:
            reward *= 0.75

    # Steering restraint
    if steering > 20:
        reward *= 0.85
    if steering > 25:
        reward *= 0.7

    if progress > 99.0:
        reward += 5.0

    return float(max(reward, 1e-3))
