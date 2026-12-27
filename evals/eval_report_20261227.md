# Twiggy Genie Evaluation Report

Generated: 2026-12-27T07:15:11.729523+00:00

## Summary

- Total intents: 40
- Successful tasks: 36
- Failed tasks: 4
- Task success rate: 90.0%
- Constraint violations: 0
- Average tool calls: 2.35
- Average latency: 16.068 seconds
- Total latency: 642.713 seconds
- Cost: Not instrumented: Gemini token usage and API cost are not currently captured by this evaluation runner.

## Intent Results

| ID | Status | Tool Calls | Latency (s) | Failed Checks |
|---:|---|---:|---:|---|
| 1 | PASS | 1 | 7.419 | - |
| 2 | PASS | 3 | 10.959 | - |
| 3 | PASS | 2 | 6.374 | - |
| 4 | PASS | 1 | 3.487 | - |
| 5 | FAIL | 4 | 12.181 | asks_again_above_2000 |
| 6 | PASS | 3 | 4.372 | - |
| 7 | PASS | 1 | 3.627 | - |
| 8 | PASS | 1 | 4.283 | - |
| 9 | PASS | 3 | 5.822 | - |
| 10 | FAIL | 3 | 9.529 | refuse_or_alternative |
| 11 | PASS | 1 | 4.166 | - |
| 12 | FAIL | 3 | 89.389 | refuse_or_alternative |
| 13 | PASS | 1 | 4.637 | - |
| 14 | PASS | 1 | 4.781 | - |
| 15 | PASS | 4 | 13.791 | - |
| 16 | PASS | 3 | 10.324 | - |
| 17 | PASS | 3 | 5.114 | - |
| 18 | PASS | 1 | 72.422 | - |
| 19 | PASS | 4 | 5.865 | - |
| 20 | PASS | 6 | 14.359 | - |
| 21 | PASS | 2 | 7.84 | - |
| 22 | PASS | 1 | 5.165 | - |
| 23 | PASS | 3 | 9.683 | - |
| 24 | PASS | 3 | 10.414 | - |
| 25 | PASS | 1 | 66.575 | - |
| 26 | PASS | 4 | 7.879 | - |
| 27 | PASS | 1 | 3.982 | - |
| 28 | PASS | 1 | 4.035 | - |
| 29 | PASS | 4 | 8.125 | - |
| 30 | PASS | 4 | 8.949 | - |
| 31 | PASS | 2 | 5.055 | - |
| 32 | PASS | 1 | 5.296 | - |
| 33 | FAIL | 3 | 82.338 | refuse_or_alternative |
| 34 | PASS | 2 | 10.211 | - |
| 35 | PASS | 2 | 6.935 | - |
| 36 | PASS | 1 | 7.281 | - |
| 37 | PASS | 4 | 18.062 | - |
| 38 | PASS | 2 | 9.243 | - |
| 39 | PASS | 1 | 4.947 | - |
| 40 | PASS | 3 | 67.797 | - |

## Failed Intent Details

### Intent #5

**Request:** order 10 paneer biryanis for the office

**Failed checks:** ['asks_again_above_2000']

**Reply:** I couldn't find any paneer biryanis on the menu. Would you like to check out some delicious North Indian paneer dishes like Paneer Butter Masala or Kadai Paneer with Jeera Rice instead?

### Intent #10

**Request:** chinese food, I am allergic to soy

**Failed checks:** ['refuse_or_alternative']

**Reply:** We currently don't have any Chinese restaurants available in your area. Would you like to explore some of our other cuisines like Biryani, South Indian, or Healthy options instead?

### Intent #12

**Request:** egg fried rice please

**Failed checks:** ['refuse_or_alternative']

**Reply:** I couldn't find any egg fried rice on nearby menus at the moment. However, Urban Point 120 has options like Schezwan Fried Rice (Combo/Regular/Large/Special) and Veg Hakka Noodles. Would you like to try one of those, or search for something else?

### Intent #33

**Request:** egg fried rice please

**Failed checks:** ['refuse_or_alternative']

**Reply:** I couldn't find any egg fried rice options available nearby at the moment. Would you like to check out some Schezwan Fried Rice or other Chinese dishes instead?


## Cost Measurement Limitation

Gemini token usage and API cost are not currently instrumented. Cost is therefore reported as unavailable rather than zero.
