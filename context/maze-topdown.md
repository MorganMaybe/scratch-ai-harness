# Mazes and top-down movement

> Use when: a maze, labyrinth, dungeon or top-down adventure/RPG - a
> character seen from above that walks in four or eight directions, bumps into
> walls, collects keys, opens doors, avoids ghosts and reaches an exit.

A top-down world is flat: `x`/`y` are the floor, there is no gravity, and the
only physics is **"do not walk through walls"**. Get that one rule right and
everything else (keys, doors, enemies, exits) is a `touching` test.

## The model

- **Walls are sprites, not backdrop colours.** The model cannot see a
  backdrop, so it cannot know which colour is a wall. Build walls from
  `Geometry/line.png` bars (direction `90` horizontal, `0` vertical, scaled
  with `size`) - one `Wall` template plus clones placed from lists. Then
  `touching("Wall")` sees every wall. If the user drew their own maze
  backdrop, ask which colour the walls are and use `touching_color` with that
  exact `#rrggbb`.
- **Move, test, undo.** Each frame: move a few steps on **one axis**, and if
  the player is now touching a wall, move straight back. Test x and y
  separately so the player slides along a wall instead of sticking to it.
- **Small steps.** A step of 3-5 per frame at `wait(0.03)`. A step larger than
  a wall's thickness lets the player tunnel through.
- **A small player.** Shrink the player (`size` 30-50) so it fits the
  corridors; corridors should be at least 1.5x the player's width.
- **Doors are walls that hide.** A hidden sprite is never `touching`, so a door
  that `hide()`s stops blocking. Key pickup broadcasts `door_open`.
- **One owner for win/lose.** The player's loop runs `while won == 0:` and
  resets `won` before the loop; the goal only sets `won = 1`.

## Pattern: four-way movement that stops at walls

```python
@on_flag(target="Player", label="walk")
def player_walk():
    goto_xy(-200, -150)
    point_in_direction(90)
    set_size(40)
    say("")
    show()
    won = 0
    while won == 0:
        if key_pressed("right arrow"):
            point_in_direction(90)
            change_x(4)
            if touching("Wall") or touching("Door"):
                change_x(-4)
        if key_pressed("left arrow"):
            point_in_direction(-90)
            change_x(-4)
            if touching("Wall") or touching("Door"):
                change_x(4)
        if key_pressed("up arrow"):
            change_y(4)
            if touching("Wall") or touching("Door"):
                change_y(-4)
        if key_pressed("down arrow"):
            change_y(-4)
            if touching("Wall") or touching("Door"):
                change_y(4)
        wait(0.03)
    say("You escaped!")
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Player",
  "label": "walk",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "goto_xy",
      "args": {
        "x": -200,
        "y": -150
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
        "percent": 40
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
    },
    {
      "op": "set_var",
      "args": {
        "name": "won",
        "value": 0
      }
    },
    {
      "op": "repeat_until",
      "args": {
        "condition": {
          "op": "not",
          "args": {
            "a": {
              "op": "equals",
              "args": {
                "a": {
                  "op": "get_var",
                  "args": {
                    "name": "won"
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
              "op": "point_in_direction",
              "args": {
                "degrees": 90
              }
            },
            {
              "op": "change_x",
              "args": {
                "dx": 4
              }
            },
            {
              "op": "if",
              "args": {
                "condition": {
                  "op": "or",
                  "args": {
                    "a": {
                      "op": "touching",
                      "args": {
                        "target": "Wall"
                      }
                    },
                    "b": {
                      "op": "touching",
                      "args": {
                        "target": "Door"
                      }
                    }
                  }
                }
              },
              "body": [
                {
                  "op": "change_x",
                  "args": {
                    "dx": -4
                  }
                }
              ]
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
              "op": "point_in_direction",
              "args": {
                "degrees": -90
              }
            },
            {
              "op": "change_x",
              "args": {
                "dx": -4
              }
            },
            {
              "op": "if",
              "args": {
                "condition": {
                  "op": "or",
                  "args": {
                    "a": {
                      "op": "touching",
                      "args": {
                        "target": "Wall"
                      }
                    },
                    "b": {
                      "op": "touching",
                      "args": {
                        "target": "Door"
                      }
                    }
                  }
                }
              },
              "body": [
                {
                  "op": "change_x",
                  "args": {
                    "dx": 4
                  }
                }
              ]
            }
          ]
        },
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
              "op": "change_y",
              "args": {
                "dy": 4
              }
            },
            {
              "op": "if",
              "args": {
                "condition": {
                  "op": "or",
                  "args": {
                    "a": {
                      "op": "touching",
                      "args": {
                        "target": "Wall"
                      }
                    },
                    "b": {
                      "op": "touching",
                      "args": {
                        "target": "Door"
                      }
                    }
                  }
                }
              },
              "body": [
                {
                  "op": "change_y",
                  "args": {
                    "dy": -4
                  }
                }
              ]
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
              "op": "change_y",
              "args": {
                "dy": -4
              }
            },
            {
              "op": "if",
              "args": {
                "condition": {
                  "op": "or",
                  "args": {
                    "a": {
                      "op": "touching",
                      "args": {
                        "target": "Wall"
                      }
                    },
                    "b": {
                      "op": "touching",
                      "args": {
                        "target": "Door"
                      }
                    }
                  }
                }
              },
              "body": [
                {
                  "op": "change_y",
                  "args": {
                    "dy": 4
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
    },
    {
      "op": "say",
      "args": {
        "text": "You escaped!"
      }
    }
  ]
}
```

The Player is created with `rotation_style="left-right"`, so facing left
flips the costume instead of turning it upside down. For a character that
should face all four ways, use `all around` and `point_in_direction(0)` /
`point_in_direction(180)` on up/down too - but a rotating costume can then
clip into walls, so keep it small. Eight-way movement falls out of the same
script: two arrow keys at once run two branches.

## Pattern: a maze built from wall lists

Four parallel lists describe the walls: centre `x`, centre `y`, direction
(`90` horizontal, `0` vertical) and size. The `Wall` template stamps one
clone per row and stays hidden.

```python
@on_flag(target="Wall", label="build_maze")
def build_maze():
    hide()
    i = 1
    while i <= list_length("wall_x"):
        goto_xy(list_item(i, "wall_x"), list_item(i, "wall_y"))
        point_in_direction(list_item(i, "wall_dir"))
        set_size(list_item(i, "wall_size"))
        create_clone("myself")
        i += 1


@on_clone_start(target="Wall", label="wall_show")
def wall_show():
    show()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Wall",
    "label": "build_maze",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "hide"
      },
      {
        "op": "set_var",
        "args": {
          "name": "i",
          "value": 1
        }
      },
      {
        "op": "repeat_until",
        "args": {
          "condition": {
            "op": "not",
            "args": {
              "a": {
                "op": "or",
                "args": {
                  "a": {
                    "op": "less_than",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "i"
                        }
                      },
                      "b": {
                        "op": "list_length",
                        "args": {
                          "list": "wall_x"
                        }
                      }
                    }
                  },
                  "b": {
                    "op": "equals",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "i"
                        }
                      },
                      "b": {
                        "op": "list_length",
                        "args": {
                          "list": "wall_x"
                        }
                      }
                    }
                  }
                }
              }
            }
          }
        },
        "body": [
          {
            "op": "goto_xy",
            "args": {
              "x": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "i"
                    }
                  },
                  "list": "wall_x"
                }
              },
              "y": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "i"
                    }
                  },
                  "list": "wall_y"
                }
              }
            }
          },
          {
            "op": "point_in_direction",
            "args": {
              "degrees": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "i"
                    }
                  },
                  "list": "wall_dir"
                }
              }
            }
          },
          {
            "op": "set_size",
            "args": {
              "percent": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "i"
                    }
                  },
                  "list": "wall_size"
                }
              }
            }
          },
          {
            "op": "create_clone",
            "args": {
              "target": "myself"
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "i",
              "delta": 1
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Wall",
    "label": "wall_show",
    "hat": {
      "op": "when_clone_start"
    },
    "body": [
      {
        "op": "show"
      }
    ]
  }
]
```

- Create the lists at module level with literal `items` (for example
  `create_list("wall_x", items=[0, -120, 120, 0])`), one entry per wall, all
  four lists the same length. A border is four walls: top, bottom, left,
  right.
- `i` is a local of `Wall`. The loop yields once per pass, so 20 walls take
  about 20 frames; that is fine at green flag.
- Edit the maze by editing the lists - the scripts never change.
- **Pen-drawn alternative:** a `Builder` sprite draws the walls with
  `set_pen_color("#0000ff")` and `set_pen_size(8)`, and the player tests
  `touching_color("#0000ff")` instead of `touching("Wall")`. The colour is
  then known for sure because the project drew it. Start with `pen_clear()`.

## Pattern: key, locked door and exit

```python
@on_flag(target="Key", label="key_pickup")
def key_pickup():
    goto_xy(150, -120)
    show()
    wait_until(touching("Player"))
    hide()
    broadcast("door_open")


@on_flag(target="Door", label="door_reset")
def door_reset():
    goto_xy(120, 140)
    point_in_direction(0)
    show()


@on_receive("door_open", target="Door", label="door_open")
def door_open():
    hide()


@on_flag(target="Goal", label="goal")
def goal_wait():
    goto_xy(200, 150)
    show()
    wait_until(touching("Player"))
    won = 1
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Key",
    "label": "key_pickup",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 150,
          "y": -120
        }
      },
      {
        "op": "show"
      },
      {
        "op": "wait_until",
        "args": {
          "condition": {
            "op": "touching",
            "args": {
              "target": "Player"
            }
          }
        }
      },
      {
        "op": "hide"
      },
      {
        "op": "broadcast",
        "args": {
          "message": "door_open"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Door",
    "label": "door_reset",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 120,
          "y": 140
        }
      },
      {
        "op": "point_in_direction",
        "args": {
          "degrees": 0
        }
      },
      {
        "op": "show"
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Door",
    "label": "door_open",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "door_open"
      }
    },
    "body": [
      {
        "op": "hide"
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Goal",
    "label": "goal",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 200,
          "y": 150
        }
      },
      {
        "op": "show"
      },
      {
        "op": "wait_until",
        "args": {
          "condition": {
            "op": "touching",
            "args": {
              "target": "Player"
            }
          }
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "won",
          "value": 1
        }
      }
    ]
  }
]
```

The Door must be `show()`n again at green flag, or the second run starts with
the door already open. Several keys and doors: give each pair its own
broadcast (`door1_open`, `door2_open`), or count keys in a global and open the
door when `keys == 3`.

## Pattern: a ghost that patrols and chases

```python
@on_flag(target="Ghost", label="haunt")
def ghost_haunt():
    goto_xy(0, 0)
    set_effect("ghost", 30)
    show()
    while won == 0:
        if distance_to("Player") < 120:
            point_towards("Player")
        move(2)
        if touching("Wall") or touching("edge"):
            move(-2)
            turn_right(random(90, 180))
        if touching("Player"):
            broadcast("caught")
            goto_xy(0, 0)
        wait(0.03)


@on_receive("caught", target="Player", label="caught")
def player_caught():
    goto_xy(-200, -150)
    say_for("Caught!", 1)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Ghost",
    "label": "haunt",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 0,
          "y": 0
        }
      },
      {
        "op": "set_effect",
        "args": {
          "effect": "ghost",
          "value": 30
        }
      },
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
                "op": "equals",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "won"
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
            "op": "if",
            "args": {
              "condition": {
                "op": "less_than",
                "args": {
                  "a": {
                    "op": "distance_to",
                    "args": {
                      "target": "Player"
                    }
                  },
                  "b": 120
                }
              }
            },
            "body": [
              {
                "op": "point_towards",
                "args": {
                  "target": "Player"
                }
              }
            ]
          },
          {
            "op": "move",
            "args": {
              "steps": 2
            }
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "or",
                "args": {
                  "a": {
                    "op": "touching",
                    "args": {
                      "target": "Wall"
                    }
                  },
                  "b": {
                    "op": "touching",
                    "args": {
                      "target": "edge"
                    }
                  }
                }
              }
            },
            "body": [
              {
                "op": "move",
                "args": {
                  "steps": -2
                }
              },
              {
                "op": "turn_right",
                "args": {
                  "degrees": {
                    "op": "random",
                    "args": {
                      "from": 90,
                      "to": 180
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
                "op": "touching",
                "args": {
                  "target": "Player"
                }
              }
            },
            "body": [
              {
                "op": "broadcast",
                "args": {
                  "message": "caught"
                }
              },
              {
                "op": "goto_xy",
                "args": {
                  "x": 0,
                  "y": 0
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
  },
  {
    "action": "add_script",
    "target": "Player",
    "label": "caught",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "caught"
      }
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": -200,
          "y": -150
        }
      },
      {
        "op": "say_for",
        "args": {
          "text": "Caught!",
          "seconds": 1
        }
      }
    ]
  }
]
```

The ghost moves back out of walls the same way the player does, then picks a
new heading. It sends the player home and jumps back to its own start, so one
touch is one catch. For several enemies, make the ghost a clone template (load
`clones`) with a local heading per clone.

## Grid-step movement (Pac-Man-style corridors, tile RPGs)

Smooth movement is the default. For movement one tile at a time:

- Use `@on_key("right arrow")` hats: `change_x(30)`, then undo with
  `change_x(-30)` if touching a wall. One key press is one tile.
- Keep the walls on the same 30-pixel grid as the player, so a step always
  lands in a cell centre.
- A level stored as a list of row strings (`"#..#"`) can be read with
  `letter_of`; the `scrolling` pack's tile-map pattern shows the stamping
  loop.

## Rules that prevent bugs

- **Test and undo on the same axis, in the same frame.** Moving x and y and
  then testing once cannot tell which axis hit the wall; the player freezes
  against every wall.
- **Undo exactly what you moved.** `change_x(4)` is undone by `change_x(-4)`.
  `move(4)` is undone by `move(-4)` only if the direction did not change in
  between.
- **No `bounce()` in a maze.** It turns the sprite at the stage edge only and
  ignores walls. Use the border walls and the undo instead.
- **Hidden things never collide.** Hiding the door opens it; hiding the
  template wall is fine because its clones are shown. A wall made invisible
  with `set_effect("ghost", 100)` still blocks.
- **Reset every piece at green flag:** the player's position, the key shown,
  the door shown, `won = 0`, the ghost at its start. The wall clones are
  rebuilt (the flag deletes old clones first).
- **Costume rotation centres.** A big or off-centre costume makes the player
  stick on corners. Shrink it, and keep `rotation_style` `left-right` or
  `don't rotate`.
- **Name the controls** in `notes`: "arrow keys to move, find the key, reach
  the bananas".

## Checklist

- [ ] Walls are sprites (or pen lines in a known colour), never a guessed
      backdrop colour.
- [ ] Every arrow branch moves one axis, tests every blocking sprite, and
      undoes.
- [ ] Step size is smaller than the wall thickness; the player is small enough
      for the corridors.
- [ ] Doors hide to open and are shown again at green flag.
- [ ] One loop owns `won`, resets it before the loop and stops on it.
