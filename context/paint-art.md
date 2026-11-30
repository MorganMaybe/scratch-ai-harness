# Paint programs and generative art

> Use when: a paint or drawing program, doodle pad, etch-a-sketch,
> colour picker or palette, brush sizes, eraser, stamp tool, mirror or
> kaleidoscope drawing, spirographs, spirals, flowers, fractal-like or
> generative patterns, "draw something cool with the pen".

All art here is **pen**: trails left by sprites that move with `pen_down()`,
plus `stamp()` for copies of a costume. The pen layer sits above the backdrop
and below sprites, and `pen_clear()` wipes it. A drawing sprite can be
hidden - hidden sprites still draw.

## The model

- **Pen state is per sprite:** colour, shade, size and up/down belong to the
  sprite that draws. The drawing itself is shared - one canvas.
- **Colour:** `set_pen_color("#rrggbb")` for one exact literal colour;
  `set_pen_hue(h)` with a computed `h` for palettes and rainbows. In Scratch
  1.4 the hue runs **0-200** and wraps (0 red, about 35 yellow, 70 green, 130
  blue, 170 purple). `set_pen_shade(s)` is 0 black, 50 pure colour, 100
  white. `change_pen_hue(5)` in a loop makes a rainbow.
- **Continuous lines:** while the pen is down, every `goto_xy`/`goto_sprite`
  draws a line from the previous position, so following the mouse each frame
  gives smooth strokes.
- **The eraser is white paint:** the default stage is white, so
  `set_pen_shade(100)` (or `#ffffff`) erases. On a coloured backdrop the
  eraser shows up as white; `pen_clear()` is the only true erase.
- **Reserve the palette area.** Clicks in the palette strip pick a colour and
  must not paint. Test `mouse_y()` before putting the pen down.
- **Globals carry the brush settings** (`brush_hue`, `brush_shade`,
  `brush_size`), so a mirror brush or a second tool can copy them.

## Pattern: brush that follows the mouse, with a pen palette

```python
@on_flag(target="Brush", label="paint")
def paint():
    hide()
    pen_up()
    pen_clear()
    brush_hue = 0
    brush_shade = 50
    brush_size = 6
    broadcast_and_wait("draw_palette")
    while True:
        goto_sprite("mouse-pointer")
        if mouse_down():
            if mouse_y() < -140:
                pen_up()
                slot = round((mouse_x() + 200) / 40) + 1
                if slot < 9:
                    brush_hue = (slot - 1) * 25
                    brush_shade = 50
                elif slot == 9:
                    brush_shade = 0
                else:
                    brush_shade = 100
                set_pen_hue(brush_hue)
                set_pen_shade(brush_shade)
                wait_until(not mouse_down())
            else:
                pen_down()
        else:
            pen_up()
        wait(0.01)


@on_receive("draw_palette", target="Brush", label="draw_palette")
def draw_palette():
    pen_up()
    set_pen_size(30)
    set_pen_shade(50)
    goto_xy(-200, -160)
    h = 0
    for _ in range(8):
        set_pen_hue(h)
        pen_down()
        pen_up()
        change_x(40)
        h += 25
    set_pen_shade(0)
    pen_down()
    pen_up()
    change_x(40)
    set_pen_shade(100)
    set_pen_color("#dddddd")
    pen_down()
    pen_up()
    set_pen_hue(brush_hue)
    set_pen_shade(brush_shade)
    set_pen_size(brush_size)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Brush",
    "label": "paint",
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
        "op": "pen_clear"
      },
      {
        "op": "set_var",
        "args": {
          "name": "brush_hue",
          "value": 0
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "brush_shade",
          "value": 50
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "brush_size",
          "value": 6
        }
      },
      {
        "op": "broadcast_and_wait",
        "args": {
          "message": "draw_palette"
        }
      },
      {
        "op": "forever",
        "body": [
          {
            "op": "goto_sprite",
            "args": {
              "target": "mouse-pointer"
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
                "op": "if_else",
                "args": {
                  "condition": {
                    "op": "less_than",
                    "args": {
                      "a": {
                        "op": "mouse_y"
                      },
                      "b": -140
                    }
                  }
                },
                "then": [
                  {
                    "op": "pen_up"
                  },
                  {
                    "op": "set_var",
                    "args": {
                      "name": "slot",
                      "value": {
                        "op": "add",
                        "args": {
                          "a": {
                            "op": "round",
                            "args": {
                              "n": {
                                "op": "divide",
                                "args": {
                                  "a": {
                                    "op": "add",
                                    "args": {
                                      "a": {
                                        "op": "mouse_x"
                                      },
                                      "b": 200
                                    }
                                  },
                                  "b": 40
                                }
                              }
                            }
                          },
                          "b": 1
                        }
                      }
                    }
                  },
                  {
                    "op": "if_else",
                    "args": {
                      "condition": {
                        "op": "less_than",
                        "args": {
                          "a": {
                            "op": "get_var",
                            "args": {
                              "name": "slot"
                            }
                          },
                          "b": 9
                        }
                      }
                    },
                    "then": [
                      {
                        "op": "set_var",
                        "args": {
                          "name": "brush_hue",
                          "value": {
                            "op": "multiply",
                            "args": {
                              "a": {
                                "op": "subtract",
                                "args": {
                                  "a": {
                                    "op": "get_var",
                                    "args": {
                                      "name": "slot"
                                    }
                                  },
                                  "b": 1
                                }
                              },
                              "b": 25
                            }
                          }
                        }
                      },
                      {
                        "op": "set_var",
                        "args": {
                          "name": "brush_shade",
                          "value": 50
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
                                  "name": "slot"
                                }
                              },
                              "b": 9
                            }
                          }
                        },
                        "then": [
                          {
                            "op": "set_var",
                            "args": {
                              "name": "brush_shade",
                              "value": 0
                            }
                          }
                        ],
                        "else": [
                          {
                            "op": "set_var",
                            "args": {
                              "name": "brush_shade",
                              "value": 100
                            }
                          }
                        ]
                      }
                    ]
                  },
                  {
                    "op": "set_pen_hue",
                    "args": {
                      "hue": {
                        "op": "get_var",
                        "args": {
                          "name": "brush_hue"
                        }
                      }
                    }
                  },
                  {
                    "op": "set_pen_shade",
                    "args": {
                      "shade": {
                        "op": "get_var",
                        "args": {
                          "name": "brush_shade"
                        }
                      }
                    }
                  },
                  {
                    "op": "wait_until",
                    "args": {
                      "condition": {
                        "op": "not",
                        "args": {
                          "a": {
                            "op": "mouse_down"
                          }
                        }
                      }
                    }
                  }
                ],
                "else": [
                  {
                    "op": "pen_down"
                  }
                ]
              }
            ],
            "else": [
              {
                "op": "pen_up"
              }
            ]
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
    "action": "add_script",
    "target": "Brush",
    "label": "draw_palette",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "draw_palette"
      }
    },
    "body": [
      {
        "op": "pen_up"
      },
      {
        "op": "set_pen_size",
        "args": {
          "size": 30
        }
      },
      {
        "op": "set_pen_shade",
        "args": {
          "shade": 50
        }
      },
      {
        "op": "goto_xy",
        "args": {
          "x": -200,
          "y": -160
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "h",
          "value": 0
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": 8
        },
        "body": [
          {
            "op": "set_pen_hue",
            "args": {
              "hue": {
                "op": "get_var",
                "args": {
                  "name": "h"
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
            "op": "change_x",
            "args": {
              "dx": 40
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "h",
              "delta": 25
            }
          }
        ]
      },
      {
        "op": "set_pen_shade",
        "args": {
          "shade": 0
        }
      },
      {
        "op": "pen_down"
      },
      {
        "op": "pen_up"
      },
      {
        "op": "change_x",
        "args": {
          "dx": 40
        }
      },
      {
        "op": "set_pen_shade",
        "args": {
          "shade": 100
        }
      },
      {
        "op": "set_pen_color",
        "args": {
          "color": "#dddddd"
        }
      },
      {
        "op": "pen_down"
      },
      {
        "op": "pen_up"
      },
      {
        "op": "set_pen_hue",
        "args": {
          "hue": {
            "op": "get_var",
            "args": {
              "name": "brush_hue"
            }
          }
        }
      },
      {
        "op": "set_pen_shade",
        "args": {
          "shade": {
            "op": "get_var",
            "args": {
              "name": "brush_shade"
            }
          }
        }
      },
      {
        "op": "set_pen_size",
        "args": {
          "size": {
            "op": "get_var",
            "args": {
              "name": "brush_size"
            }
          }
        }
      }
    ]
  }
]
```

The palette is ten dots at `y = -160`, 40 pixels apart from `x = -200`: eight
hues, black, and a light-grey "eraser" dot (slot 10 picks shade 100, white).
Because the palette is drawn with the same `set_pen_hue` values the brush
uses, the colour picked always matches the colour painted. A pen-down then
pen-up without moving draws a dot of the pen's size. The palette script ends
by restoring the brush settings, so a redraw (after clearing) never leaves the
brush grey.

## Pattern: brush size and clear keys

```python
@on_key("up arrow", target="Brush", label="bigger")
def bigger():
    if brush_size < 40:
        brush_size += 2
    set_pen_size(brush_size)


@on_key("down arrow", target="Brush", label="smaller")
def smaller():
    if brush_size > 2:
        brush_size -= 2
    set_pen_size(brush_size)


@on_key("c", target="Brush", label="clear_canvas")
def clear_canvas():
    pen_clear()
    broadcast_and_wait("draw_palette")
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Brush",
    "label": "bigger",
    "hat": {
      "op": "when_key_pressed",
      "args": {
        "key": "up arrow"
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
                "op": "get_var",
                "args": {
                  "name": "brush_size"
                }
              },
              "b": 40
            }
          }
        },
        "body": [
          {
            "op": "change_var",
            "args": {
              "name": "brush_size",
              "delta": 2
            }
          }
        ]
      },
      {
        "op": "set_pen_size",
        "args": {
          "size": {
            "op": "get_var",
            "args": {
              "name": "brush_size"
            }
          }
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Brush",
    "label": "smaller",
    "hat": {
      "op": "when_key_pressed",
      "args": {
        "key": "down arrow"
      }
    },
    "body": [
      {
        "op": "if",
        "args": {
          "condition": {
            "op": "greater_than",
            "args": {
              "a": {
                "op": "get_var",
                "args": {
                  "name": "brush_size"
                }
              },
              "b": 2
            }
          }
        },
        "body": [
          {
            "op": "change_var",
            "args": {
              "name": "brush_size",
              "delta": -2
            }
          }
        ]
      },
      {
        "op": "set_pen_size",
        "args": {
          "size": {
            "op": "get_var",
            "args": {
              "name": "brush_size"
            }
          }
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Brush",
    "label": "clear_canvas",
    "hat": {
      "op": "when_key_pressed",
      "args": {
        "key": "c"
      }
    },
    "body": [
      {
        "op": "pen_clear"
      },
      {
        "op": "broadcast_and_wait",
        "args": {
          "message": "draw_palette"
        }
      }
    ]
  }
]
```

`pen_clear()` erases the palette too, so clearing redraws it. Name the keys
in `notes`: "drag to paint, click a colour, up/down for size, C to clear".

## Pattern: mirror (symmetry) brush

A second sprite draws the reflection across the vertical centre line,
copying the brush settings from the globals:

```python
@on_flag(target="Mirror", label="mirror")
def mirror():
    hide()
    pen_up()
    while True:
        set_pen_hue(brush_hue)
        set_pen_shade(brush_shade)
        set_pen_size(brush_size)
        goto_xy(0 - mouse_x(), mouse_y())
        if mouse_down() and mouse_y() > -140:
            pen_down()
        else:
            pen_up()
        wait(0.01)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Mirror",
  "label": "mirror",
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
      "op": "forever",
      "body": [
        {
          "op": "set_pen_hue",
          "args": {
            "hue": {
              "op": "get_var",
              "args": {
                "name": "brush_hue"
              }
            }
          }
        },
        {
          "op": "set_pen_shade",
          "args": {
            "shade": {
              "op": "get_var",
              "args": {
                "name": "brush_shade"
              }
            }
          }
        },
        {
          "op": "set_pen_size",
          "args": {
            "size": {
              "op": "get_var",
              "args": {
                "name": "brush_size"
              }
            }
          }
        },
        {
          "op": "goto_xy",
          "args": {
            "x": {
              "op": "subtract",
              "args": {
                "a": 0,
                "b": {
                  "op": "mouse_x"
                }
              }
            },
            "y": {
              "op": "mouse_y"
            }
          }
        },
        {
          "op": "if_else",
          "args": {
            "condition": {
              "op": "and",
              "args": {
                "a": {
                  "op": "mouse_down"
                },
                "b": {
                  "op": "greater_than",
                  "args": {
                    "a": {
                      "op": "mouse_y"
                    },
                    "b": -140
                  }
                }
              }
            }
          },
          "then": [
            {
              "op": "pen_down"
            }
          ],
          "else": [
            {
              "op": "pen_up"
            }
          ]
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
}
```

For four-way (kaleidoscope) symmetry, add two more mirrors at
`(mouse_x(), 0 - mouse_y())` and `(0 - mouse_x(), 0 - mouse_y())`. Then reserve
a palette strip on both sides, or move the palette to a corner.

## Pattern: generative art - rose and spiral

```python
@on_flag(target="Spiro", label="rose")
def rose():
    hide()
    pen_up()
    pen_clear()
    goto_xy(0, 0)
    point_in_direction(90)
    set_pen_size(2)
    set_pen_hue(0)
    set_pen_shade(50)
    pen_down()
    for _ in range(36):
        for _ in range(36):
            move(8)
            turn_right(10)
        turn_right(10)
        change_pen_hue(5)
    pen_up()


@on_key("space", target="Spiro", label="spiral")
def spiral():
    pen_up()
    goto_xy(0, 0)
    point_in_direction(0)
    set_pen_size(3)
    pen_down()
    step = 2
    for _ in range(120):
        move(step)
        turn_right(91)
        change_pen_hue(2)
        step += 2
    pen_up()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Spiro",
    "label": "rose",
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
        "op": "pen_clear"
      },
      {
        "op": "goto_xy",
        "args": {
          "x": 0,
          "y": 0
        }
      },
      {
        "op": "point_in_direction",
        "args": {
          "degrees": 90
        }
      },
      {
        "op": "set_pen_size",
        "args": {
          "size": 2
        }
      },
      {
        "op": "set_pen_hue",
        "args": {
          "hue": 0
        }
      },
      {
        "op": "set_pen_shade",
        "args": {
          "shade": 50
        }
      },
      {
        "op": "pen_down"
      },
      {
        "op": "repeat",
        "args": {
          "count": 36
        },
        "body": [
          {
            "op": "repeat",
            "args": {
              "count": 36
            },
            "body": [
              {
                "op": "move",
                "args": {
                  "steps": 8
                }
              },
              {
                "op": "turn_right",
                "args": {
                  "degrees": 10
                }
              }
            ]
          },
          {
            "op": "turn_right",
            "args": {
              "degrees": 10
            }
          },
          {
            "op": "change_pen_hue",
            "args": {
              "delta": 5
            }
          }
        ]
      },
      {
        "op": "pen_up"
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Spiro",
    "label": "spiral",
    "hat": {
      "op": "when_key_pressed",
      "args": {
        "key": "space"
      }
    },
    "body": [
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
        "op": "point_in_direction",
        "args": {
          "degrees": 0
        }
      },
      {
        "op": "set_pen_size",
        "args": {
          "size": 3
        }
      },
      {
        "op": "pen_down"
      },
      {
        "op": "set_var",
        "args": {
          "name": "step",
          "value": 2
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": 120
        },
        "body": [
          {
            "op": "move",
            "args": {
              "steps": {
                "op": "get_var",
                "args": {
                  "name": "step"
                }
              }
            }
          },
          {
            "op": "turn_right",
            "args": {
              "degrees": 91
            }
          },
          {
            "op": "change_pen_hue",
            "args": {
              "delta": 2
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "step",
              "delta": 2
            }
          }
        ]
      },
      {
        "op": "pen_up"
      }
    ]
  }
]
```

The rose is 36 circles (each 36 x 10 degrees), each rotated 10 degrees and
shifted in hue. The spiral's 91-degree turn makes a twisting square spiral;
try 89, 120 (triangles) or 144 (stars). Random art: `goto_xy(random(-200,
200), random(-150, 150))` with `set_pen_size(random(1, 20))` and
`change_pen_hue(random(1, 30))` in a loop.

## More tools

- **Stamp tool:** a `Stamper` sprite with a costume (for example
  `Animals/butterfly2.png`) goes to the mouse and `stamp()`s on click. Hidden
  stamping works; `set_effect("color", n)` before `stamp()` tints the copy.
- **Lines and shapes tool:** remember the press point (`sx = mouse_x()` on
  mouse down), then draw a straight line to the release point with
  `pen_down()`, `goto_xy(mouse_x(), mouse_y())`. A rectangle is four `goto_xy`
  corners.
- **Rainbow brush:** `change_pen_hue(3)` inside the paint loop while the mouse
  is down.
- **Spray paint:** while the mouse is down, `for _ in range(5):` jump to the
  mouse plus `random(-15, 15)` on each axis and draw a 1-pixel dot.
- **Line art with 3D look:** load `pen-3d`.

## Rules that prevent bugs

- **`pen_up()` before every jump.** Any move with the pen down draws, including
  the reset `goto_xy`. Reset order: `pen_up()`, move, settings, then
  `pen_down()`.
- **`pen_clear()` once at green flag**, unless the user wants drawings to
  survive restarts. It clears every sprite's trails.
- **Keep the palette out of the canvas:** test `mouse_y()` (or `x`) before
  `pen_down()`, and wait for the mouse release after a pick.
- **Hue is 0-200 in Scratch 1.4.** Space a palette across that range, or use
  exact `set_pen_color` literals with `if` branches when the user names the
  colours.
- **Hide drawing sprites** unless the brush cursor is wanted; a visible
  sprite under the mouse covers what is being drawn.
- **Big drawings, few blocks.** Use nested `for` loops with `turn_right`; a
  shape is never one block per point.

## Checklist

- [ ] Green flag: `pen_clear()`, `pen_up()`, brush settings reset, palette
      drawn.
- [ ] The brush follows the mouse and draws only while the mouse is down and
      outside the palette.
- [ ] Palette picks use the same hue/shade numbers the brush uses.
- [ ] Every keyboard tool is named in `notes`.
