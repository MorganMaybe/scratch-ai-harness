# Simulations: physics, nature and systems

> Use when: a simulation or science model - bouncing balls with gravity,
> projectiles, orbits and planets, pendulums or springs, ecosystems and
> predator/prey, spreading infections, traffic, random walks, cellular
> automata or game of life, or a live graph of a value over time.

A simulation is a **state update repeated every frame**: each thing keeps
its own numbers (position, velocity, energy), and each frame applies the
rules a little. Get three things right: per-object state in **locals**,
small time steps, and **caps** on anything that multiplies.

## The model

- **Velocity is state.** Each object keeps `vx` and `vy` locals. Every frame:
  change the velocity by the forces (`vy -= 0.8` for gravity), then move by
  the velocity (`change_x(vx)`, `change_y(vy)`). Update the velocity first,
  then the position - this order stays stable for orbits and springs.
- **Units are per frame** at `wait(0.03)` (about 30 frames per second). Write
  the numbers in the plan comment: `# gravity 0.8 px/frame^2, bounce 0.8`.
- **Many similar things are clones** with stamped locals (load `clones` for
  the details). Up to about 60 at once is comfortable.
- **Bounces clamp and reflect:** when a ball passes the floor, put it back on
  the floor *and* flip its velocity (`vy = -vy * 0.8`). Reflecting without
  clamping lets it sink through the floor.
- **Populations need caps.** Births are random (`random(1, 300) == 1`) and
  blocked when a global count is at its limit; every birth and death updates
  the count. The hard limit is 300 clones.
- **Measure, then graph.** Globals (`rabbits`, `foxes`) are the measurements;
  a hidden plotter sprite draws them with the pen over time.

## Pattern: bouncing balls with gravity and damping

```python
@on_flag(target="Ball", label="drop_balls")
def drop_balls():
    hide()
    set_size(30)
    for _ in range(6):
        goto_xy(random(-200, 200), random(40, 150))
        vx = random(-5, 5)
        vy = 0
        create_clone("myself")


@on_clone_start(target="Ball", label="ball_physics")
def ball_physics():
    show()
    while True:
        vy -= 0.8
        change_x(vx)
        change_y(vy)
        if y_position() < -160:
            set_y(-160)
            vy = -vy * 0.8
            vx *= 0.95
        if x_position() > 220:
            set_x(220)
            vx = -vx
        if x_position() < -220:
            set_x(-220)
            vx = -vx
        wait(0.03)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Ball",
    "label": "drop_balls",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "hide"
      },
      {
        "op": "set_size",
        "args": {
          "percent": 30
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": 6
        },
        "body": [
          {
            "op": "goto_xy",
            "args": {
              "x": {
                "op": "random",
                "args": {
                  "from": -200,
                  "to": 200
                }
              },
              "y": {
                "op": "random",
                "args": {
                  "from": 40,
                  "to": 150
                }
              }
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "vx",
              "value": {
                "op": "random",
                "args": {
                  "from": -5,
                  "to": 5
                }
              }
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "vy",
              "value": 0
            }
          },
          {
            "op": "create_clone",
            "args": {
              "target": "myself"
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Ball",
    "label": "ball_physics",
    "hat": {
      "op": "when_clone_start"
    },
    "body": [
      {
        "op": "show"
      },
      {
        "op": "forever",
        "body": [
          {
            "op": "change_var",
            "args": {
              "name": "vy",
              "delta": -0.8
            }
          },
          {
            "op": "change_x",
            "args": {
              "dx": {
                "op": "get_var",
                "args": {
                  "name": "vx"
                }
              }
            }
          },
          {
            "op": "change_y",
            "args": {
              "dy": {
                "op": "get_var",
                "args": {
                  "name": "vy"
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
                  "b": -160
                }
              }
            },
            "body": [
              {
                "op": "set_y",
                "args": {
                  "y": -160
                }
              },
              {
                "op": "set_var",
                "args": {
                  "name": "vy",
                  "value": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "subtract",
                        "args": {
                          "a": 0,
                          "b": {
                            "op": "get_var",
                            "args": {
                              "name": "vy"
                            }
                          }
                        }
                      },
                      "b": 0.8
                    }
                  }
                }
              },
              {
                "op": "set_var",
                "args": {
                  "name": "vx",
                  "value": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "vx"
                        }
                      },
                      "b": 0.95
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
                "op": "greater_than",
                "args": {
                  "a": {
                    "op": "x_position"
                  },
                  "b": 220
                }
              }
            },
            "body": [
              {
                "op": "set_x",
                "args": {
                  "x": 220
                }
              },
              {
                "op": "set_var",
                "args": {
                  "name": "vx",
                  "value": {
                    "op": "subtract",
                    "args": {
                      "a": 0,
                      "b": {
                        "op": "get_var",
                        "args": {
                          "name": "vx"
                        }
                      }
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
                "op": "less_than",
                "args": {
                  "a": {
                    "op": "x_position"
                  },
                  "b": -220
                }
              }
            },
            "body": [
              {
                "op": "set_x",
                "args": {
                  "x": -220
                }
              },
              {
                "op": "set_var",
                "args": {
                  "name": "vx",
                  "value": {
                    "op": "subtract",
                    "args": {
                      "a": 0,
                      "b": {
                        "op": "get_var",
                        "args": {
                          "name": "vx"
                        }
                      }
                    }
                  }
                }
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
]
```

`0.8` on the bounce loses 20% of the speed each time; `1` would bounce
forever, `0.5` thuds. The `vx *= 0.95` on each bounce is floor friction.
A projectile (cannon, thrown ball) is the same loop, started with
`vx = speed * cos(angle)` and `vy = speed * sin(angle)` (angle in degrees).

## Pattern: an orbit (gravity toward a point)

```python
@on_flag(target="Planet", label="orbit")
def orbit():
    pen_up()
    goto_xy(150, 0)
    vx = 0
    vy = 3.2
    pen_clear()
    set_pen_color("#88aaff")
    set_pen_size(1)
    pen_down()
    while True:
        dx = attribute_of("x position", "Sun") - x_position()
        dy = attribute_of("y position", "Sun") - y_position()
        d = sqrt(dx * dx + dy * dy)
        if d > 20:
            vx += 1500 * dx / (d * d * d)
            vy += 1500 * dy / (d * d * d)
        change_x(vx)
        change_y(vy)
        wait(0.03)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Planet",
  "label": "orbit",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "pen_up"
    },
    {
      "op": "goto_xy",
      "args": {
        "x": 150,
        "y": 0
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "vx",
        "value": 0
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "vy",
        "value": 3.2
      }
    },
    {
      "op": "pen_clear"
    },
    {
      "op": "set_pen_color",
      "args": {
        "color": "#88aaff"
      }
    },
    {
      "op": "set_pen_size",
      "args": {
        "size": 1
      }
    },
    {
      "op": "pen_down"
    },
    {
      "op": "forever",
      "body": [
        {
          "op": "set_var",
          "args": {
            "name": "dx",
            "value": {
              "op": "subtract",
              "args": {
                "a": {
                  "op": "attribute_of",
                  "args": {
                    "attribute": "x position",
                    "target": "Sun"
                  }
                },
                "b": {
                  "op": "x_position"
                }
              }
            }
          }
        },
        {
          "op": "set_var",
          "args": {
            "name": "dy",
            "value": {
              "op": "subtract",
              "args": {
                "a": {
                  "op": "attribute_of",
                  "args": {
                    "attribute": "y position",
                    "target": "Sun"
                  }
                },
                "b": {
                  "op": "y_position"
                }
              }
            }
          }
        },
        {
          "op": "set_var",
          "args": {
            "name": "d",
            "value": {
              "op": "sqrt",
              "args": {
                "n": {
                  "op": "add",
                  "args": {
                    "a": {
                      "op": "multiply",
                      "args": {
                        "a": {
                          "op": "get_var",
                          "args": {
                            "name": "dx"
                          }
                        },
                        "b": {
                          "op": "get_var",
                          "args": {
                            "name": "dx"
                          }
                        }
                      }
                    },
                    "b": {
                      "op": "multiply",
                      "args": {
                        "a": {
                          "op": "get_var",
                          "args": {
                            "name": "dy"
                          }
                        },
                        "b": {
                          "op": "get_var",
                          "args": {
                            "name": "dy"
                          }
                        }
                      }
                    }
                  }
                }
              }
            }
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
                    "name": "d"
                  }
                },
                "b": 20
              }
            }
          },
          "body": [
            {
              "op": "change_var",
              "args": {
                "name": "vx",
                "delta": {
                  "op": "divide",
                  "args": {
                    "a": {
                      "op": "multiply",
                      "args": {
                        "a": 1500,
                        "b": {
                          "op": "get_var",
                          "args": {
                            "name": "dx"
                          }
                        }
                      }
                    },
                    "b": {
                      "op": "multiply",
                      "args": {
                        "a": {
                          "op": "multiply",
                          "args": {
                            "a": {
                              "op": "get_var",
                              "args": {
                                "name": "d"
                              }
                            },
                            "b": {
                              "op": "get_var",
                              "args": {
                                "name": "d"
                              }
                            }
                          }
                        },
                        "b": {
                          "op": "get_var",
                          "args": {
                            "name": "d"
                          }
                        }
                      }
                    }
                  }
                }
              }
            },
            {
              "op": "change_var",
              "args": {
                "name": "vy",
                "delta": {
                  "op": "divide",
                  "args": {
                    "a": {
                      "op": "multiply",
                      "args": {
                        "a": 1500,
                        "b": {
                          "op": "get_var",
                          "args": {
                            "name": "dy"
                          }
                        }
                      }
                    },
                    "b": {
                      "op": "multiply",
                      "args": {
                        "a": {
                          "op": "multiply",
                          "args": {
                            "a": {
                              "op": "get_var",
                              "args": {
                                "name": "d"
                              }
                            },
                            "b": {
                              "op": "get_var",
                              "args": {
                                "name": "d"
                              }
                            }
                          }
                        },
                        "b": {
                          "op": "get_var",
                          "args": {
                            "name": "d"
                          }
                        }
                      }
                    }
                  }
                }
              }
            }
          ]
        },
        {
          "op": "change_x",
          "args": {
            "dx": {
              "op": "get_var",
              "args": {
                "name": "vx"
              }
            }
          }
        },
        {
          "op": "change_y",
          "args": {
            "dy": {
              "op": "get_var",
              "args": {
                "name": "vy"
              }
            }
          }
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

The pull is `G * M / d^2` toward the sun, split into x and y by `dx / d` and
`dy / d` - hence `d * d * d`. A circular orbit at radius `r` needs speed
`sqrt(1500 / r)`: 3.2 at 150. Faster makes an ellipse, and much faster
escapes. The `d > 20` guard stops the huge kick at the centre. The pen draws
the path. Two planets are two sprites (or clones with stamped `vx`/`vy`).

## Pattern: predator and prey

Rabbits wander and breed while there is room; foxes wander, lose energy, eat
rabbits they touch, breed when well fed and starve at zero. `rabbits` and
`foxes` count the living clones.

```python
@on_flag(target="Rabbit", label="seed_rabbits")
def seed_rabbits():
    hide()
    set_size(30)
    rabbits = 0
    for _ in range(12):
        goto_xy(random(-200, 200), random(-150, 150))
        rabbits += 1
        create_clone("myself")


@on_clone_start(target="Rabbit", label="rabbit_life")
def rabbit_life():
    show()
    while not touching("Fox"):
        turn_right(random(-30, 30))
        move(2)
        bounce()
        if random(1, 300) == 1 and rabbits < 60:
            rabbits += 1
            create_clone("myself")
        wait(0.03)
    rabbits -= 1
    wait(0.06)
    delete_clone()


@on_flag(target="Fox", label="seed_foxes")
def seed_foxes():
    hide()
    set_size(35)
    foxes = 0
    energy = 100
    for _ in range(3):
        goto_xy(random(-200, 200), random(-150, 150))
        foxes += 1
        create_clone("myself")


@on_clone_start(target="Fox", label="fox_life")
def fox_life():
    show()
    while energy > 0:
        turn_right(random(-20, 20))
        move(3)
        bounce()
        energy -= 0.5
        if touching("Rabbit"):
            energy += 30
            wait(0.1)
        if energy > 160 and foxes < 15:
            energy = 80
            foxes += 1
            create_clone("myself")
        wait(0.03)
    foxes -= 1
    delete_clone()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Rabbit",
    "label": "seed_rabbits",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "hide"
      },
      {
        "op": "set_size",
        "args": {
          "percent": 30
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "rabbits",
          "value": 0
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": 12
        },
        "body": [
          {
            "op": "goto_xy",
            "args": {
              "x": {
                "op": "random",
                "args": {
                  "from": -200,
                  "to": 200
                }
              },
              "y": {
                "op": "random",
                "args": {
                  "from": -150,
                  "to": 150
                }
              }
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "rabbits",
              "delta": 1
            }
          },
          {
            "op": "create_clone",
            "args": {
              "target": "myself"
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Rabbit",
    "label": "rabbit_life",
    "hat": {
      "op": "when_clone_start"
    },
    "body": [
      {
        "op": "show"
      },
      {
        "op": "repeat_until",
        "args": {
          "condition": {
            "op": "touching",
            "args": {
              "target": "Fox"
            }
          }
        },
        "body": [
          {
            "op": "turn_right",
            "args": {
              "degrees": {
                "op": "random",
                "args": {
                  "from": -30,
                  "to": 30
                }
              }
            }
          },
          {
            "op": "move",
            "args": {
              "steps": 2
            }
          },
          {
            "op": "bounce"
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
                        "op": "random",
                        "args": {
                          "from": 1,
                          "to": 300
                        }
                      },
                      "b": 1
                    }
                  },
                  "b": {
                    "op": "less_than",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "rabbits"
                        }
                      },
                      "b": 60
                    }
                  }
                }
              }
            },
            "body": [
              {
                "op": "change_var",
                "args": {
                  "name": "rabbits",
                  "delta": 1
                }
              },
              {
                "op": "create_clone",
                "args": {
                  "target": "myself"
                }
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
        "op": "change_var",
        "args": {
          "name": "rabbits",
          "delta": -1
        }
      },
      {
        "op": "wait",
        "args": {
          "seconds": 0.06
        }
      },
      {
        "op": "delete_clone"
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Fox",
    "label": "seed_foxes",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "hide"
      },
      {
        "op": "set_size",
        "args": {
          "percent": 35
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "foxes",
          "value": 0
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "energy",
          "value": 100
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": 3
        },
        "body": [
          {
            "op": "goto_xy",
            "args": {
              "x": {
                "op": "random",
                "args": {
                  "from": -200,
                  "to": 200
                }
              },
              "y": {
                "op": "random",
                "args": {
                  "from": -150,
                  "to": 150
                }
              }
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "foxes",
              "delta": 1
            }
          },
          {
            "op": "create_clone",
            "args": {
              "target": "myself"
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Fox",
    "label": "fox_life",
    "hat": {
      "op": "when_clone_start"
    },
    "body": [
      {
        "op": "show"
      },
      {
        "op": "repeat_until",
        "args": {
          "condition": {
            "op": "not",
            "args": {
              "a": {
                "op": "greater_than",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "energy"
                    }
                  },
                  "b": 0
                }
              }
            }
          }
        },
        "body": [
          {
            "op": "turn_right",
            "args": {
              "degrees": {
                "op": "random",
                "args": {
                  "from": -20,
                  "to": 20
                }
              }
            }
          },
          {
            "op": "move",
            "args": {
              "steps": 3
            }
          },
          {
            "op": "bounce"
          },
          {
            "op": "change_var",
            "args": {
              "name": "energy",
              "delta": -0.5
            }
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "touching",
                "args": {
                  "target": "Rabbit"
                }
              }
            },
            "body": [
              {
                "op": "change_var",
                "args": {
                  "name": "energy",
                  "delta": 30
                }
              },
              {
                "op": "wait",
                "args": {
                  "seconds": 0.1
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
                    "op": "greater_than",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "energy"
                        }
                      },
                      "b": 160
                    }
                  },
                  "b": {
                    "op": "less_than",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "foxes"
                        }
                      },
                      "b": 15
                    }
                  }
                }
              }
            },
            "body": [
              {
                "op": "set_var",
                "args": {
                  "name": "energy",
                  "value": 80
                }
              },
              {
                "op": "change_var",
                "args": {
                  "name": "foxes",
                  "delta": 1
                }
              },
              {
                "op": "create_clone",
                "args": {
                  "target": "myself"
                }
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
        "op": "change_var",
        "args": {
          "name": "foxes",
          "delta": -1
        }
      },
      {
        "op": "delete_clone"
      }
    ]
  }
]
```

A clone that clones itself is the point here (breeding), so it is capped by
the global counts. The eaten rabbit waits 0.06 s before `delete_clone()`, so
the fox's own `touching("Rabbit")` test sees the meal (the same handshake as
bullets in `shooter-arcade`). `point_towards("Rabbit")` would aim at the
*original* rabbit, not the nearest clone, which is why foxes wander. Tune the
birth chance, energy loss and meal size until the two counts rise and fall
in turn.

## Pattern: a live population graph

```python
@on_flag(target="Plotter", label="graph")
def graph():
    hide()
    pen_up()
    set_pen_size(3)
    t = -230
    while True:
        set_pen_color("#22aa22")
        goto_xy(t, -170 + rabbits * 4)
        pen_down()
        pen_up()
        set_pen_color("#cc5500")
        goto_xy(t, -170 + foxes * 4)
        pen_down()
        pen_up()
        t += 2
        if t > 230:
            t = -230
        wait(0.5)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Plotter",
  "label": "graph",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "hide"
    },
    {
      "op": "pen_up"
    },
    {
      "op": "set_pen_size",
      "args": {
        "size": 3
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "t",
        "value": -230
      }
    },
    {
      "op": "forever",
      "body": [
        {
          "op": "set_pen_color",
          "args": {
            "color": "#22aa22"
          }
        },
        {
          "op": "goto_xy",
          "args": {
            "x": {
              "op": "get_var",
              "args": {
                "name": "t"
              }
            },
            "y": {
              "op": "add",
              "args": {
                "a": -170,
                "b": {
                  "op": "multiply",
                  "args": {
                    "a": {
                      "op": "get_var",
                      "args": {
                        "name": "rabbits"
                      }
                    },
                    "b": 4
                  }
                }
              }
            }
          }
        },
        {
          "op": "pen_down"
        },
        {
          "op": "pen_up"
        },
        {
          "op": "set_pen_color",
          "args": {
            "color": "#cc5500"
          }
        },
        {
          "op": "goto_xy",
          "args": {
            "x": {
              "op": "get_var",
              "args": {
                "name": "t"
              }
            },
            "y": {
              "op": "add",
              "args": {
                "a": -170,
                "b": {
                  "op": "multiply",
                  "args": {
                    "a": {
                      "op": "get_var",
                      "args": {
                        "name": "foxes"
                      }
                    },
                    "b": 4
                  }
                }
              }
            }
          }
        },
        {
          "op": "pen_down"
        },
        {
          "op": "pen_up"
        },
        {
          "op": "change_var",
          "args": {
            "name": "t",
            "delta": 2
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
                    "name": "t"
                  }
                },
                "b": 230
              }
            }
          },
          "body": [
            {
              "op": "set_var",
              "args": {
                "name": "t",
                "value": -230
              }
            }
          ]
        },
        {
          "op": "wait",
          "args": {
            "seconds": 0.5
          }
        }
      ]
    }
  ]
}
```

One dot per series every half second; the x axis is time, y is the count
scaled by 4. A pen that is put down and lifted without moving draws one dot.
When the graph is the whole display, `pen_clear()` at the wrap to start a
fresh sweep.

## Other models in the same shape

- **Infection spread:** person clones wander; a local `sick` (0/1) is stamped
  for one starting clone. A healthy clone that touches a sick one becomes
  sick with a small chance per frame; set `set_effect("color", 100)` when
  sick, and recover after `random(100, 300)` frames. Count `sick_count` and
  graph it.
- **Pendulum:** a local `angle` and angular velocity `w`: `w -= 0.5 *
  sin(angle)`, `angle += w`, then place the bob at `(L * sin(angle), top - L *
  cos(angle))`. The pen can draw the rod each frame if nothing else uses the
  pen.
- **Spring:** `v += -k * (y - rest)`, `v *= 0.98` (damping), `change_y(v)`.
- **Random walk / Brownian motion:** `change_x(random(-3, 3))` and
  `change_y(random(-3, 3))` with the pen down.
- **Game of life / cellular automata:** a list of cells (`0`/`1`), a second
  list for the next generation, neighbours by index arithmetic, and `stamp()`
  per live cell after `pen_clear()`. Keep grids small (20 x 15) - list loops
  are slow.
- **Flocking:** load `clones`. Each boid steers toward a global
  centre-of-mass computed by the original from summed positions.

## Rules that prevent bugs

- **Per-object numbers are locals** stamped before `create_clone`; shared
  constants and counts are globals.
- **Velocity first, then position**, every frame, with a `wait(0.03)`.
- **Clamp, then reflect** at every boundary.
- **Cap every multiplying population** with a global count checked before
  each birth, and keep the count exact on every birth and death path.
- **Guard divisions:** `d > 20` (or similar) before dividing by a distance.
- **`point_towards`/`distance_to` a cloned sprite mean its original** - aim
  at specific sprites, or wander.
- **Reset at green flag:** counts are reset by the spawning scripts before
  their loops, the pen is cleared, and positions and velocities are
  re-stamped.

## Checklist

- [ ] Every moving object has `vx`/`vy` (or equivalent) locals and a
      per-frame update.
- [ ] Boundaries clamp and reflect; damping keeps energy from growing.
- [ ] Populations are capped and counted exactly.
- [ ] Units and constants are written in the plan comment.
- [ ] `notes` explain what the user can change (gravity, bounce, birth rate).
