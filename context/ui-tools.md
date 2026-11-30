# Apps, tools and interface widgets

> Use when: buttons with hover/press effects, drag and drop, draggable
> pieces, sliders and knobs, a calculator or keypad, a stopwatch, countdown
> or clock, a counter or tally, a random picker or dice roller, a to-do or
> list app, or any "make an app/tool" request rather than a game.

Scratch 1.4 has no widget library: every button, slider and keypad is a
sprite plus a small input loop. The patterns below are the reliable ones.
They use only `mouse_down()`, `touching("mouse-pointer")`, `mouse_x()` /
`mouse_y()` and `@on_click`, which work the same in the editor and in
presentation mode.

## The model

- **A button is a sprite.** Hover = `touching("mouse-pointer")`; pressed =
  hover and `mouse_down()`; the action = `@on_click`. Show the states with
  costumes (`UI/button.gif` / `UI/buttonPressed.gif`) or a `brightness`
  effect.
- **Labels are speech bubbles or monitors.** There is no text-drawing block,
  so a button says its label (`say("Start")`), and values show with
  `show_variable("display")`. Keep labels short.
- **Dragging is a loop, not a hat.** Start when the mouse goes down on the
  sprite, follow the mouse with the grab offset while it stays down, then
  drop (and snap).
- **Values live in globals** (`value`, `display`, `count`) so other sprites
  can read them; the widget only writes them.
- **Many similar keys are clones** with a local index into a list of labels.
- **Hidden sprites cannot be clicked or hovered.** Show a button before you
  expect clicks on it.

## Pattern: a button with hover and press states

```python
@on_flag(target="Button", label="button_states")
def button_states():
    goto_xy(0, 120)
    switch_costume("button")
    clear_effects()
    show()
    clicks = 0
    say("Click me")
    while True:
        if touching("mouse-pointer"):
            set_effect("brightness", 25)
            if mouse_down():
                switch_costume("buttonPressed")
            else:
                switch_costume("button")
        else:
            set_effect("brightness", 0)
            switch_costume("button")
        wait(0.03)


@on_click(target="Button", label="button_action")
def button_action():
    clicks += 1
    say("Clicked " + clicks + " times")
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Button",
    "label": "button_states",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 0,
          "y": 120
        }
      },
      {
        "op": "switch_costume",
        "args": {
          "costume": "button"
        }
      },
      {
        "op": "clear_effects"
      },
      {
        "op": "show"
      },
      {
        "op": "set_var",
        "args": {
          "name": "clicks",
          "value": 0
        }
      },
      {
        "op": "say",
        "args": {
          "text": "Click me"
        }
      },
      {
        "op": "forever",
        "body": [
          {
            "op": "if_else",
            "args": {
              "condition": {
                "op": "touching",
                "args": {
                  "target": "mouse-pointer"
                }
              }
            },
            "then": [
              {
                "op": "set_effect",
                "args": {
                  "effect": "brightness",
                  "value": 25
                }
              },
              {
                "op": "if_else",
                "args": {
                  "condition": {
                    "op": "mouse_down"
                  }
                },
                "then": [
                  {
                    "op": "switch_costume",
                    "args": {
                      "costume": "buttonPressed"
                    }
                  }
                ],
                "else": [
                  {
                    "op": "switch_costume",
                    "args": {
                      "costume": "button"
                    }
                  }
                ]
              }
            ],
            "else": [
              {
                "op": "set_effect",
                "args": {
                  "effect": "brightness",
                  "value": 0
                }
              },
              {
                "op": "switch_costume",
                "args": {
                  "costume": "button"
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
    "target": "Button",
    "label": "button_action",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "change_var",
        "args": {
          "name": "clicks",
          "delta": 1
        }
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
                  "a": "Clicked ",
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "clicks"
                    }
                  }
                }
              },
              "b": " times"
            }
          }
        }
      }
    ]
  }
]
```

## Pattern: drag and drop with snapping

```python
@on_flag(target="Piece", label="drag_drop")
def drag_drop():
    goto_xy(-150, -100)
    show()
    while True:
        if mouse_down() and touching("mouse-pointer"):
            ox = x_position() - mouse_x()
            oy = y_position() - mouse_y()
            go_to_front()
            while mouse_down():
                goto_xy(mouse_x() + ox, mouse_y() + oy)
                wait(0.01)
            if distance_to("Target") < 40:
                goto_sprite("Target")
                say_for("Snap!", 0.5)
        wait(0.03)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Piece",
  "label": "drag_drop",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "goto_xy",
      "args": {
        "x": -150,
        "y": -100
      }
    },
    {
      "op": "show"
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
                  "op": "mouse_down"
                },
                "b": {
                  "op": "touching",
                  "args": {
                    "target": "mouse-pointer"
                  }
                }
              }
            }
          },
          "body": [
            {
              "op": "set_var",
              "args": {
                "name": "ox",
                "value": {
                  "op": "subtract",
                  "args": {
                    "a": {
                      "op": "x_position"
                    },
                    "b": {
                      "op": "mouse_x"
                    }
                  }
                }
              }
            },
            {
              "op": "set_var",
              "args": {
                "name": "oy",
                "value": {
                  "op": "subtract",
                  "args": {
                    "a": {
                      "op": "y_position"
                    },
                    "b": {
                      "op": "mouse_y"
                    }
                  }
                }
              }
            },
            {
              "op": "go_to_front"
            },
            {
              "op": "repeat_until",
              "args": {
                "condition": {
                  "op": "not",
                  "args": {
                    "a": {
                      "op": "mouse_down"
                    }
                  }
                }
              },
              "body": [
                {
                  "op": "goto_xy",
                  "args": {
                    "x": {
                      "op": "add",
                      "args": {
                        "a": {
                          "op": "mouse_x"
                        },
                        "b": {
                          "op": "get_var",
                          "args": {
                            "name": "ox"
                          }
                        }
                      }
                    },
                    "y": {
                      "op": "add",
                      "args": {
                        "a": {
                          "op": "mouse_y"
                        },
                        "b": {
                          "op": "get_var",
                          "args": {
                            "name": "oy"
                          }
                        }
                      }
                    }
                  }
                },
                {
                  "op": "wait",
                  "args": {
                    "seconds": 0.01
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
                      "op": "distance_to",
                      "args": {
                        "target": "Target"
                      }
                    },
                    "b": 40
                  }
                }
              },
              "body": [
                {
                  "op": "goto_sprite",
                  "args": {
                    "target": "Target"
                  }
                },
                {
                  "op": "say_for",
                  "args": {
                    "text": "Snap!",
                    "seconds": 0.5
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

The offset (`ox`, `oy`) keeps the piece from jumping its centre to the
pointer. Several draggable pieces: give each one the same script (they are
different things), or use clones with the script in `@on_clone_start`.
Sorting games check the drop: `if distance_to("Basket") < 40:` then score;
otherwise `glide` back to the start.

## Pattern: a slider

```python
@on_flag(target="Knob", label="slider")
def slider():
    goto_xy(-100, -150)
    value = 0
    show_variable("value")
    while True:
        if mouse_down() and touching("mouse-pointer"):
            while mouse_down():
                set_x(mouse_x())
                if x_position() < -100:
                    set_x(-100)
                if x_position() > 100:
                    set_x(100)
                value = round((x_position() + 100) / 2)
                say(value)
                wait(0.01)
        wait(0.03)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Knob",
  "label": "slider",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "goto_xy",
      "args": {
        "x": -100,
        "y": -150
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "value",
        "value": 0
      }
    },
    {
      "op": "show_variable",
      "args": {
        "name": "value"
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
                  "op": "mouse_down"
                },
                "b": {
                  "op": "touching",
                  "args": {
                    "target": "mouse-pointer"
                  }
                }
              }
            }
          },
          "body": [
            {
              "op": "repeat_until",
              "args": {
                "condition": {
                  "op": "not",
                  "args": {
                    "a": {
                      "op": "mouse_down"
                    }
                  }
                }
              },
              "body": [
                {
                  "op": "set_x",
                  "args": {
                    "x": {
                      "op": "mouse_x"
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
                          "op": "x_position"
                        },
                        "b": -100
                      }
                    }
                  },
                  "body": [
                    {
                      "op": "set_x",
                      "args": {
                        "x": -100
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
                        "b": 100
                      }
                    }
                  },
                  "body": [
                    {
                      "op": "set_x",
                      "args": {
                        "x": 100
                      }
                    }
                  ]
                },
                {
                  "op": "set_var",
                  "args": {
                    "name": "value",
                    "value": {
                      "op": "round",
                      "args": {
                        "n": {
                          "op": "divide",
                          "args": {
                            "a": {
                              "op": "add",
                              "args": {
                                "a": {
                                  "op": "x_position"
                                },
                                "b": 100
                              }
                            },
                            "b": 2
                          }
                        }
                      }
                    }
                  }
                },
                {
                  "op": "say",
                  "args": {
                    "text": {
                      "op": "get_var",
                      "args": {
                        "name": "value"
                      }
                    }
                  }
                },
                {
                  "op": "wait",
                  "args": {
                    "seconds": 0.01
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

The track runs from x = -100 to 100, mapped to 0-100. Other scripts read
`value` (`set_volume(value)`, `set_size(value + 50)`). A `Track` sprite
(`Geometry/line.png`, direction 90) under the knob shows the rail; use
`go_to_front()` on the knob.

## Pattern: calculator keypad from clones

```python
@on_flag(target="Key", label="build_keypad")
def build_keypad():
    hide()
    set_size(50)
    display = ""
    stored = 0
    op = ""
    show_variable("display")
    key_i = 1
    goto_xy(-90, 60)
    for _ in range(4):
        for _ in range(4):
            create_clone("myself")
            key_i += 1
            change_x(60)
        change_x(-240)
        change_y(-50)


@on_clone_start(target="Key", label="key_label")
def key_label():
    show()
    say(list_item(key_i, "keys"))


@on_click(target="Key", label="key_press")
def key_press():
    k = list_item(key_i, "keys")
    if k == "C":
        display = ""
        stored = 0
        op = ""
    elif k == "=":
        if op == "+":
            display = add(stored, display)
        elif op == "-":
            display = stored - display
        elif op == "*":
            display = stored * display
        elif op == "/":
            display = stored / display
        op = ""
    elif k == "+" or k == "-" or k == "*" or k == "/":
        stored = display
        op = k
        display = ""
    else:
        display = join(display, k)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Key",
    "label": "build_keypad",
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
          "name": "display",
          "value": ""
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "stored",
          "value": 0
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "op",
          "value": ""
        }
      },
      {
        "op": "show_variable",
        "args": {
          "name": "display"
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "key_i",
          "value": 1
        }
      },
      {
        "op": "goto_xy",
        "args": {
          "x": -90,
          "y": 60
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": 4
        },
        "body": [
          {
            "op": "repeat",
            "args": {
              "count": 4
            },
            "body": [
              {
                "op": "create_clone",
                "args": {
                  "target": "myself"
                }
              },
              {
                "op": "change_var",
                "args": {
                  "name": "key_i",
                  "delta": 1
                }
              },
              {
                "op": "change_x",
                "args": {
                  "dx": 60
                }
              }
            ]
          },
          {
            "op": "change_x",
            "args": {
              "dx": -240
            }
          },
          {
            "op": "change_y",
            "args": {
              "dy": -50
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Key",
    "label": "key_label",
    "hat": {
      "op": "when_clone_start"
    },
    "body": [
      {
        "op": "show"
      },
      {
        "op": "say",
        "args": {
          "text": {
            "op": "list_item",
            "args": {
              "index": {
                "op": "get_var",
                "args": {
                  "name": "key_i"
                }
              },
              "list": "keys"
            }
          }
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Key",
    "label": "key_press",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "set_var",
        "args": {
          "name": "k",
          "value": {
            "op": "list_item",
            "args": {
              "index": {
                "op": "get_var",
                "args": {
                  "name": "key_i"
                }
              },
              "list": "keys"
            }
          }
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
                  "name": "k"
                }
              },
              "b": "C"
            }
          }
        },
        "then": [
          {
            "op": "set_var",
            "args": {
              "name": "display",
              "value": ""
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "stored",
              "value": 0
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "op",
              "value": ""
            }
          }
        ],
        "else": [
          {
            "op": "if_else",
            "args": {
              "condition": {
                "op": "equals",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "k"
                    }
                  },
                  "b": "="
                }
              }
            },
            "then": [
              {
                "op": "if_else",
                "args": {
                  "condition": {
                    "op": "equals",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "op"
                        }
                      },
                      "b": "+"
                    }
                  }
                },
                "then": [
                  {
                    "op": "set_var",
                    "args": {
                      "name": "display",
                      "value": {
                        "op": "add",
                        "args": {
                          "a": {
                            "op": "get_var",
                            "args": {
                              "name": "stored"
                            }
                          },
                          "b": {
                            "op": "get_var",
                            "args": {
                              "name": "display"
                            }
                          }
                        }
                      }
                    }
                  }
                ],
                "else": [
                  {
                    "op": "if_else",
                    "args": {
                      "condition": {
                        "op": "equals",
                        "args": {
                          "a": {
                            "op": "get_var",
                            "args": {
                              "name": "op"
                            }
                          },
                          "b": "-"
                        }
                      }
                    },
                    "then": [
                      {
                        "op": "set_var",
                        "args": {
                          "name": "display",
                          "value": {
                            "op": "subtract",
                            "args": {
                              "a": {
                                "op": "get_var",
                                "args": {
                                  "name": "stored"
                                }
                              },
                              "b": {
                                "op": "get_var",
                                "args": {
                                  "name": "display"
                                }
                              }
                            }
                          }
                        }
                      }
                    ],
                    "else": [
                      {
                        "op": "if_else",
                        "args": {
                          "condition": {
                            "op": "equals",
                            "args": {
                              "a": {
                                "op": "get_var",
                                "args": {
                                  "name": "op"
                                }
                              },
                              "b": "*"
                            }
                          }
                        },
                        "then": [
                          {
                            "op": "set_var",
                            "args": {
                              "name": "display",
                              "value": {
                                "op": "multiply",
                                "args": {
                                  "a": {
                                    "op": "get_var",
                                    "args": {
                                      "name": "stored"
                                    }
                                  },
                                  "b": {
                                    "op": "get_var",
                                    "args": {
                                      "name": "display"
                                    }
                                  }
                                }
                              }
                            }
                          }
                        ],
                        "else": [
                          {
                            "op": "if",
                            "args": {
                              "condition": {
                                "op": "equals",
                                "args": {
                                  "a": {
                                    "op": "get_var",
                                    "args": {
                                      "name": "op"
                                    }
                                  },
                                  "b": "/"
                                }
                              }
                            },
                            "body": [
                              {
                                "op": "set_var",
                                "args": {
                                  "name": "display",
                                  "value": {
                                    "op": "divide",
                                    "args": {
                                      "a": {
                                        "op": "get_var",
                                        "args": {
                                          "name": "stored"
                                        }
                                      },
                                      "b": {
                                        "op": "get_var",
                                        "args": {
                                          "name": "display"
                                        }
                                      }
                                    }
                                  }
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
                "op": "set_var",
                "args": {
                  "name": "op",
                  "value": ""
                }
              }
            ],
            "else": [
              {
                "op": "if_else",
                "args": {
                  "condition": {
                    "op": "or",
                    "args": {
                      "a": {
                        "op": "or",
                        "args": {
                          "a": {
                            "op": "or",
                            "args": {
                              "a": {
                                "op": "equals",
                                "args": {
                                  "a": {
                                    "op": "get_var",
                                    "args": {
                                      "name": "k"
                                    }
                                  },
                                  "b": "+"
                                }
                              },
                              "b": {
                                "op": "equals",
                                "args": {
                                  "a": {
                                    "op": "get_var",
                                    "args": {
                                      "name": "k"
                                    }
                                  },
                                  "b": "-"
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
                                  "name": "k"
                                }
                              },
                              "b": "*"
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
                              "name": "k"
                            }
                          },
                          "b": "/"
                        }
                      }
                    }
                  }
                },
                "then": [
                  {
                    "op": "set_var",
                    "args": {
                      "name": "stored",
                      "value": {
                        "op": "get_var",
                        "args": {
                          "name": "display"
                        }
                      }
                    }
                  },
                  {
                    "op": "set_var",
                    "args": {
                      "name": "op",
                      "value": {
                        "op": "get_var",
                        "args": {
                          "name": "k"
                        }
                      }
                    }
                  },
                  {
                    "op": "set_var",
                    "args": {
                      "name": "display",
                      "value": ""
                    }
                  }
                ],
                "else": [
                  {
                    "op": "set_var",
                    "args": {
                      "name": "display",
                      "value": {
                        "op": "join",
                        "args": {
                          "a": {
                            "op": "get_var",
                            "args": {
                              "name": "display"
                            }
                          },
                          "b": {
                            "op": "get_var",
                            "args": {
                              "name": "k"
                            }
                          }
                        }
                      }
                    }
                  }
                ]
              }
            ]
          }
        ]
      }
    ]
  }
]
```

`keys` is
`create_list("keys", items=["7", "8", "9", "/", "4", "5", "6", "*", "1", "2", "3", "-", "C", "0", "=", "+"])`.
`key_i` and `k` are Key locals; `display`, `stored` and `op` are globals.
Typing a digit **joins** text (`join(display, k)`), while `=` does arithmetic,
which works because Scratch reads a text of digits as a number. `stored +
display` would be ambiguous, so it is written `add(stored, display)`.

## Pattern: an analog clock drawn with the pen

```python
@on_flag(target="Clock", label="analog_clock")
def analog_clock():
    hide()
    while True:
        pen_clear()
        pen_up()
        goto_xy(0, 0)
        set_pen_color("#333333")
        set_pen_size(6)
        point_in_direction(current("hour") * 30 + current("minute") / 2)
        pen_down()
        move(50)
        pen_up()
        goto_xy(0, 0)
        set_pen_size(3)
        point_in_direction(current("minute") * 6)
        pen_down()
        move(80)
        pen_up()
        goto_xy(0, 0)
        set_pen_color("#dd0000")
        set_pen_size(1)
        point_in_direction(current("second") * 6)
        pen_down()
        move(90)
        pen_up()
        wait(1)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Clock",
  "label": "analog_clock",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "hide"
    },
    {
      "op": "forever",
      "body": [
        {
          "op": "pen_clear"
        },
        {
          "op": "pen_up"
        },
        {
          "op": "goto_xy",
          "args": {
            "x": 0,
            "y": 0
          }
        },
        {
          "op": "set_pen_color",
          "args": {
            "color": "#333333"
          }
        },
        {
          "op": "set_pen_size",
          "args": {
            "size": 6
          }
        },
        {
          "op": "point_in_direction",
          "args": {
            "degrees": {
              "op": "add",
              "args": {
                "a": {
                  "op": "multiply",
                  "args": {
                    "a": {
                      "op": "current",
                      "args": {
                        "part": "hour"
                      }
                    },
                    "b": 30
                  }
                },
                "b": {
                  "op": "divide",
                  "args": {
                    "a": {
                      "op": "current",
                      "args": {
                        "part": "minute"
                      }
                    },
                    "b": 2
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
          "op": "move",
          "args": {
            "steps": 50
          }
        },
        {
          "op": "pen_up"
        },
        {
          "op": "goto_xy",
          "args": {
            "x": 0,
            "y": 0
          }
        },
        {
          "op": "set_pen_size",
          "args": {
            "size": 3
          }
        },
        {
          "op": "point_in_direction",
          "args": {
            "degrees": {
              "op": "multiply",
              "args": {
                "a": {
                  "op": "current",
                  "args": {
                    "part": "minute"
                  }
                },
                "b": 6
              }
            }
          }
        },
        {
          "op": "pen_down"
        },
        {
          "op": "move",
          "args": {
            "steps": 80
          }
        },
        {
          "op": "pen_up"
        },
        {
          "op": "goto_xy",
          "args": {
            "x": 0,
            "y": 0
          }
        },
        {
          "op": "set_pen_color",
          "args": {
            "color": "#dd0000"
          }
        },
        {
          "op": "set_pen_size",
          "args": {
            "size": 1
          }
        },
        {
          "op": "point_in_direction",
          "args": {
            "degrees": {
              "op": "multiply",
              "args": {
                "a": {
                  "op": "current",
                  "args": {
                    "part": "second"
                  }
                },
                "b": 6
              }
            }
          }
        },
        {
          "op": "pen_down"
        },
        {
          "op": "move",
          "args": {
            "steps": 90
          }
        },
        {
          "op": "pen_up"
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
}
```

Direction 0 is up (12 o'clock) and angles run clockwise, so 6 degrees per
minute and 30 per hour line up with a real clock. A digital clock is a
`say(current("hour") + ":" + current("minute"))` bubble; pad single-digit
minutes with `if current("minute") < 10:` and a `"0"` join.

## More tools

- **Stopwatch:** globals `running` and `start`. Space toggles: on start,
  `start = timer() - elapsed`; while running, a loop sets `elapsed =
  round((timer() - start) * 10) / 10`; `show_variable("elapsed")`. A reset
  key sets `elapsed = 0`.
- **Countdown timer:** `secs = 60`, then a loop of `wait(1)` and `secs -= 1`
  until 0, then `say("Time's up!")` and `play_drum(4, 1)`.
- **Dice roller / random picker:** on click, flicker `switch_costume`
  through a few costumes, then `n = random(1, 6)`; for names, `say(list_item(random(1,
  list_length("names")), "names"))`.
- **Counter / tally:** a + button and a - button changing one global shown by
  a monitor.
- **To-do list:** `ask` adds an item (`add_to_list(answer(), "todo")`), the
  list is shown with `show_list("todo")`, and a key deletes item 1 or `"last"`.
- **Tabs/pages:** a `page` global and a `page_changed` broadcast - the
  `scenes` pack pattern.

## Rules that prevent bugs

- **Hover, press and click each have one source:** hover/press from the
  sprite's own loop, the action from `@on_click`. Do not put the action in
  the hover loop, or it fires every frame while the mouse is held.
- **Drag loops end on mouse release** (`while mouse_down():`), and the outer
  loop waits for the next press. Never drag in `@on_click` alone.
- **Clamp slider positions** before computing the value.
- **Text vs numbers:** build text with `join`; do arithmetic with
  `add`/`-`/`*`/`/`. When two variables are added, write `add(a, b)`.
- **Clones as keys:** the original hides and is never a key; each clone keeps
  its index as a local.
- **`pen_clear()` erases everything on the pen layer**, so a clock that
  redraws every second must be the only pen user, or use hand sprites
  instead.
- **Monitors are the display.** `show_variable` for values the user reads;
  `hide_variable` for internal ones.

## Checklist

- [ ] Every interactive sprite is shown and has a clear hover/press/click
      split.
- [ ] Drags use the grab offset and finish on release; drops snap or return.
- [ ] Widget values are globals, reset at green flag, shown as monitors.
- [ ] Keypads come from one list of labels plus clones.
- [ ] `notes` explain what each control does.
