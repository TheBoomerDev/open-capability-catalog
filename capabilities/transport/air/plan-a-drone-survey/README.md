# Work out a drone survey

Works out height, passes, photos, time and batteries to photograph an area from a drone with the detail and overlap wanted. Use it for mapping, orthophotos, photogrammetry or measuring a site (ground sampling distance, GSD, front and side overlap).

```bash
python3 tool.py --area LxW --sensor WxH --image WxH --focal MM (--gsd CM | --height M) [--front %] [--side %] [--speed M/S]
```

For example, `python3 tool.py --area 300x180 --sensor 13.2x8.8 --image 5472x3648 --focal 8.8 --gsd 2` prints:

```text
Height 73 m: 2.0 cm per pixel, each photo covers 109 x 73 m
6 passes of 300 m, 38 m apart; a photo every 18 m (3.0 s at 6 m/s)
108 photos, 6 minutes over the area
1 battery, 18 useful minutes in each with 30 % left; carry one more
Going out and back, wind and slopes are not counted. On a slope, the height is over the ground below the drone.
```

- **Gives:** height or detail, passes, photos, minutes and batteries.
- **Not for:** whether the flight is allowed: `plan-a-drone-flight`; terrain with much slope.
- **Keep in mind:** take the real focal length and the size of the sensor from the maker's sheet: with the “equivalent” one the height comes out wrong.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
