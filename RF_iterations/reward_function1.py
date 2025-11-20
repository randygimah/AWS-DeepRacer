def reward_function(params):
    '''
   {
        "all_wheels_on_track": Boolean,    # flag to indicate if the vehicle is on the track
        "is_offtrack":Boolean,          #boolean flag to indicate whether the vehicle has gone off track
        "x": float,                        # vehicle's x-coordinate in meters
        "y": float,                        # vehicle's y-coordinate in meters
        "distance_from_center": float,     # distance in meters from the track center 
        "is_left_of_center": Boolean,      # Flag to indicate if the vehicle is on the left side to the track center or not. 
        "heading": float,                  # vehicle's yaw in degrees
        "progress": float,                 # percentage of track completed
        "steps": int,                      # number steps completed
        "speed": float,                    # vehicle's speed in meters per second (m/s)
        "streering_angle": float,          # vehicle's steering angle in degrees
        "track_width": float,              # width of the track
        "waypoints": [[float, float], … ], # list of [x,y] as milestones along the track center
        "closest_waypoints": [int, int]    # indices of the two nearest waypoints.
    }
    '''
    
    #import
    import math
    
    #contants
    MAX_REWARD = 1e2
    MIN_REWARD = 1e-3
    DIRECTION_THRESHOLD = 10.0
    ABS_STEERING_THRESHOLD = 30
    
    
    # Read input parameters
    on_track = params['all_wheels_on_track']
    is_offtrack = params["is_offtrack"]
    distance_from_center = params['distance_from_center']
    track_width = params['track_width']
    steering = abs(params['steering_angle']) # Only need the absolute steering angle for calculations
    speed = params['speed']
    waypoints = params['waypoints']
    closest_waypoints = params['closest_waypoints'] 
    heading = params['heading']
    progress = params['progress']
    steps = params['steps']
    
    # negative exponential penalty
    reward = math.exp(-6 * distance_from_center)
    
    # Per-step progress keeps learning moving even before it's “fast”
    MAX_REWARD += 2.0 * (progress / max(steps, 1))
    
    #REWARD FUNCTIONS
    
    #hard fails
    if is_offtrack:
        return MIN_REWARD
    

    def on_track_reward(current_reward, on_track):
        if on_track:
            current_reward = MAX_REWARD
        else:
            current_reward = MIN_REWARD
        return current_reward
    
        
        
    def distance_from_center_reward(current_reward, track_width, distance_from_center):
         # Calculate 3 markers that are at varying distances away from the center line
        marker_1 = 0.1 * track_width
        marker_2 = 0.25 * track_width
        marker_3 = 0.5 * track_width

        # Give higher reward if the car is closer to center line and vice versa
        if distance_from_center <= marker_1:
            current_reward *= 1.2
        elif distance_from_center <= marker_2:
            current_reward *= 0.8
        elif distance_from_center <= marker_3:
            current_reward += 0.5
        else:
            current_reward = MIN_REWARD  # likely crashed/ close to off track

        return current_reward
        
    def straight_line_reward(current_reward, steering, speed):
        # Positive reward if the car is in a straight line going fast
        if abs(steering) < 0.1 and speed > 2.5:
            current_reward *= 1.2
        return current_reward
    

    def steering_reward(current_reward, steering):
        # Penalize reward if the car is steering too much 
        if abs(steering) > ABS_STEERING_THRESHOLD:
            current_reward += 0.8
        return current_reward

    def throttle_reward(current_reward, speed, steering):
        # Decrease throttle while steering
        if speed > 2.5 - (0.4 * abs(steering)):
            current_reward *= 0.8
        return current_reward
    
    def lap_completion(current_reward, progress):
        # Lap completion bonus
        if progress > 99.0:
         current_reward += 5.0

  
    # Execute Rewards  
    
    reward = on_track_reward(reward, on_track)
    reward = distance_from_center_reward(reward, track_width, distance_from_center)
    reward = straight_line_reward(reward, steering, speed)
    reward = steering_reward(reward, steering)
    reward = throttle_reward(reward, speed, steering)

    return float(reward)
