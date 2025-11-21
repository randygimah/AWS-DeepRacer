"""reward_function8.py

Iteration 8 — final tuned version.

Summary
- Final combination of waypoint-centering, marker-based distance shaping,
  look-ahead turn severity, steering restraint, and pre-turn braking. Includes
  an aggressive lap-completion bonus. This version was tuned to reduce off-track
  events and improve lap stability.

Key params used
- distance_from_center, all_wheels_on_track, is_offtrack, track_width,
  steering_angle, speed, waypoints, closest_waypoints, heading, progress, steps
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
        
    # Hard fails
    if is_offtrack or not all_wheels_on_track:
        return 1e-3

    # Base + progress
    reward = 1.0
    reward += 2.0 * (progress / steps)

    # Centering
    half_w = 0.5 * track_width
    center_ratio = 1.0 - (distance_from_center / half_w)
    if center_ratio < 0.0:
        center_ratio = 0.0
    reward += 0.5 * center_ratio
    
    # Calculate 3 markers that are at varying distances away from the center line
    marker_1 = 0.1 * track_width
    marker_2 = 0.25 * track_width
    marker_3 = 0.5 * track_width
    
    # Give higher reward if the car is closer to center line and vice versa
    if distance_from_center <= marker_1:
        reward = 1.0
    elif distance_from_center <= marker_2:
        reward = 0.5
    elif distance_from_center <= marker_3:
        reward = 0.1
    else:
        reward = 1e-3  # likely crashed/ close to off track

    # Local heading error
    dx = waypoints[j][0] - waypoints[i][0]
    dy = waypoints[j][1] - waypoints[i][1]
    th_now = math.degrees(math.atan2(dy, dx))
    heading_err = abs((th_now - heading + 180) % 360 - 180)

    if heading_err < 5:
        reward += 0.5
    elif heading_err > 12: 
        reward *= 0.7

    # Turn severity (now + short look-ahead)
    n = len(waypoints)
    k = (i - 1) % n
    m = (j + 1) % n
    m2 = (j + 2) % n

    dx1 = waypoints[i][0] - waypoints[k][0]
    dy1 = waypoints[i][1] - waypoints[k][1]
    h1 = math.degrees(math.atan2(dy1, dx1))

    dx2 = waypoints[m][0] - waypoints[j][0]
    dy2 = waypoints[m][1] - waypoints[j][1]
    h2 = math.degrees(math.atan2(dy2, dx2))

    dx3 = waypoints[m2][0] - waypoints[m][0]
    dy3 = waypoints[m2][1] - waypoints[m][1]
    h3 = math.degrees(math.atan2(dy3, dx3))

    sev_now = abs((h2 - h1 + 180) % 360 - 180)
    sev_ahead = abs((h3 - h2 + 180) % 360 - 180)
    turn_sev = sev_now if sev_now > sev_ahead else sev_ahead  # be cautious
    
    #Identify the short straight into sharp-turn pattern
    straight_now = sev_now < 6
    sharp_soon = (sev_ahead >=16) #tighten this to about 18 if its still. slipping. Was 16 before
    pre_turn_zone = straight_now and sharp_soon

    # Speed gating with look-ahead
    aligned = (heading_err < 5 and steering < 10)
    if pre_turn_zone:
        #brake before the sharp bend
        if speed > 2.0: #reduce this to 1.8 if its still slipping. Was 2 before
            reward *= 0.7
        # reward += 0.1 * center_ratio
        reward += 0.1 * marker_1
            
    elif turn_sev < 6:
        if aligned:
            reward += 0.42 * speed     # push straights a bit more
    elif turn_sev < 14:
        if speed > 2.1:
            reward *= 0.85             # mid turns: cap mid speed
        # reward += 0.1 * center_ratio   # keep stable line
        reward += 0.1 * marker_1
    else:
        if speed > 1.9:
            reward *= 0.68              # sharp turns: strong slow-down
        # reward += 0.15 * center_ratio
        reward += 0.15 * marker_1

    # Steering restraint
    if steering > 20:
        reward *= 0.8
    if steering > 24:
        reward *= 0.65

    # Lap bonus
    if progress == 100:
        reward += 100.0

    if reward < 1e-3:
        reward = 1e-3
    return float(reward)
