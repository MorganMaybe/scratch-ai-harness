# Dress-up and character creators

> Use when: a dress-up game, outfit or fashion maker, avatar or character
> creator/customizer, "pick a hat / glasses / hair", mix-and-match faces or
> monsters, decorating a character, makeover, wardrobe.

A dress-up project is **one character plus layered item sprites**. Each
slot (hat, glasses, hair, ...) is its own sprite whose costumes are the
choices. The item **follows an anchor point on the character**, so the
outfit stays together when the character moves. The player either clicks an
item to cycle its choices, or drags pieces onto the character.

## The model

- **One sprite per slot, costumes are the choices.** `Hat` has
  `partyhat1`, `partyhat2`, `wizardhat` ...; clicking it runs
  `next_costume()`, which wraps around. `create_sprite` takes up to three
  costumes; add more with module-level `add_costume` calls.
- **Anchors are offsets from the character**:
  `goto_xy(attribute_of("x position", "Model") + 0, attribute_of("y position", "Model") + 95)`
  every frame. The right offsets depend on the art (the costumes' sizes and
  rotation centres), so start with a guess, say which numbers to tweak in
  `notes`, and expect one adjustment round.
- **Layers matter.** Hair goes behind a hat; glasses go in front of the face.
  Set the order at green flag with `go_to_front()` in order, back to front
  (Model, then Hair, then Glasses, then Hat), or with `go_back_layers(n)`.
- **"No item" is a choice.** Give each slot a way to be empty: `hide()` on a
  key or a "remove" button, then `show()` again on the next click elsewhere.
  Hidden sprites cannot be clicked, so do not make "hidden" a step in the
  click cycle.
- **Tints multiply the choices:** `set_effect("color", n)` recolours an item
  (0-200 cycles the colours); store the tint in a local so a random outfit
  can set it.
- **Scratch has no save.** A "save my look" or "take a photo" request can
  `stamp()` every item onto the pen layer as a snapshot; say in `notes` that
  it is not saved to a file.

## Pattern: items that follow the model and cycle on click

```python
@on_flag(target="Model", label="model_setup")
def model_setup():
    goto_xy(-40, -40)
    set_size(100)
    show()
    go_to_front()
    broadcast("layer_items")


@on_receive("layer_items", target="Hair", label="hair_layer")
def hair_layer():
    go_to_front()
    broadcast("layer_glasses")


@on_receive("layer_glasses", target="Glasses", label="glasses_layer")
def glasses_layer():
    go_to_front()
    broadcast("layer_hat")


@on_receive("layer_hat", target="Hat", label="hat_layer")
def hat_layer():
    go_to_front()


@on_flag(target="Hat", label="hat_follow")
def hat_follow():
    switch_costume("partyhat1")
    clear_effects()
    show()
    while True:
        goto_xy(attribute_of("x position", "Model") + 0, attribute_of("y position", "Model") + 95)
        wait(0.03)


@on_click(target="Hat", label="hat_next")
def hat_next():
    next_costume()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Model",
    "label": "model_setup",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": -40,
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
        "op": "show"
      },
      {
        "op": "go_to_front"
      },
      {
        "op": "broadcast",
        "args": {
          "message": "layer_items"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Hair",
    "label": "hair_layer",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "layer_items"
      }
    },
    "body": [
      {
        "op": "go_to_front"
      },
      {
        "op": "broadcast",
        "args": {
          "message": "layer_glasses"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Glasses",
    "label": "glasses_layer",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "layer_glasses"
      }
    },
    "body": [
      {
        "op": "go_to_front"
      },
      {
        "op": "broadcast",
        "args": {
          "message": "layer_hat"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Hat",
    "label": "hat_layer",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "layer_hat"
      }
    },
    "body": [
      {
        "op": "go_to_front"
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Hat",
    "label": "hat_follow",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "switch_costume",
        "args": {
          "costume": "partyhat1"
        }
      },
      {
        "op": "clear_effects"
      },
      {
        "op": "show"
      },
      {
        "op": "forever",
        "body": [
          {
            "op": "goto_xy",
            "args": {
              "x": {
                "op": "add",
                "args": {
                  "a": {
                    "op": "attribute_of",
                    "args": {
                      "attribute": "x position",
                      "target": "Model"
                    }
                  },
                  "b": 0
                }
              },
              "y": {
                "op": "add",
                "args": {
                  "a": {
                    "op": "attribute_of",
                    "args": {
                      "attribute": "y position",
                      "target": "Model"
                    }
                  },
                  "b": 95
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
  },
  {
    "action": "add_script",
    "target": "Hat",
    "label": "hat_next",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "next_costume"
      }
    ]
  }
]
```

The broadcast chain fixes the layer order (each `go_to_front()` runs after
the previous one). `Hair` gets the same follow/click scripts with its own
offset (`+ 70`). For a character the player can walk around, give `Model`
arrow-key movement; the items keep up because they re-anchor every frame.

## Pattern: drag a piece on, drag it off

```python
@on_flag(target="Glasses", label="glasses_drag")
def glasses_drag():
    goto_xy(170, 100)
    switch_costume("sunglassF1")
    show()
    worn = 0
    while True:
        if mouse_down() and touching("mouse-pointer"):
            worn = 0
            while mouse_down():
                goto_sprite("mouse-pointer")
                wait(0.01)
            if abs(x_position() - attribute_of("x position", "Model")) < 40 and abs(y_position() - (attribute_of("y position", "Model") + 70)) < 40:
                worn = 1
        if worn == 1:
            goto_xy(attribute_of("x position", "Model"), attribute_of("y position", "Model") + 70)
        wait(0.03)


@on_key("g", target="Glasses", label="glasses_next")
def glasses_next():
    next_costume()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Glasses",
    "label": "glasses_drag",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 170,
          "y": 100
        }
      },
      {
        "op": "switch_costume",
        "args": {
          "costume": "sunglassF1"
        }
      },
      {
        "op": "show"
      },
      {
        "op": "set_var",
        "args": {
          "name": "worn",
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
                  "name": "worn",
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
                        "op": "mouse_down"
                      }
                    }
                  }
                },
                "body": [
                  {
                    "op": "goto_sprite",
                    "args": {
                      "target": "mouse-pointer"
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
                    "op": "and",
                    "args": {
                      "a": {
                        "op": "less_than",
                        "args": {
                          "a": {
                            "op": "abs",
                            "args": {
                              "n": {
                                "op": "subtract",
                                "args": {
                                  "a": {
                                    "op": "x_position"
                                  },
                                  "b": {
                                    "op": "attribute_of",
                                    "args": {
                                      "attribute": "x position",
                                      "target": "Model"
                                    }
                                  }
                                }
                              }
                            }
                          },
                          "b": 40
                        }
                      },
                      "b": {
                        "op": "less_than",
                        "args": {
                          "a": {
                            "op": "abs",
                            "args": {
                              "n": {
                                "op": "subtract",
                                "args": {
                                  "a": {
                                    "op": "y_position"
                                  },
                                  "b": {
                                    "op": "add",
                                    "args": {
                                      "a": {
                                        "op": "attribute_of",
                                        "args": {
                                          "attribute": "y position",
                                          "target": "Model"
                                        }
                                      },
                                      "b": 70
                                    }
                                  }
                                }
                              }
                            }
                          },
                          "b": 40
                        }
                      }
                    }
                  }
                },
                "body": [
                  {
                    "op": "set_var",
                    "args": {
                      "name": "worn",
                      "value": 1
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
                "op": "equals",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "worn"
                    }
                  },
                  "b": 1
                }
              }
            },
            "body": [
              {
                "op": "goto_xy",
                "args": {
                  "x": {
                    "op": "attribute_of",
                    "args": {
                      "attribute": "x position",
                      "target": "Model"
                    }
                  },
                  "y": {
                    "op": "add",
                    "args": {
                      "a": {
                        "op": "attribute_of",
                        "args": {
                          "attribute": "y position",
                          "target": "Model"
                        }
                      },
                      "b": 70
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
    "target": "Glasses",
    "label": "glasses_next",
    "hat": {
      "op": "when_key_pressed",
      "args": {
        "key": "g"
      }
    },
    "body": [
      {
        "op": "next_costume"
      }
    ]
  }
]
```

Dropping within 40 pixels of the anchor snaps the glasses on (`worn = 1`).
Picking them up again un-wears them, so they can be dragged back to the
shelf. A click would fight with the drag here, so this slot changes style
with a key (`G`). An item that is dropped away from the model just stays
where it was dropped.

## Pattern: random outfit button

```python
@on_click(target="Shuffle", label="shuffle_click")
def shuffle_click():
    broadcast("randomize")
    set_size(90)
    wait(0.1)
    set_size(100)


@on_receive("randomize", target="Hat", label="hat_random")
def hat_random():
    for _ in range(random(1, 4)):
        next_costume()
    set_effect("color", random(0, 8) * 25)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Shuffle",
    "label": "shuffle_click",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "broadcast",
        "args": {
          "message": "randomize"
        }
      },
      {
        "op": "set_size",
        "args": {
          "percent": 90
        }
      },
      {
        "op": "wait",
        "args": {
          "seconds": 0.1
        }
      },
      {
        "op": "set_size",
        "args": {
          "percent": 100
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Hat",
    "label": "hat_random",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "randomize"
      }
    },
    "body": [
      {
        "op": "repeat",
        "args": {
          "count": {
            "op": "random",
            "args": {
              "from": 1,
              "to": 4
            }
          }
        },
        "body": [
          {
            "op": "next_costume"
          }
        ]
      },
      {
        "op": "set_effect",
        "args": {
          "effect": "color",
          "value": {
            "op": "multiply",
            "args": {
              "a": {
                "op": "random",
                "args": {
                  "from": 0,
                  "to": 8
                }
              },
              "b": 25
            }
          }
        }
      }
    ]
  }
]
```

`switch_costume` only takes a literal name, so a random choice steps through
the costumes `random(1, 4)` times. Every slot sprite gets its own
`randomize` script; a slot can also `hide()` at random
(`if random(1, 4) == 1: hide()` and `else: show()`) for "no item".

## Character creators and mix-and-match

- **Body parts as slots:** `Head`, `Body`, `Legs` sprites stacked with
  anchors from `Body`. Mix-and-match monsters use the same pattern with
  `Enemies/` and `Animals/` costumes.
- **Colour pickers:** a row of swatch buttons, each a clone with a local
  `tint` (`set_effect("color", tint)` on itself); a click sets the global
  `chosen_tint` and broadcasts `tint_changed`, and the selected slot applies
  it.
- **Choosing the slot to edit:** a global `slot` (1 hat, 2 glasses, ...)
  set by clicking the item; arrow keys broadcast `next_item`/`prev_item`, and
  each item acts only `if slot == 1:` (its own number).
- **Showcase / catwalk:** after dressing, a "Done" button broadcasts `show_off`;
  the model glides across the stage (the items follow) and says a line. Load
  `animation` for longer sequences.
- **Photo:** on `snapshot`, every slot `stamp()`s itself, then the Model
  stamps last or first depending on layer order.

## Rules that prevent bugs

- **Each item re-anchors every frame** while worn, from the Model's
  position via `attribute_of`. Never copy the position once and hope it
  stays.
- **Set the layer order at green flag**, back to front, in a chain of
  broadcasts or one script per sprite in order.
- **Costume names are file stems** (`partyhat1`, `sunglassF1`, `hair2`).
  Check them in the context before `switch_costume`.
- **Keep clicks and drags on different sprites or inputs.** A sprite that is
  both clicked-to-cycle and dragged changes style every time it is picked
  up.
- **Reset everything at green flag**: costumes, effects, visibility, worn
  flags and shelf positions.
- **Offsets are tuning values.** Put them in the plan comment
  (`# hat +95, hair +70, glasses +70 above Model`) so the user can say "move
  the hat down a bit" and you can change one number.

## Checklist

- [ ] One sprite per slot; its costumes are the choices.
- [ ] Worn items follow the model's anchor every frame.
- [ ] The layer order is set at green flag.
- [ ] Every slot can be changed (click, key or drag) and emptied.
- [ ] `notes` say how to change each item and which offsets to adjust.
