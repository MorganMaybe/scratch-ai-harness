# Racing and driving

> Use when: a racing or driving game - a top-down car, kart or boat on a track,
> laps and a finish line, a lap timer, off-road slowdown, a computer rival,
> steering with acceleration and friction.

A racing game needs three things: a **car that feels like a car** (speed
builds up and bleeds away, steering depends on speed), a **track the code can
sense**, and **lap logic that cannot be cheated** by reversing over the line.

## The model

- **Speed is a variable, not a step.** A local `speed`: up arrow adds, down
  arrow subtracts, and friction multiplies every frame (`speed *= 0.95`), so
  the car has a top speed (accel / (1 - friction) = 0.4 / 0.05 = 8). The car
  `move(speed)`s along its direction.
- **Steering scales with speed:** `turn_right(speed * 0.8)`. A parked car
  does not spin, and reversing steers the right way.
- **Draw the track with the pen** in a colour the project chooses
  (`#808080`). The car is on the road while `touching_color("#808080")`;
  off the road, friction gets harsher. Never guess a colour from a backdrop
  image.
- **A start/finish line sprite and a halfway check.** A lap counts only when
  the car touches `Finish` after it has been through the far side of the
  track (`halfway == 1`).
- **Lap time from `timer()`**, reset at each crossing. Keep `best_lap`.
- **Start after the track exists.** The painter draws the track, then
  `broadcast("track_ready")`; the cars wait for it.

## Pattern: paint a stadium-shaped circuit

Two straights joined by two half-circles: radius 100, 18 turns of 10 degrees,
each step `314 / 18` long.

```python
@on_flag(target="Painter", label="paint_track")
def paint_track():
    pen_clear()
    hide()
    pen_up()
    set_pen_color("#808080")
    set_pen_size(70)
    goto_xy(-120, 100)
    point_in_direction(90)
    pen_down()
    goto_xy(120, 100)
    for _ in range(18):
        turn_right(10)
        move(17.5)
    goto_xy(-120, -100)
    for _ in range(18):
        turn_right(10)
        move(17.5)
    pen_up()
    broadcast("track_ready")


@on_flag(target="Finish", label="finish_line")
def finish_line():
    goto_xy(0, 100)
    point_in_direction(0)
    set_size(100)
    show()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Painter",
    "label": "paint_track",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "pen_clear"
      },
      {
        "op": "hide"
      },
      {
        "op": "pen_up"
      },
      {
        "op": "set_pen_color",
        "args": {
          "color": "#808080"
        }
      },
      {
        "op": "set_pen_size",
        "args": {
          "size": 70
        }
      },
      {
        "op": "goto_xy",
        "args": {
          "x": -120,
          "y": 100
        }
      },
      {
        "op": "point_in_direction",
        "args": {
          "degrees": 90
        }
      },
      {
        "op": "pen_down"
      },
      {
        "op": "goto_xy",
        "args": {
          "x": 120,
          "y": 100
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": 18
        },
        "body": [
          {
            "op": "turn_right",
            "args": {
              "degrees": 10
            }
          },
          {
            "op": "move",
            "args": {
              "steps": 17.5
            }
          }
        ]
      },
      {
        "op": "goto_xy",
        "args": {
          "x": -120,
          "y": -100
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": 18
        },
        "body": [
          {
            "op": "turn_right",
            "args": {
              "degrees": 10
            }
          },
          {
            "op": "move",
            "args": {
              "steps": 17.5
            }
          }
        ]
      },
      {
        "op": "pen_up"
      },
      {
        "op": "broadcast",
        "args": {
          "message": "track_ready"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Finish",
    "label": "finish_line",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 0,
          "y": 100
        }
      },
      {
        "op": "point_in_direction",
        "args": {
          "degrees": 0
        }
      },
      {
        "op": "set_size",
        "args": {
          "percent": 100
        }
      },
      {
        "op": "show"
      }
    ]
  }
]
```

`Finish` is a `Geometry/line.png` bar turned vertical across the top
straight. Change the shape with more straights and arcs (`turn_right` + `move`
pairs); keep the pen size at least 3x the car's width.

## Pattern: the player's car with laps and a lap timer

```python
@on_flag(target="Car", label="car_reset")
def car_reset():
    goto_xy(-40, 100)
    point_in_direction(90)
    set_size(30)
    say("")
    show()


@on_receive("track_ready", target="Car", label="drive")
def drive():
    speed = 0
    laps = 0
    halfway = 0
    best_lap = 0
    show_variable("laps")
    reset_timer()
    while laps < 3:
        if key_pressed("up arrow"):
            speed += 0.4
        if key_pressed("down arrow"):
            speed -= 0.4
        speed *= 0.95
        if not touching_color("#808080"):
            speed *= 0.8
        if key_pressed("left arrow"):
            turn_left(speed * 0.8)
        if key_pressed("right arrow"):
            turn_right(speed * 0.8)
        move(speed)
        if y_position() < -60:
            halfway = 1
        if halfway == 1 and touching("Finish"):
            laps += 1
            halfway = 0
            lap_time = round(timer() * 100) / 100
            if best_lap == 0 or lap_time < best_lap:
                best_lap = lap_time
            reset_timer()
        wait(0.03)
    say("Finished! Best lap: " + best_lap + " s")
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Car",
    "label": "car_reset",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": -40,
          "y": 100
        }
      },
      {
        "op": "point_in_direction",
        "args": {
          "degrees": 90
        }
      },
      {
        "op": "set_size",
        "args": {
          "percent": 30
        }
      },
      {
        "op": "say",
        "args": {
          "text": ""
        }
      },
      {
        "op": "show"
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Car",
    "label": "drive",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "track_ready"
      }
    },
    "body": [
      {
        "op": "set_var",
        "args": {
          "name": "speed",
          "value": 0
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "laps",
          "value": 0
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "halfway",
          "value": 0
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "best_lap",
          "value": 0
        }
      },
      {
        "op": "show_variable",
        "args": {
          "name": "laps"
        }
      },
      {
        "op": "reset_timer"
      },
      {
        "op": "repeat_until",
        "args": {
          "condition": {
            "op": "not",
            "args": {
              "a": {
                "op": "less_than",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "laps"
                    }
                  },
                  "b": 3
                }
              }
            }
          }
        },
        "body": [
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "key_pressed",
                "args": {
                  "key": "up arrow"
                }
              }
            },
            "body": [
              {
                "op": "change_var",
                "args": {
                  "name": "speed",
                  "delta": 0.4
                }
              }
            ]
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "key_pressed",
                "args": {
                  "key": "down arrow"
                }
              }
            },
            "body": [
              {
                "op": "change_var",
                "args": {
                  "name": "speed",
                  "delta": -0.4
                }
              }
            ]
          },
          {
            "op": "set_var",
            "args": {
              "name": "speed",
              "value": {
                "op": "multiply",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "speed"
                    }
                  },
                  "b": 0.95
                }
              }
            }
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "not",
                "args": {
                  "a": {
                    "op": "touching_color",
                    "args": {
                      "color": "#808080"
                    }
                  }
                }
              }
            },
            "body": [
              {
                "op": "set_var",
                "args": {
                  "name": "speed",
                  "value": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "speed"
                        }
                      },
                      "b": 0.8
                    }
                  }
                }
              }
            ]
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "key_pressed",
                "args": {
                  "key": "left arrow"
                }
              }
            },
            "body": [
              {
                "op": "turn_left",
                "args": {
                  "degrees": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "speed"
                        }
                      },
                      "b": 0.8
                    }
                  }
                }
              }
            ]
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "key_pressed",
                "args": {
                  "key": "right arrow"
                }
              }
            },
            "body": [
              {
                "op": "turn_right",
                "args": {
                  "degrees": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "speed"
                        }
                      },
                      "b": 0.8
                    }
                  }
                }
              }
            ]
          },
          {
            "op": "move",
            "args": {
              "steps": {
                "op": "get_var",
                "args": {
                  "name": "speed"
                }
              }
            }
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "less_than",
                "args": {
                  "a": {
                    "op": "y_position"
                  },
                  "b": -60
                }
              }
            },
            "body": [
              {
                "op": "set_var",
                "args": {
                  "name": "halfway",
                  "value": 1
                }
              }
            ]
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "and",
                "args": {
                  "a": {
                    "op": "equals",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "halfway"
                        }
                      },
                      "b": 1
                    }
                  },
                  "b": {
                    "op": "touching",
                    "args": {
                      "target": "Finish"
                    }
                  }
                }
              }
            },
            "body": [
              {
                "op": "change_var",
                "args": {
                  "name": "laps",
                  "delta": 1
                }
              },
              {
                "op": "set_var",
                "args": {
                  "name": "halfway",
                  "value": 0
                }
              },
              {
                "op": "set_var",
                "args": {
                  "name": "lap_time",
                  "value": {
                    "op": "divide",
                    "args": {
                      "a": {
                        "op": "round",
                        "args": {
                          "n": {
                            "op": "multiply",
                            "args": {
                              "a": {
                                "op": "timer"
                              },
                              "b": 100
                            }
                          }
                        }
                      },
                      "b": 100
                    }
                  }
                }
              },
              {
                "op": "if",
                "args": {
                  "condition": {
                    "op": "or",
                    "args": {
                      "a": {
                        "op": "equals",
                        "args": {
                          "a": {
                            "op": "get_var",
                            "args": {
                              "name": "best_lap"
                            }
                          },
                          "b": 0
                        }
                      },
                      "b": {
                        "op": "less_than",
                        "args": {
                          "a": {
                            "op": "get_var",
                            "args": {
                              "name": "lap_time"
                            }
                          },
                          "b": {
                            "op": "get_var",
                            "args": {
                              "name": "best_lap"
                            }
                          }
                        }
                      }
                    }
                  }
                },
                "body": [
                  {
                    "op": "set_var",
                    "args": {
                      "name": "best_lap",
                      "value": {
                        "op": "get_var",
                        "args": {
                          "name": "lap_time"
                        }
                      }
                    }
                  }
                ]
              },
              {
                "op": "reset_timer"
              }
            ]
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.03
            }
          }
        ]
      },
      {
        "op": "say",
        "args": {
          "text": {
            "op": "join",
            "args": {
              "a": {
                "op": "join",
                "args": {
                  "a": "Finished! Best lap: ",
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "best_lap"
                    }
                  }
                }
              },
              "b": " s"
            }
          }
        }
      }
    ]
  }
]
```

The car is reset in its own green-flag script (position, size, bubble) so it
sits on the grid while the track draws. The driving loop starts only on
`track_ready`, so the first `touching_color` test sees the finished road.
`halfway` only becomes 1 on the bottom straight; reversing back over the line
scores nothing.

## Pattern: a computer rival that follows waypoints

Two lists hold points around the middle of the road. The rival moves a hidden
`Marker` sprite to its next waypoint with `set_attribute_of`, steers at it,
and moves on when it is close.

```python
@on_receive("track_ready", target="Rival", label="rival_drive")
def rival_drive():
    goto_xy(-40, 80)
    point_in_direction(90)
    set_size(30)
    show()
    wp = 1
    while True:
        set_attribute_of("x position", "Marker", list_item(wp, "wp_x"))
        set_attribute_of("y position", "Marker", list_item(wp, "wp_y"))
        point_towards("Marker")
        move(5)
        if distance_to("Marker") < 25:
            wp += 1
            if wp > list_length("wp_x"):
                wp = 1
        wait(0.03)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Rival",
  "label": "rival_drive",
  "hat": {
    "op": "when_receive",
    "args": {
      "message": "track_ready"
    }
  },
  "body": [
    {
      "op": "goto_xy",
      "args": {
        "x": -40,
        "y": 80
      }
    },
    {
      "op": "point_in_direction",
      "args": {
        "degrees": 90
      }
    },
    {
      "op": "set_size",
      "args": {
        "percent": 30
      }
    },
    {
      "op": "show"
    },
    {
      "op": "set_var",
      "args": {
        "name": "wp",
        "value": 1
      }
    },
    {
      "op": "forever",
      "body": [
        {
          "op": "set_attribute_of",
          "args": {
            "attribute": "x position",
            "target": "Marker",
            "value": {
              "op": "list_item",
              "args": {
                "index": {
                  "op": "get_var",
                  "args": {
                    "name": "wp"
                  }
                },
                "list": "wp_x"
              }
            }
          }
        },
        {
          "op": "set_attribute_of",
          "args": {
            "attribute": "y position",
            "target": "Marker",
            "value": {
              "op": "list_item",
              "args": {
                "index": {
                  "op": "get_var",
                  "args": {
                    "name": "wp"
                  }
                },
                "list": "wp_y"
              }
            }
          }
        },
        {
          "op": "point_towards",
          "args": {
            "target": "Marker"
          }
        },
        {
          "op": "move",
          "args": {
            "steps": 5
          }
        },
        {
          "op": "if",
          "args": {
            "condition": {
              "op": "less_than",
              "args": {
                "a": {
                  "op": "distance_to",
                  "args": {
                    "target": "Marker"
                  }
                },
                "b": 25
              }
            }
          },
          "body": [
            {
              "op": "change_var",
              "args": {
                "name": "wp",
                "delta": 1
              }
            },
            {
              "op": "if",
              "args": {
                "condition": {
                  "op": "greater_than",
                  "args": {
                    "a": {
                      "op": "get_var",
                      "args": {
                        "name": "wp"
                      }
                    },
                    "b": {
                      "op": "list_length",
                      "args": {
                        "list": "wp_x"
                      }
                    }
                  }
                }
              },
              "body": [
                {
                  "op": "set_var",
                  "args": {
                    "name": "wp",
                    "value": 1
                  }
                }
              ]
            }
          ]
        },
        {
          "op": "wait",
          "args": {
            "seconds": 0.03
          }
        }
      ]
    }
  ]
}
```

Create the lists at module level, clockwise from the start line:
`create_list("wp_x", items=[120, 190, 220, 190, 120, -120, -190, -220, -190, -120])`
and
`create_list("wp_y", items=[100, 70, 0, -70, -100, -100, -70, 0, 70, 100])`.
`Marker` stays hidden; `point_towards` and `distance_to` still work on a
hidden sprite. Make the rival beatable with `move(4)` or a small
`random(-5, 5)` wobble, and give it its own lap counter the same way if it
should be able to win.

## Variations

- **Two players on one keyboard:** a second car on WASD with its own `speed`
  local, its own `laps2`/`halfway2` globals, and a different start offset.
- **Boost pads / oil slicks:** small sprites on the track; the car tests
  `touching("Boost")` (set `speed` to 12) or `touching("Oil")` (turn by
  `random(-30, 30)`).
- **Countdown start:** the painter says "3", "2", "1", "GO!" with `say_for`
  before `broadcast("track_ready")`.
- **Endless traffic dodger** (vertical road, cars coming at you): that is a
  spawner, so load `clones` and scroll the road stripes with `scrolling`.
- **Drifting:** keep a second local `heading`. The car turns its costume
  direction at once but moves along a `heading` that eases toward it. This is
  advanced; offer it only when asked.

## Rules that prevent bugs

- **Friction every frame**, or the car accelerates forever. Clamp in
  addition if needed: `if speed > 10: speed = 10`.
- **The road colour must exactly match the pen colour.** Use one literal
  (`#808080`) for both. Sprites on top of the track (finish line, pads) are
  not grey; the car still touches grey around them.
- **Use `rotation_style` `all around` for top-down cars.** The costume has to
  face right (direction 90) to drive forward; if the art faces up, say so in
  `notes`.
- **No `bounce()` on a track.** Off-road friction is the boundary. For hard
  walls, add the undo step from `maze-topdown`.
- **Reset laps, timer and position every run.** The variables and timer
  reset at the top of the driving loop; position and size in the car's flag
  script.
- **The halfway check stops cheating.** Never count a lap from
  `touching("Finish")` alone.

## Checklist

- [ ] The track is pen-drawn in one literal colour that the car tests.
- [ ] `speed` accelerates, has friction, and slows off-road; steering scales
      with speed.
- [ ] A lap needs halfway then the finish line; the lap time comes from
      `timer()`.
- [ ] Cars start on `track_ready`, after the pen is done.
- [ ] `notes` say the controls and the number of laps.
