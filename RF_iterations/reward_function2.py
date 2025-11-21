"""reward_function2.py

Iteration 2 — waypoint proximity & alignment shaping.

Summary
- Rewards staying close to the track center and rewards heading alignment to the
    local track direction. Includes per-step progress and speed incentives when
    aligned. Hard-fails on off-track or missing wheels.

Key params used
- all_wheels_on_track, is_offtrack, distance_from_center, track_width,
    steering_angle, speed, waypoints, closest_waypoints, heading, progress, steps
"""

import math

def reward_function(params):
    
        # Input paramaters
    all_wheels_on_track = params["all_wheels_on_track"]
    is_offtrack = params["is_offtrack"]
    distance_from_center = params["distance_from_center"]
    track_width = params["track_width"]
    steering = abs(params["steering_angle"])
    speed = params["speed"]
    waypoints = params["waypoints"]
    closest_wp = params["closest_waypoints"]  # [prev, next]
    heading = params["heading"]
    progress = params.get("progress", 0.0)
    steps = max(params.get("steps", 1), 1)

    # Hard fails
    if is_offtrack or not all_wheels_on_track:
        return 1e-3

    # Base reward
    reward = 1.0

    # Steady progress per step
    reward += 2.0 * (progress / steps)

    # Distance from center (normalized)
    half_width = 0.5 * track_width
    center_ratio = max(0.0, 1.0 - (distance_from_center / half_width))  # 1 at center, 0 at edge
    reward += 0.5 * center_ratio

    # Heading alignment to local track direction
    prev = waypoints[closest_wp[0]]
    nxt = waypoints[closest_wp[1]]
    # Calculate the direction in radius, arctan2(dy, dx), the result is (-pi, pi) in radians
    track_direction = math.atan2(nxt[1] - prev[1], nxt[0] - prev[0])
    
    #convert to degrees
    track_direction = math.degrees(track_direction)
    
    # Smallest signed angle diff
    heading_error = abs((track_direction - heading + 180) % 360 - 180)

    if heading_error < 5:
        reward += 0.5
    elif heading_error > 15:
        reward *= 0.7

    # Speed: reward for speed only when aligned; otherwise reduce reward 
    aligned = (heading_error < 5 and steering < 10)
    if aligned:
        reward += 0.3 * speed     # straight-ish and stable -> go quicker
    else:
        if speed > 2.2:           # too quick while misaligned/turning -> reduce
            reward *= 0.8

    # Steering restraint -> discourage big corrections
    if steering > 20:
        reward *= 0.85            # gentle penalty
    if steering > 25:
        reward *= 0.7             # stronger for near-max turns

    # Lap completion bonus
    if progress > 99.0:
        reward += 5.0

    return float(max(reward, 1e-3))
