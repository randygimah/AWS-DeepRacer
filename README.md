
## AWS DeepRacer — Reward Function Iterations

This repository contains a set of reward function iterations created for an AWS DeepRacer event (Re:Invent 2018). The goal was to train an autonomous car to complete the track within a target time while minimising off-track events. Over 8 iterations I experimented primarily with waypoints and speed tuning to reduce off-track occurrences and improve lap time stability.

This README summarises the project, the purpose of each reward function iteration, how to use the files, and suggested next steps.

## Repository structure

- `RF_iterations/` — contains the 8 reward function Python files used during the experiments:
	- `reward_function1.py`
	- `reward_function2.py`
	- `reward_function3.py`
	- `reward_function4.py`
	- `reward_function5.py`
	- `reward_function6.py`
	- `reward_function7.py`
	- `reward_function8.py`

## Project summary

- Problem: Train a DeepRacer model to complete a specific track quickly while avoiding going off-track.
- Approach: Iteratively adjust reward functions with focus on waypoint following (staying close to the selected racing line), speed control (rewarding higher speed on straight segments and slower speed on turns), and explicit penalties for off-track or unsafe behaviors.
- Outcome: Reduced frequency of off-track events across iterations and improved convergence/stability in later experiments.

## Reward function iterations (high-level)

- `reward_function1.py` — Baseline
	- Simple baseline that rewards progress and being on track. No specialized speed or waypoint shaping.

- `reward_function2.py` — Waypoint proximity
	- Adds stronger reward for being close to the center of the track / waypoint line. Penalises distance from centerline more heavily.

- `reward_function3.py` — Speed shaping
	- Introduces speed-sensitive rewards: encourages higher speed on straights and reduces reward for high speed in sharp turns.

- `reward_function4.py` — Combined waypoint + speed
	- Merges waypoint proximity with speed shaping. Encourages the car to hold racing line while varying speed based on curvature.

- `reward_function5.py` — Off-track penalty tuning
	- Tightens penalties for going off the track or having any wheel off track; aims to reduce off-track count even at the cost of slower lap times.

- `reward_function6.py` — Steering/heading adjustments
	- Adds steering angle or heading alignment checks (reward for steering aligned with next waypoint) to reduce zig-zagging and oscillations.

- `reward_function7.py` — Progressive reward + time optimization
	- Introduces more aggressive progress/time-based component to push for faster laps while retaining safety constraints.

- `reward_function8.py` — Final tuned version
	- Final combination of the above: waypoint reward, speed shaping, steering alignment, and a strict off-track penalty. This iteration produced the fewest off-track events and better lap stability.


## Contract (inputs / outputs)

- Input: Reward functions are standard DeepRacer reward functions that accept a single parameter: `params` (a dict containing telemetry and environment info). Typical keys include:
	- `waypoints`, `closest_waypoints`, `track_width`, `distance_from_center`, `is_offtrack`, `speed`, `steering_angle`, `progress`, `all_wheels_on_track`
- Output: A single float reward (usually between 0 and 1, but DeepRacer accepts larger floats). The higher the reward, the more the action that produced `params` is encouraged.

Edge cases to be aware of:
- `is_offtrack` / `all_wheels_on_track` — these should be handled early to avoid rewarding off-track states.
- Zero or extremely small `track_width` values (unlikely) — code should avoid division-by-zero.
- Unexpected `None` values — functions should assume keys exist but may validate if you plan to run the functions locally.

## How to use

1. Open the AWS DeepRacer console or your local simulation environment.
2. When creating or editing a model, copy the contents of the desired `reward_functionX.py` into the reward function editor (or upload it if your workflow supports that).
3. Train the model and monitor the metrics (lap time, completion rate, number of off-track events).
4. Swap reward functions between experiments to compare training behavior.

Tips:
- Start training from a prebuilt model checkpoint if you want faster iteration.
- Use the DeepRacer logs (training curves) to evaluate whether the reward function encourages the intended behaviour (e.g., stable progress vs. risky high-speed cornering).


## License

This repository contains example reward functions from a personal event project. Choose a license if you'd like to share or reuse these more broadly (e.g., MIT).


