# Virtual pets

> Use when: a virtual pet or tamagotchi, "take care of", feed and play with a
> pet, a pet simulator, needs or mood meters (hunger, happiness, energy,
> cleanliness), a creature that grows up, gets sad or runs away.

A virtual pet is a **slow simulation with buttons**: a few need meters that
drain on a clock, buttons that refill them, and a pet whose looks and words
follow the lowest meter. The fun is in feedback - the pet should *react*
every time you do something.

## The model

- **Meters are globals from 0 to 100, higher is better:** `full` (not hungry),
  `happy`, `energy`. Avoid names of reporters or blocks (`rest`, `answer`,
  `timer`). Show them with `show_variable(...)` monitors - the simplest
  readable "bars".
- **One clock owns the drain.** A Stage loop with `wait(1)` lowers each meter
  a little and **clamps** them to 0-100. Buttons only raise meters (and
  clamp).
- **Mood is derived, never stored.** The pet's loop checks the meters in
  priority order (asleep > hungry > bored > tired > happy) and picks a
  costume and a line. Nothing else switches its costume, except short
  reaction animations.
- **States change the rules:** `asleep` makes energy rise instead of fall,
  and the feed/play buttons refuse ("Shh, sleeping!").
- **An ending, not a death.** When `full` and `happy` both reach 0, the pet
  "runs away"; `stop_all()` and the green flag starts over. Keep it gentle for
  young users.
- **No saving.** Scratch 1.4 has no cloud or save-state; each green flag is a
  new pet. Say so in `notes` if the user expects persistence.

## Pattern: the life clock (Stage)

```python
@on_flag(target="Stage", label="pet_life")
def pet_life():
    switch_backdrop("bedroom1")
    full = 80
    happy = 80
    energy = 80
    asleep = 0
    age = 0
    show_variable("full")
    show_variable("happy")
    show_variable("energy")
    while not (full < 1 and happy < 1):
        wait(1)
        full -= 2
        happy -= 1
        if asleep == 1:
            energy += 5
        else:
            energy -= 1
        if full < 0:
            full = 0
        if happy < 0:
            happy = 0
        if energy < 0:
            energy = 0
        if energy > 100:
            energy = 100
            asleep = 0
        age += 1
    broadcast("ran_away")
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Stage",
  "label": "pet_life",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "switch_backdrop",
      "args": {
        "backdrop": "bedroom1"
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "full",
        "value": 80
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "happy",
        "value": 80
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "energy",
        "value": 80
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "asleep",
        "value": 0
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "age",
        "value": 0
      }
    },
    {
      "op": "show_variable",
      "args": {
        "name": "full"
      }
    },
    {
      "op": "show_variable",
      "args": {
        "name": "happy"
      }
    },
    {
      "op": "show_variable",
      "args": {
        "name": "energy"
      }
    },
    {
      "op": "repeat_until",
      "args": {
        "condition": {
          "op": "and",
          "args": {
            "a": {
              "op": "less_than",
              "args": {
                "a": {
                  "op": "get_var",
                  "args": {
                    "name": "full"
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
                    "name": "happy"
                  }
                },
                "b": 1
              }
            }
          }
        }
      },
      "body": [
        {
          "op": "wait",
          "args": {
            "seconds": 1
          }
        },
        {
          "op": "change_var",
          "args": {
            "name": "full",
            "delta": -2
          }
        },
        {
          "op": "change_var",
          "args": {
            "name": "happy",
            "delta": -1
          }
        },
        {
          "op": "if_else",
          "args": {
            "condition": {
              "op": "equals",
              "args": {
                "a": {
                  "op": "get_var",
                  "args": {
                    "name": "asleep"
                  }
                },
                "b": 1
              }
            }
          },
          "then": [
            {
              "op": "change_var",
              "args": {
                "name": "energy",
                "delta": 5
              }
            }
          ],
          "else": [
            {
              "op": "change_var",
              "args": {
                "name": "energy",
                "delta": -1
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
                  "op": "get_var",
                  "args": {
                    "name": "full"
                  }
                },
                "b": 0
              }
            }
          },
          "body": [
            {
              "op": "set_var",
              "args": {
                "name": "full",
                "value": 0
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
                  "op": "get_var",
                  "args": {
                    "name": "happy"
                  }
                },
                "b": 0
              }
            }
          },
          "body": [
            {
              "op": "set_var",
              "args": {
                "name": "happy",
                "value": 0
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
                  "op": "get_var",
                  "args": {
                    "name": "energy"
                  }
                },
                "b": 0
              }
            }
          },
          "body": [
            {
              "op": "set_var",
              "args": {
                "name": "energy",
                "value": 0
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
                  "op": "get_var",
                  "args": {
                    "name": "energy"
                  }
                },
                "b": 100
              }
            }
          },
          "body": [
            {
              "op": "set_var",
              "args": {
                "name": "energy",
                "value": 100
              }
            },
            {
              "op": "set_var",
              "args": {
                "name": "asleep",
                "value": 0
              }
            }
          ]
        },
        {
          "op": "change_var",
          "args": {
            "name": "age",
            "delta": 1
          }
        }
      ]
    },
    {
      "op": "broadcast",
      "args": {
        "message": "ran_away"
      }
    }
  ]
}
```

A full pet wakes up by itself (`energy > 100` clears `asleep`). The drain
rates set the pace: about 40 seconds from full to hungry here. For a calmer
pet use `wait(3)`.

## Pattern: the pet's mood and its ending

```python
@on_flag(target="Pet", label="mood")
def mood():
    goto_xy(0, -40)
    set_size(100)
    clear_effects()
    say("")
    show()
    while True:
        if asleep == 1:
            switch_costume("dog2-c")
            set_effect("brightness", -30)
            think("Zzz...")
        elif full < 30:
            clear_effects()
            switch_costume("dog2-b")
            say("I'm hungry!")
        elif happy < 30:
            clear_effects()
            switch_costume("dog2-b")
            say("Play with me?")
        elif energy < 30:
            clear_effects()
            switch_costume("dog2-c")
            say("So tired...")
        else:
            clear_effects()
            switch_costume("dog2-a")
            say("")
        wait(0.3)


@on_receive("ran_away", target="Pet", label="ran_away")
def ran_away():
    stop_other_scripts()
    say_for("Nobody looks after me... bye! (age " + age + ")", 2)
    glide(2, 300, -40)
    hide()
    stop_all()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Pet",
    "label": "mood",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 0,
          "y": -40
        }
      },
      {
        "op": "set_size",
        "args": {
          "percent": 100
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
        "op": "forever",
        "body": [
          {
            "op": "if_else",
            "args": {
              "condition": {
                "op": "equals",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "asleep"
                    }
                  },
                  "b": 1
                }
              }
            },
            "then": [
              {
                "op": "switch_costume",
                "args": {
                  "costume": "dog2-c"
                }
              },
              {
                "op": "set_effect",
                "args": {
                  "effect": "brightness",
                  "value": -30
                }
              },
              {
                "op": "think",
                "args": {
                  "text": "Zzz..."
                }
              }
            ],
            "else": [
              {
                "op": "if_else",
                "args": {
                  "condition": {
                    "op": "less_than",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "full"
                        }
                      },
                      "b": 30
                    }
                  }
                },
                "then": [
                  {
                    "op": "clear_effects"
                  },
                  {
                    "op": "switch_costume",
                    "args": {
                      "costume": "dog2-b"
                    }
                  },
                  {
                    "op": "say",
                    "args": {
                      "text": "I'm hungry!"
                    }
                  }
                ],
                "else": [
                  {
                    "op": "if_else",
                    "args": {
                      "condition": {
                        "op": "less_than",
                        "args": {
                          "a": {
                            "op": "get_var",
                            "args": {
                              "name": "happy"
                            }
                          },
                          "b": 30
                        }
                      }
                    },
                    "then": [
                      {
                        "op": "clear_effects"
                      },
                      {
                        "op": "switch_costume",
                        "args": {
                          "costume": "dog2-b"
                        }
                      },
                      {
                        "op": "say",
                        "args": {
                          "text": "Play with me?"
                        }
                      }
                    ],
                    "else": [
                      {
                        "op": "if_else",
                        "args": {
                          "condition": {
                            "op": "less_than",
                            "args": {
                              "a": {
                                "op": "get_var",
                                "args": {
                                  "name": "energy"
                                }
                              },
                              "b": 30
                            }
                          }
                        },
                        "then": [
                          {
                            "op": "clear_effects"
                          },
                          {
                            "op": "switch_costume",
                            "args": {
                              "costume": "dog2-c"
                            }
                          },
                          {
                            "op": "say",
                            "args": {
                              "text": "So tired..."
                            }
                          }
                        ],
                        "else": [
                          {
                            "op": "clear_effects"
                          },
                          {
                            "op": "switch_costume",
                            "args": {
                              "costume": "dog2-a"
                            }
                          },
                          {
                            "op": "say",
                            "args": {
                              "text": ""
                            }
                          }
                        ]
                      }
                    ]
                  }
                ]
              }
            ]
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.3
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Pet",
    "label": "ran_away",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "ran_away"
      }
    },
    "body": [
      {
        "op": "stop_other_scripts"
      },
      {
        "op": "say_for",
        "args": {
          "text": {
            "op": "join",
            "args": {
              "a": {
                "op": "join",
                "args": {
                  "a": "Nobody looks after me... bye! (age ",
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "age"
                    }
                  }
                }
              },
              "b": ")"
            }
          },
          "seconds": 2
        }
      },
      {
        "op": "glide",
        "args": {
          "seconds": 2,
          "x": 300,
          "y": -40
        }
      },
      {
        "op": "hide"
      },
      {
        "op": "stop_all"
      }
    ]
  }
]
```

`stop_other_scripts()` stops the mood loop first, so it cannot overwrite the
goodbye. Check the costume names in the context: the three `dog2` costumes
are different poses, so match them to the moods in `notes` if they are not
obvious.

## Pattern: care buttons with reactions

```python
@on_flag(target="FeedButton", label="feed_label")
def feed_label():
    goto_xy(-150, -150)
    show()
    say("Feed")


@on_click(target="FeedButton", label="feed")
def feed():
    if asleep == 1:
        say_for("Shh, sleeping!", 1)
    else:
        full += 25
        if full > 100:
            full = 100
        broadcast("food_fly")
    say("Feed")


@on_flag(target="Food", label="food_reset")
def food_reset():
    hide()


@on_receive("food_fly", target="Food", label="food_fly")
def food_fly():
    goto_xy(-150, -110)
    show()
    glide(0.6, 0, -40)
    hide()


@on_click(target="PlayButton", label="play")
def play():
    if asleep == 0 and energy > 10:
        happy += 20
        energy -= 10
        if happy > 100:
            happy = 100
        broadcast("pet_jump")


@on_receive("pet_jump", target="Pet", label="pet_jump")
def pet_jump():
    for _ in range(2):
        for _ in range(6):
            change_y(10)
            wait(0.03)
        for _ in range(6):
            change_y(-10)
            wait(0.03)


@on_click(target="SleepButton", label="sleep_toggle")
def sleep_toggle():
    if asleep == 0:
        asleep = 1
    else:
        asleep = 0
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "FeedButton",
    "label": "feed_label",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": -150,
          "y": -150
        }
      },
      {
        "op": "show"
      },
      {
        "op": "say",
        "args": {
          "text": "Feed"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "FeedButton",
    "label": "feed",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "if_else",
        "args": {
          "condition": {
            "op": "equals",
            "args": {
              "a": {
                "op": "get_var",
                "args": {
                  "name": "asleep"
                }
              },
              "b": 1
            }
          }
        },
        "then": [
          {
            "op": "say_for",
            "args": {
              "text": "Shh, sleeping!",
              "seconds": 1
            }
          }
        ],
        "else": [
          {
            "op": "change_var",
            "args": {
              "name": "full",
              "delta": 25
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
                      "name": "full"
                    }
                  },
                  "b": 100
                }
              }
            },
            "body": [
              {
                "op": "set_var",
                "args": {
                  "name": "full",
                  "value": 100
                }
              }
            ]
          },
          {
            "op": "broadcast",
            "args": {
              "message": "food_fly"
            }
          }
        ]
      },
      {
        "op": "say",
        "args": {
          "text": "Feed"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Food",
    "label": "food_reset",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "hide"
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Food",
    "label": "food_fly",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "food_fly"
      }
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": -150,
          "y": -110
        }
      },
      {
        "op": "show"
      },
      {
        "op": "glide",
        "args": {
          "seconds": 0.6,
          "x": 0,
          "y": -40
        }
      },
      {
        "op": "hide"
      }
    ]
  },
  {
    "action": "add_script",
    "target": "PlayButton",
    "label": "play",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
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
                      "name": "asleep"
                    }
                  },
                  "b": 0
                }
              },
              "b": {
                "op": "greater_than",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "energy"
                    }
                  },
                  "b": 10
                }
              }
            }
          }
        },
        "body": [
          {
            "op": "change_var",
            "args": {
              "name": "happy",
              "delta": 20
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "energy",
              "delta": -10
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
                      "name": "happy"
                    }
                  },
                  "b": 100
                }
              }
            },
            "body": [
              {
                "op": "set_var",
                "args": {
                  "name": "happy",
                  "value": 100
                }
              }
            ]
          },
          {
            "op": "broadcast",
            "args": {
              "message": "pet_jump"
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Pet",
    "label": "pet_jump",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "pet_jump"
      }
    },
    "body": [
      {
        "op": "repeat",
        "args": {
          "count": 2
        },
        "body": [
          {
            "op": "repeat",
            "args": {
              "count": 6
            },
            "body": [
              {
                "op": "change_y",
                "args": {
                  "dy": 10
                }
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
            "op": "repeat",
            "args": {
              "count": 6
            },
            "body": [
              {
                "op": "change_y",
                "args": {
                  "dy": -10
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
    ]
  },
  {
    "action": "add_script",
    "target": "SleepButton",
    "label": "sleep_toggle",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "if_else",
        "args": {
          "condition": {
            "op": "equals",
            "args": {
              "a": {
                "op": "get_var",
                "args": {
                  "name": "asleep"
                }
              },
              "b": 0
            }
          }
        },
        "then": [
          {
            "op": "set_var",
            "args": {
              "name": "asleep",
              "value": 1
            }
          }
        ],
        "else": [
          {
            "op": "set_var",
            "args": {
              "name": "asleep",
              "value": 0
            }
          }
        ]
      }
    ]
  }
]
```

`PlayButton` (at `(0, -150)`) and `SleepButton` (at `(150, -150)`) get the
same label script as `FeedButton` with their own text. Each button's bubble
is its label; after `say_for` the label is restored with `say(...)`.

## Growing the game

- **Growing up:** `age` counts seconds. At `age > 120` broadcast `grow` once
  (`wait_until(age > 120)` in a Pet flag script), switch to a bigger costume
  or `set_size(130)`, and say "I grew up!".
- **Cleanliness:** a `clean` meter, a `Mess` clone dropped every 30 seconds,
  and a click on the mess deletes it and raises `clean`.
- **Mini-game to earn happiness:** clicking the pet when it says "Catch!"
  scores; or start a short game with `broadcast("minigame")` (see `scenes` if
  it needs its own screen).
- **Coins and a shop:** play earns coins; food costs coins - see
  `clicker-idle` for the economy rules.
- **Stat bars as art:** monitors are the readable default. For drawn bars, a
  hidden `Bars` sprite redraws three pen lines every second after
  `pen_clear()` - only if nothing else uses the pen.

## Rules that prevent bugs

- **Clamp after every change**, in the script that changed the meter.
- **One clock** drains; the buttons never run their own loops.
- **Mood is one loop that owns the costume and bubble.** Reactions that need
  the pet (jump, eat) move it but do not switch its costume, or the loop
  overwrites them.
- **Sleeping blocks actions** that make no sense asleep, with feedback.
- **Reset every meter and state at green flag** in the clock's script; the pet
  resets its position, size, effects and bubble.
- **Buttons are separate sprites** (different labels and rules), not clones.

## Checklist

- [ ] Meters are 0-100 globals, shown as monitors, drained by one Stage clock,
      clamped.
- [ ] The pet's costume and words come from the meters in priority order.
- [ ] Every button gives visible feedback and respects `asleep`.
- [ ] There is an ending, and the green flag starts a fresh pet.
- [ ] `notes` say what each button does and how fast the meters drain.
