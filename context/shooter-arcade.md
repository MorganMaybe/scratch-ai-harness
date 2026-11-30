# Shooters and arcade action

> Use when: a shooter - space shooter, top-down shooter, tank or turret game,
> invaders-style rows of enemies, asteroid blasting - or the request mentions
> aiming, firing, bullets or lasers with a cooldown, enemy waves, hit points,
> or a boss.

A shooter is three clone families and a few numbers: the **player** aims and
fires, **bullets** are short-lived clones, **enemies** are clones with their
own hit points, spawned in waves. This pack is self-contained, but the
`clones` pack has the full clone semantics if you need more.

## The model

- **Ship**: one sprite. It moves with keys, aims at the mouse
  (`point_towards("mouse-pointer")`) or rotates with arrows, owns `score` and
  `lives`, and ends the game.
- **Bullet**: a hidden template. Its original runs the gun loop: when fire is
  held and the cooldown has passed, it jumps to the ship, copies the ship's
  direction and `create_clone("myself")`. Each clone flies straight until
  the edge, then `delete_clone()`.
- **Enemy**: a hidden template. Its original runs the wave loop. Each clone
  has a local `hp`, chases or drifts, takes damage from `Bullet`, and
  deletes itself when `hp` runs out.
- **Cooldown is time, not frames:** fire only when `timer() > next_shot`, then
  `next_shot = timer() + 0.25`. Reset the timer at green flag.
- **Count enemies yourself.** Clones cannot be counted, so the spawner adds 1
  to `alive` **before** each `create_clone` and every dying clone subtracts
  1. A wave is over when `alive < 1`.
- **Game over: `stop_all()`.** When `lives` runs out, the ship says the final
  score and calls `stop_all()`. That freezes every loop and clone in place,
  and the green flag restarts cleanly.

## The hit handshake (read this before writing collisions)

Scripts take turns within a frame. If a bullet deletes itself the moment it
touches an enemy, the enemy's own `touching("Bullet")` test may run after
that and miss the hit. So:

1. The **bullet** stops when it touches an enemy, waits `0.06` and only then
   runs `delete_clone()`. That gives every enemy a frame to see it.
2. The **enemy** is the one that takes damage. After a hit it flashes for
   `0.1` seconds before testing again, so one bullet never counts twice.
3. **Enemy-ship contact is decided by the enemy**: it takes a life, sets
   its own `hp = -1` (dead, no points) and leaves. The ship only reacts to
   the `hit` broadcast.

## Pattern: the ship

```python
@on_flag(target="Ship", label="ship_control")
def ship_control():
    goto_xy(0, -130)
    set_size(50)
    clear_effects()
    say("")
    show()
    score = 0
    lives = 3
    reset_timer()
    while True:
        if key_pressed("a"):
            change_x(-5)
        if key_pressed("d"):
            change_x(5)
        if key_pressed("w"):
            change_y(5)
        if key_pressed("s"):
            change_y(-5)
        point_towards("mouse-pointer")
        if lives < 1:
            say("Game over! Score: " + score)
            stop_all()
        wait(0.03)


@on_receive("hit", target="Ship", label="ship_hit")
def ship_hit():
    set_effect("ghost", 60)
    wait(0.5)
    clear_effects()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Ship",
    "label": "ship_control",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 0,
          "y": -130
        }
      },
      {
        "op": "set_size",
        "args": {
          "percent": 50
        }
      },
      {
        "op": "clear_effects"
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
          "name": "score",
          "value": 0
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "lives",
          "value": 3
        }
      },
      {
        "op": "reset_timer"
      },
      {
        "op": "forever",
        "body": [
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "key_pressed",
                "args": {
                  "key": "a"
                }
              }
            },
            "body": [
              {
                "op": "change_x",
                "args": {
                  "dx": -5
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
                  "key": "d"
                }
              }
            },
            "body": [
              {
                "op": "change_x",
                "args": {
                  "dx": 5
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
                  "key": "w"
                }
              }
            },
            "body": [
              {
                "op": "change_y",
                "args": {
                  "dy": 5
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
                  "key": "s"
                }
              }
            },
            "body": [
              {
                "op": "change_y",
                "args": {
                  "dy": -5
                }
              }
            ]
          },
          {
            "op": "point_towards",
            "args": {
              "target": "mouse-pointer"
            }
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "less_than",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "lives"
                    }
                  },
                  "b": 1
                }
              }
            },
            "body": [
              {
                "op": "say",
                "args": {
                  "text": {
                    "op": "join",
                    "args": {
                      "a": "Game over! Score: ",
                      "b": {
                        "op": "get_var",
                        "args": {
                          "name": "score"
                        }
                      }
                    }
                  }
                }
              },
              {
                "op": "stop_all"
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
    "target": "Ship",
    "label": "ship_hit",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "hit"
      }
    },
    "body": [
      {
        "op": "set_effect",
        "args": {
          "effect": "ghost",
          "value": 60
        }
      },
      {
        "op": "wait",
        "args": {
          "seconds": 0.5
        }
      },
      {
        "op": "clear_effects"
      }
    ]
  }
]
```

WASD moves and the mouse aims, so the arrow keys stay free. For asteroid-style
controls use `turn_right(5)`/`turn_left(5)` on the left and right arrows and
`move(4)` on up, and drop `point_towards`.

## Pattern: the gun and its bullets

```python
@on_flag(target="Bullet", label="gun")
def gun():
    hide()
    set_size(15)
    next_shot = 0
    while True:
        if (key_pressed("space") or mouse_down()) and timer() > next_shot:
            goto_sprite("Ship")
            point_in_direction(attribute_of("direction", "Ship"))
            create_clone("myself")
            next_shot = timer() + 0.25
        wait(0.03)


@on_clone_start(target="Bullet", label="bullet_fly")
def bullet_fly():
    show()
    move(25)
    while not touching("edge"):
        move(12)
        if touching("Enemy"):
            wait(0.06)
            delete_clone()
        wait(0.03)
    delete_clone()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Bullet",
    "label": "gun",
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
          "percent": 15
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "next_shot",
          "value": 0
        }
      },
      {
        "op": "forever",
        "body": [
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "and",
                "args": {
                  "a": {
                    "op": "or",
                    "args": {
                      "a": {
                        "op": "key_pressed",
                        "args": {
                          "key": "space"
                        }
                      },
                      "b": {
                        "op": "mouse_down"
                      }
                    }
                  },
                  "b": {
                    "op": "greater_than",
                    "args": {
                      "a": {
                        "op": "timer"
                      },
                      "b": {
                        "op": "get_var",
                        "args": {
                          "name": "next_shot"
                        }
                      }
                    }
                  }
                }
              }
            },
            "body": [
              {
                "op": "goto_sprite",
                "args": {
                  "target": "Ship"
                }
              },
              {
                "op": "point_in_direction",
                "args": {
                  "degrees": {
                    "op": "attribute_of",
                    "args": {
                      "attribute": "direction",
                      "target": "Ship"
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
                "op": "set_var",
                "args": {
                  "name": "next_shot",
                  "value": {
                    "op": "add",
                    "args": {
                      "a": {
                        "op": "timer"
                      },
                      "b": 0.25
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
  },
  {
    "action": "add_script",
    "target": "Bullet",
    "label": "bullet_fly",
    "hat": {
      "op": "when_clone_start"
    },
    "body": [
      {
        "op": "show"
      },
      {
        "op": "move",
        "args": {
          "steps": 25
        }
      },
      {
        "op": "repeat_until",
        "args": {
          "condition": {
            "op": "touching",
            "args": {
              "target": "edge"
            }
          }
        },
        "body": [
          {
            "op": "move",
            "args": {
              "steps": 12
            }
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "touching",
                "args": {
                  "target": "Enemy"
                }
              }
            },
            "body": [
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
            "op": "wait",
            "args": {
              "seconds": 0.03
            }
          }
        ]
      },
      {
        "op": "delete_clone"
      }
    ]
  }
]
```

`next_shot` is local to Bullet. `Geometry/line.png` lies along the sprite's
direction, so a scaled-down bar reads as a laser bolt. The first `move(25)`
starts the bullet in front of the ship instead of inside it.

## Pattern: enemy waves with hit points

```python
@on_flag(target="Enemy", label="waves")
def waves():
    hide()
    set_size(50)
    wave = 1
    alive = 0
    while True:
        for _ in range(wave + 2):
            goto_xy(random(-220, 220), 170)
            hp = wave
            alive += 1
            create_clone("myself")
            wait(0.6)
        wait_until(alive < 1)
        wave += 1
        wait(1)


@on_clone_start(target="Enemy", label="enemy_attack")
def enemy_attack():
    show()
    while hp > 0:
        point_towards("Ship")
        move(1.5)
        next_costume()
        if touching("Bullet"):
            hp -= 1
            set_effect("brightness", 60)
            wait(0.1)
            clear_effects()
        if touching("Ship"):
            lives -= 1
            broadcast("hit")
            hp = -1
        wait(0.03)
    if hp == 0:
        score += 10
    alive -= 1
    delete_clone()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Enemy",
    "label": "waves",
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
          "percent": 50
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "wave",
          "value": 1
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "alive",
          "value": 0
        }
      },
      {
        "op": "forever",
        "body": [
          {
            "op": "repeat",
            "args": {
              "count": {
                "op": "add",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "wave"
                    }
                  },
                  "b": 2
                }
              }
            },
            "body": [
              {
                "op": "goto_xy",
                "args": {
                  "x": {
                    "op": "random",
                    "args": {
                      "from": -220,
                      "to": 220
                    }
                  },
                  "y": 170
                }
              },
              {
                "op": "set_var",
                "args": {
                  "name": "hp",
                  "value": {
                    "op": "get_var",
                    "args": {
                      "name": "wave"
                    }
                  }
                }
              },
              {
                "op": "change_var",
                "args": {
                  "name": "alive",
                  "delta": 1
                }
              },
              {
                "op": "create_clone",
                "args": {
                  "target": "myself"
                }
              },
              {
                "op": "wait",
                "args": {
                  "seconds": 0.6
                }
              }
            ]
          },
          {
            "op": "wait_until",
            "args": {
              "condition": {
                "op": "less_than",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "alive"
                    }
                  },
                  "b": 1
                }
              }
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "wave",
              "delta": 1
            }
          },
          {
            "op": "wait",
            "args": {
              "seconds": 1
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Enemy",
    "label": "enemy_attack",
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
                      "name": "hp"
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
            "op": "point_towards",
            "args": {
              "target": "Ship"
            }
          },
          {
            "op": "move",
            "args": {
              "steps": 1.5
            }
          },
          {
            "op": "next_costume"
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "touching",
                "args": {
                  "target": "Bullet"
                }
              }
            },
            "body": [
              {
                "op": "change_var",
                "args": {
                  "name": "hp",
                  "delta": -1
                }
              },
              {
                "op": "set_effect",
                "args": {
                  "effect": "brightness",
                  "value": 60
                }
              },
              {
                "op": "wait",
                "args": {
                  "seconds": 0.1
                }
              },
              {
                "op": "clear_effects"
              }
            ]
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "touching",
                "args": {
                  "target": "Ship"
                }
              }
            },
            "body": [
              {
                "op": "change_var",
                "args": {
                  "name": "lives",
                  "delta": -1
                }
              },
              {
                "op": "broadcast",
                "args": {
                  "message": "hit"
                }
              },
              {
                "op": "set_var",
                "args": {
                  "name": "hp",
                  "value": -1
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
        "op": "if",
        "args": {
          "condition": {
            "op": "equals",
            "args": {
              "a": {
                "op": "get_var",
                "args": {
                  "name": "hp"
                }
              },
              "b": 0
            }
          }
        },
        "body": [
          {
            "op": "change_var",
            "args": {
              "name": "score",
              "delta": 10
            }
          }
        ]
      },
      {
        "op": "change_var",
        "args": {
          "name": "alive",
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

`hp` is local to Enemy and stamped before each clone, so wave 3 enemies take 3
hits. `hp == 0` means shot down (points), `-1` means crashed into the ship (no
points). Both paths reach `alive -= 1` and `delete_clone()`.

## Variations

- **Invaders-style rows:** stamp a grid of enemy clones (nested loops: see
  the `clones` grid pattern). Every clone steps sideways together; when a
  global `edge_hit` is set by any clone at the edge, all of them
  `change_y(-20)` on the next `march` broadcast and reverse a global `dir`.
- **Enemy fire:** each enemy clone has `if random(1, 200) == 1:` and then
  `create_clone("EnemyShot")`. Make `EnemyShot` its own hidden template whose
  clones `point_towards("Ship")` once and fly; the shot, not the ship,
  decides the hit, as in the handshake.
- **Boss:** a plain sprite (not a clone) with a global `boss_hp`; shown when
  `wave == 5`. Show a health bar with `show_variable("boss_hp")`, or `say`
  it.
- **Power-ups:** a pickup clone that sets `fire_delay` (global) to `0.1` for 5
  seconds; the gun uses `next_shot = timer() + fire_delay`.
- **Health instead of lives:** `health` starts at 100 and drops by 20 per hit;
  show it with `show_variable("health")`.

## Rules that prevent bugs

- **Never spawn from a script clones also run.** The gun and the wave loop
  are green-flag scripts of the originals. A `@on_key("space")` script on
  Bullet that clones would run in every live bullet and multiply.
- **Templates hide, clones show.** Both originals `hide()` at green flag; the
  first line of every `@on_clone_start` is `show()`.
- **Every clone ends with `delete_clone()`**, on every exit path: off the
  edge, shot, crashed.
- **The flag script that loops on a global resets it**, before its loop:
  the ship resets `score`/`lives`, the wave loop resets `wave`/`alive`.
- **Keep the population in the tens.** Use a cooldown of 0.15 s or more,
  about 10 enemies per wave at most, and delete bullets at the edge.
- **`touching` ignores hidden sprites.** A bullet that hides instead of
  deleting stops counting as a hit; it does not linger invisibly.
- **Name the controls** in `notes`: "WASD to move, aim with the mouse, click
  or hold space to fire".

## Checklist

- [ ] Ship, Bullet template and Enemy template exist before the defs.
- [ ] Fire uses a timer cooldown; bullets move out of the ship and die at the
      edge.
- [ ] Enemies keep `hp` as a local stamped per clone; the enemy decides its
      own hits (handshake).
- [ ] `alive` goes up before each spawn and down on every death.
- [ ] Game over is reachable (`lives < 1` -> final score -> `stop_all()`).
