---
name: program-robots
description: "Develops control, perception and tasks for robots, starting in simulation and moving to the machine with limits and permission. Use it with ROS 2, MuJoCo, Isaac, arms, mobile robots, vision or learning (robotics, sim2real, manipulation)."
---

# Program robots

Whoever writes the code does not see the room. **The person beside it rules over every movement.**

## 1. Define

Task, measurable success, what it can break and what **stopping** means: a zero-speed command is not a safe stop in every actuator. The emergency stop is physical and independent of the program.

## 2. Contracts

- Observation: named joints, units, reference frame, time, sequence and quality.
- Action: mode (position, velocity, effort), unit, limits and **expiry**. If it stops arriving, the robot stops.
- Reject values that are not numeric, out of range, old or from an unknown joint.
- The fast loop is deterministic and local. A language model proposes goals; it does not close the loop.

## 3. Simulate

1. Compatible, pinned versions of middleware and simulator.
2. One joint with a trivial controller. Check signs, axes and units.
3. The full task, with variations in mass, friction, light, delay and noise.
4. Failures: lost sensor, moved object, network down.
5. Measure with many seeds and give the success rate with its interval. A good video is not a measurement.

Before learning a policy, try a classical solution: it is usually enough and easier to debug.

## 4. In ROS 2

Compatible quality of service between publisher and subscriber; otherwise nothing arrives and there is no clear error. A transform tree with a single parent. Consistent simulated clock. Command limits explicitly enabled. Record sessions to replay failures.

## 5. Moving to the machine

1. A calibrated model compared with real measurements.
2. Clear area, reduced speed and force, stop within reach.
3. **For each movement:** say what it will do, how much, how far and how long, and wait for the yes. That permission covers that movement.
4. First with nothing, then with soft objects and then the task.
5. Raise speed in steps after several clean repetitions.
6. If something is odd: stop, save data, understand. Do not repeat “to see if it works now”.

## 6. Deliver

Configuration, versions, calibration, success rate and known limits. A robot near people requires a risk assessment and machinery regulations.
