# Typing, reaction and reflex games

> Use when: a typing game or typing speed test, a reaction-time test, a
> reflex or "click it fast" game, whack-a-mole, Simon / memory-sequence
> games, or anything scored by speed or accuracy of the player's input.

These games measure the player. The code has three jobs: **present a
stimulus** at an unpredictable moment, **capture the response** exactly
once, and **score it from `timer()`**. The art can be very simple.

## The model

- **`timer()` is the stopwatch.** Read `start = timer()` when the stimulus
  appears, then compute `timer() - start` when the response comes. Results
  are only accurate to one frame (about 1/30 s); say so if the user wants
  milliseconds.
- **Random delays** stop the player from guessing the rhythm:
  `wait(random(15, 40) / 10)` waits 1.5-4.0 seconds. `random` returns whole
  numbers, so divide for fractions.
- **One response per stimulus.** After reading a key, wait for it to be
  released (`wait_until(not key_pressed("space"))`) before the next round.
  After a click, hide the target or set a flag.
- **Typing uses `ask`.** Scratch 1.4 has no "any letter was typed" reporter.
  `ask` opens the answer box, and `answer()` is what the player typed when
  they pressed Enter. A key hat per letter would take 26 scripts - do not.
- **The `ask` question must be a literal string** in this harness:
  `ask("Type: " + word)` is rejected. Show the changing part another way: the
  sprite `say(...)`s the word, then the **Stage** asks a fixed prompt. When
  the Stage asks, the prompt sits in the answer box and the sprite's speech
  bubble stays on screen.
- **`==` ignores case**, so `"Cat" == "cat"`. Spaces still count.

## Pattern: typing test with `ask`

```python
@on_flag(target="Typist", label="typing_round")
def typing_round():
    goto_xy(0, -100)
    say("")
    show()
    score = 0
    misses = 0
    reset_timer()
    for _ in range(10):
        word = list_item(random(1, list_length("words")), "words")
        say("Type: " + word)
        broadcast_and_wait("ask_typed")
        if answer() == word:
            score += 1
        else:
            misses += 1
            say_for("It was " + word, 1)
    say("Score " + score + "/10, " + misses + " missed, " + round(timer()) + " s")


@on_receive("ask_typed", target="Stage", label="ask_typed")
def ask_typed():
    ask("Type it and press Enter")
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Typist",
    "label": "typing_round",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 0,
          "y": -100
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
          "name": "score",
          "value": 0
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "misses",
          "value": 0
        }
      },
      {
        "op": "reset_timer"
      },
      {
        "op": "repeat",
        "args": {
          "count": 10
        },
        "body": [
          {
            "op": "set_var",
            "args": {
              "name": "word",
              "value": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "random",
                    "args": {
                      "from": 1,
                      "to": {
                        "op": "list_length",
                        "args": {
                          "list": "words"
                        }
                      }
                    }
                  },
                  "list": "words"
                }
              }
            }
          },
          {
            "op": "say",
            "args": {
              "text": {
                "op": "join",
                "args": {
                  "a": "Type: ",
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "word"
                    }
                  }
                }
              }
            }
          },
          {
            "op": "broadcast_and_wait",
            "args": {
              "message": "ask_typed"
            }
          },
          {
            "op": "if_else",
            "args": {
              "condition": {
                "op": "equals",
                "args": {
                  "a": {
                    "op": "answer"
                  },
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "word"
                    }
                  }
                }
              }
            },
            "then": [
              {
                "op": "change_var",
                "args": {
                  "name": "score",
                  "delta": 1
                }
              }
            ],
            "else": [
              {
                "op": "change_var",
                "args": {
                  "name": "misses",
                  "delta": 1
                }
              },
              {
                "op": "say_for",
                "args": {
                  "text": {
                    "op": "join",
                    "args": {
                      "a": "It was ",
                      "b": {
                        "op": "get_var",
                        "args": {
                          "name": "word"
                        }
                      }
                    }
                  },
                  "seconds": 1
                }
              }
            ]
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
                  "a": {
                    "op": "join",
                    "args": {
                      "a": {
                        "op": "join",
                        "args": {
                          "a": {
                            "op": "join",
                            "args": {
                              "a": {
                                "op": "join",
                                "args": {
                                  "a": "Score ",
                                  "b": {
                                    "op": "get_var",
                                    "args": {
                                      "name": "score"
                                    }
                                  }
                                }
                              },
                              "b": "/10, "
                            }
                          },
                          "b": {
                            "op": "get_var",
                            "args": {
                              "name": "misses"
                            }
                          }
                        }
                      },
                      "b": " missed, "
                    }
                  },
                  "b": {
                    "op": "round",
                    "args": {
                      "n": {
                        "op": "timer"
                      }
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
  },
  {
    "action": "add_script",
    "target": "Stage",
    "label": "ask_typed",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "ask_typed"
      }
    },
    "body": [
      {
        "op": "ask",
        "args": {
          "question": "Type it and press Enter"
        }
      }
    ]
  }
]
```

`broadcast_and_wait` returns when the Stage's `ask` has an answer, so
`answer()` is ready on the next line.

Create the word list at module level:
`create_list("words", items=["apple", "river", "planet", "zebra", "orange"])`.
For words per minute, count characters as they are typed (`chars +=
string_length(word)` on a correct answer); then WPM is
`round((chars / 5) / (timer() / 60))`.

## Pattern: reaction-time test with false-start detection

```python
@on_flag(target="Light", label="reaction_test")
def reaction_test():
    goto_xy(0, 0)
    set_size(150)
    show()
    best = 0
    for _ in range(5):
        switch_costume("button")
        say("Wait for it...")
        go_time = timer() + random(15, 40) / 10
        early = 0
        while timer() < go_time:
            if key_pressed("space"):
                early = 1
            wait(0.01)
        switch_costume("buttonPressed")
        say("NOW!")
        start = timer()
        wait_until(key_pressed("space"))
        reaction = round((timer() - start) * 1000)
        if early == 1:
            say_for("Too early!", 1.5)
        else:
            say_for(reaction + " ms", 1.5)
            if best == 0 or reaction < best:
                best = reaction
        wait_until(not key_pressed("space"))
    say("Best: " + best + " ms")
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Light",
  "label": "reaction_test",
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
      "op": "set_size",
      "args": {
        "percent": 150
      }
    },
    {
      "op": "show"
    },
    {
      "op": "set_var",
      "args": {
        "name": "best",
        "value": 0
      }
    },
    {
      "op": "repeat",
      "args": {
        "count": 5
      },
      "body": [
        {
          "op": "switch_costume",
          "args": {
            "costume": "button"
          }
        },
        {
          "op": "say",
          "args": {
            "text": "Wait for it..."
          }
        },
        {
          "op": "set_var",
          "args": {
            "name": "go_time",
            "value": {
              "op": "add",
              "args": {
                "a": {
                  "op": "timer"
                },
                "b": {
                  "op": "divide",
                  "args": {
                    "a": {
                      "op": "random",
                      "args": {
                        "from": 15,
                        "to": 40
                      }
                    },
                    "b": 10
                  }
                }
              }
            }
          }
        },
        {
          "op": "set_var",
          "args": {
            "name": "early",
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
                  "op": "less_than",
                  "args": {
                    "a": {
                      "op": "timer"
                    },
                    "b": {
                      "op": "get_var",
                      "args": {
                        "name": "go_time"
                      }
                    }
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
                    "key": "space"
                  }
                }
              },
              "body": [
                {
                  "op": "set_var",
                  "args": {
                    "name": "early",
                    "value": 1
                  }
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
        },
        {
          "op": "switch_costume",
          "args": {
            "costume": "buttonPressed"
          }
        },
        {
          "op": "say",
          "args": {
            "text": "NOW!"
          }
        },
        {
          "op": "set_var",
          "args": {
            "name": "start",
            "value": {
              "op": "timer"
            }
          }
        },
        {
          "op": "wait_until",
          "args": {
            "condition": {
              "op": "key_pressed",
              "args": {
                "key": "space"
              }
            }
          }
        },
        {
          "op": "set_var",
          "args": {
            "name": "reaction",
            "value": {
              "op": "round",
              "args": {
                "n": {
                  "op": "multiply",
                  "args": {
                    "a": {
                      "op": "subtract",
                      "args": {
                        "a": {
                          "op": "timer"
                        },
                        "b": {
                          "op": "get_var",
                          "args": {
                            "name": "start"
                          }
                        }
                      }
                    },
                    "b": 1000
                  }
                }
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
                    "name": "early"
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
                "text": "Too early!",
                "seconds": 1.5
              }
            }
          ],
          "else": [
            {
              "op": "say_for",
              "args": {
                "text": {
                  "op": "join",
                  "args": {
                    "a": {
                      "op": "get_var",
                      "args": {
                        "name": "reaction"
                      }
                    },
                    "b": " ms"
                  }
                },
                "seconds": 1.5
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
                            "name": "best"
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
                            "name": "reaction"
                          }
                        },
                        "b": {
                          "op": "get_var",
                          "args": {
                            "name": "best"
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
                    "name": "best",
                    "value": {
                      "op": "get_var",
                      "args": {
                        "name": "reaction"
                      }
                    }
                  }
                }
              ]
            }
          ]
        },
        {
          "op": "wait_until",
          "args": {
            "condition": {
              "op": "not",
              "args": {
                "a": {
                  "op": "key_pressed",
                  "args": {
                    "key": "space"
                  }
                }
              }
            }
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
                "a": "Best: ",
                "b": {
                  "op": "get_var",
                  "args": {
                    "name": "best"
                  }
                }
              }
            },
            "b": " ms"
          }
        }
      }
    }
  ]
}
```

The two costumes `button` / `buttonPressed` are the "wait" and "go" states. A
colour change works too: `set_effect("color", 0)` versus
`set_effect("color", 70)`. The `while timer() < go_time:` loop keeps watching
the key during the random wait, which is what catches false starts.

## Pattern: whack-a-mole with clones

Holes are positions in two lists. The `Mole` template stamps one clone per
hole; each clone pops up at random times until the 30-second round ends.
Clicking a shown clone scores and hides it.

```python
@on_flag(target="Mole", label="dig_holes")
def dig_holes():
    say("")
    hide()
    set_size(60)
    whacks = 0
    reset_timer()
    hole = 1
    for _ in range(list_length("hole_x")):
        goto_xy(list_item(hole, "hole_x"), list_item(hole, "hole_y"))
        create_clone("myself")
        hole += 1
    wait_until(timer() > 30)
    goto_xy(0, 150)
    show()
    say("Time! You whacked " + whacks)


@on_clone_start(target="Mole", label="mole_pop")
def mole_pop():
    while timer() < 30:
        hide()
        wait(random(10, 40) / 10)
        show()
        wait(0.9)
    hide()


@on_click(target="Mole", label="whack")
def whack():
    if timer() < 30:
        whacks += 1
        hide()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Mole",
    "label": "dig_holes",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "say",
        "args": {
          "text": ""
        }
      },
      {
        "op": "hide"
      },
      {
        "op": "set_size",
        "args": {
          "percent": 60
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "whacks",
          "value": 0
        }
      },
      {
        "op": "reset_timer"
      },
      {
        "op": "set_var",
        "args": {
          "name": "hole",
          "value": 1
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": {
            "op": "list_length",
            "args": {
              "list": "hole_x"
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
                      "name": "hole"
                    }
                  },
                  "list": "hole_x"
                }
              },
              "y": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "hole"
                    }
                  },
                  "list": "hole_y"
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
              "name": "hole",
              "delta": 1
            }
          }
        ]
      },
      {
        "op": "wait_until",
        "args": {
          "condition": {
            "op": "greater_than",
            "args": {
              "a": {
                "op": "timer"
              },
              "b": 30
            }
          }
        }
      },
      {
        "op": "goto_xy",
        "args": {
          "x": 0,
          "y": 150
        }
      },
      {
        "op": "show"
      },
      {
        "op": "say",
        "args": {
          "text": {
            "op": "join",
            "args": {
              "a": "Time! You whacked ",
              "b": {
                "op": "get_var",
                "args": {
                  "name": "whacks"
                }
              }
            }
          }
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Mole",
    "label": "mole_pop",
    "hat": {
      "op": "when_clone_start"
    },
    "body": [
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
                    "op": "timer"
                  },
                  "b": 30
                }
              }
            }
          }
        },
        "body": [
          {
            "op": "hide"
          },
          {
            "op": "wait",
            "args": {
              "seconds": {
                "op": "divide",
                "args": {
                  "a": {
                    "op": "random",
                    "args": {
                      "from": 10,
                      "to": 40
                    }
                  },
                  "b": 10
                }
              }
            }
          },
          {
            "op": "show"
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.9
            }
          }
        ]
      },
      {
        "op": "hide"
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Mole",
    "label": "whack",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "if",
        "args": {
          "condition": {
            "op": "less_than",
            "args": {
              "a": {
                "op": "timer"
              },
              "b": 30
            }
          }
        },
        "body": [
          {
            "op": "change_var",
            "args": {
              "name": "whacks",
              "delta": 1
            }
          },
          {
            "op": "hide"
          }
        ]
      }
    ]
  }
]
```

Hidden clones cannot be clicked, so only a mole that is up can score. The
click hides the mole at once; its own loop hides it again later, which is
harmless. Shorten the `wait(0.9)` as the round goes on for difficulty
(`wait(1 - timer() / 60)`).

## Pattern: Simon - repeat the growing sequence

Four pad clones, each with a local `pad` number (1-4) and its own colour. The
original runs the rounds. `lit` names the pad to flash, and `pos` is how far
into the sequence the player has got.

```python
@on_flag(target="Pad", label="simon")
def simon():
    hide()
    set_size(80)
    pad = 1
    goto_xy(-60, 60)
    set_effect("color", 0)
    create_clone("myself")
    pad = 2
    goto_xy(60, 60)
    set_effect("color", 50)
    create_clone("myself")
    pad = 3
    goto_xy(-60, -60)
    set_effect("color", 100)
    create_clone("myself")
    pad = 4
    goto_xy(60, -60)
    set_effect("color", 150)
    create_clone("myself")
    pad = 0
    delete_from_list("all", "seq")
    playing = 1
    while playing == 1:
        add_to_list(random(1, 4), "seq")
        waiting = 0
        wait(0.6)
        pos = 1
        for _ in range(list_length("seq")):
            lit = list_item(pos, "seq")
            broadcast_and_wait("flash")
            pos += 1
        pos = 1
        waiting = 1
        wait_until(waiting == 0)


@on_clone_start(target="Pad", label="pad_show")
def pad_show():
    show()


@on_receive("flash", target="Pad", label="flash")
def flash():
    if pad == lit:
        set_effect("brightness", 60)
        play_note(56 + pad * 4, 0.4)
        set_effect("brightness", 0)
        wait(0.1)


@on_click(target="Pad", label="pad_press")
def pad_press():
    if waiting == 1:
        lit = pad
        broadcast_and_wait("flash")
        if pad == list_item(pos, "seq"):
            pos += 1
            if pos > list_length("seq"):
                waiting = 0
        else:
            playing = 0
            waiting = 0
            say_for("Wrong! You remembered " + (list_length("seq") - 1), 2)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Pad",
    "label": "simon",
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
          "percent": 80
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "pad",
          "value": 1
        }
      },
      {
        "op": "goto_xy",
        "args": {
          "x": -60,
          "y": 60
        }
      },
      {
        "op": "set_effect",
        "args": {
          "effect": "color",
          "value": 0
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
          "name": "pad",
          "value": 2
        }
      },
      {
        "op": "goto_xy",
        "args": {
          "x": 60,
          "y": 60
        }
      },
      {
        "op": "set_effect",
        "args": {
          "effect": "color",
          "value": 50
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
          "name": "pad",
          "value": 3
        }
      },
      {
        "op": "goto_xy",
        "args": {
          "x": -60,
          "y": -60
        }
      },
      {
        "op": "set_effect",
        "args": {
          "effect": "color",
          "value": 100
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
          "name": "pad",
          "value": 4
        }
      },
      {
        "op": "goto_xy",
        "args": {
          "x": 60,
          "y": -60
        }
      },
      {
        "op": "set_effect",
        "args": {
          "effect": "color",
          "value": 150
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
          "name": "pad",
          "value": 0
        }
      },
      {
        "op": "delete_from_list",
        "args": {
          "index": "all",
          "list": "seq"
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "playing",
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
                "op": "equals",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "playing"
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
            "op": "add_to_list",
            "args": {
              "item": {
                "op": "random",
                "args": {
                  "from": 1,
                  "to": 4
                }
              },
              "list": "seq"
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "waiting",
              "value": 0
            }
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.6
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "pos",
              "value": 1
            }
          },
          {
            "op": "repeat",
            "args": {
              "count": {
                "op": "list_length",
                "args": {
                  "list": "seq"
                }
              }
            },
            "body": [
              {
                "op": "set_var",
                "args": {
                  "name": "lit",
                  "value": {
                    "op": "list_item",
                    "args": {
                      "index": {
                        "op": "get_var",
                        "args": {
                          "name": "pos"
                        }
                      },
                      "list": "seq"
                    }
                  }
                }
              },
              {
                "op": "broadcast_and_wait",
                "args": {
                  "message": "flash"
                }
              },
              {
                "op": "change_var",
                "args": {
                  "name": "pos",
                  "delta": 1
                }
              }
            ]
          },
          {
            "op": "set_var",
            "args": {
              "name": "pos",
              "value": 1
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "waiting",
              "value": 1
            }
          },
          {
            "op": "wait_until",
            "args": {
              "condition": {
                "op": "equals",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "waiting"
                    }
                  },
                  "b": 0
                }
              }
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Pad",
    "label": "pad_show",
    "hat": {
      "op": "when_clone_start"
    },
    "body": [
      {
        "op": "show"
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Pad",
    "label": "flash",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "flash"
      }
    },
    "body": [
      {
        "op": "if",
        "args": {
          "condition": {
            "op": "equals",
            "args": {
              "a": {
                "op": "get_var",
                "args": {
                  "name": "pad"
                }
              },
              "b": {
                "op": "get_var",
                "args": {
                  "name": "lit"
                }
              }
            }
          }
        },
        "body": [
          {
            "op": "set_effect",
            "args": {
              "effect": "brightness",
              "value": 60
            }
          },
          {
            "op": "play_note",
            "args": {
              "note": {
                "op": "add",
                "args": {
                  "a": 56,
                  "b": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "pad"
                        }
                      },
                      "b": 4
                    }
                  }
                }
              },
              "beats": 0.4
            }
          },
          {
            "op": "set_effect",
            "args": {
              "effect": "brightness",
              "value": 0
            }
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.1
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Pad",
    "label": "pad_press",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "if",
        "args": {
          "condition": {
            "op": "equals",
            "args": {
              "a": {
                "op": "get_var",
                "args": {
                  "name": "waiting"
                }
              },
              "b": 1
            }
          }
        },
        "body": [
          {
            "op": "set_var",
            "args": {
              "name": "lit",
              "value": {
                "op": "get_var",
                "args": {
                  "name": "pad"
                }
              }
            }
          },
          {
            "op": "broadcast_and_wait",
            "args": {
              "message": "flash"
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
                      "name": "pad"
                    }
                  },
                  "b": {
                    "op": "list_item",
                    "args": {
                      "index": {
                        "op": "get_var",
                        "args": {
                          "name": "pos"
                        }
                      },
                      "list": "seq"
                    }
                  }
                }
              }
            },
            "then": [
              {
                "op": "change_var",
                "args": {
                  "name": "pos",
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
                          "name": "pos"
                        }
                      },
                      "b": {
                        "op": "list_length",
                        "args": {
                          "list": "seq"
                        }
                      }
                    }
                  }
                },
                "body": [
                  {
                    "op": "set_var",
                    "args": {
                      "name": "waiting",
                      "value": 0
                    }
                  }
                ]
              }
            ],
            "else": [
              {
                "op": "set_var",
                "args": {
                  "name": "playing",
                  "value": 0
                }
              },
              {
                "op": "set_var",
                "args": {
                  "name": "waiting",
                  "value": 0
                }
              },
              {
                "op": "say_for",
                "args": {
                  "text": {
                    "op": "join",
                    "args": {
                      "a": "Wrong! You remembered ",
                      "b": {
                        "op": "subtract",
                        "args": {
                          "a": {
                            "op": "list_length",
                            "args": {
                              "list": "seq"
                            }
                          },
                          "b": 1
                        }
                      }
                    }
                  },
                  "seconds": 2
                }
              }
            ]
          }
        ]
      }
    ]
  }
]
```

The original's `pad` is 0, so it never flashes. `play_note` plays a
different pitch per pad and lasts 0.4 beats, so the flash lasts as long as the
note. Use `set_effect("brightness", 0)` rather than `clear_effects()`, which
would also wipe the pad's colour.

## Rules that prevent bugs

- **Read the key once per round**, then wait for its release. Without that,
  one held key answers every following round.
- **Separate stimulus and response.** The stimulus appears after a random
  delay; the response is only accepted after it (track false starts with a
  flag).
- **Use `ask` for words**, never 26 key hats. `answer()` keeps its value until
  the next `ask`. The question is a literal; put anything computed in a
  `say` bubble or a variable monitor.
- **Time limits come from `timer()`**: `wait_until(timer() > 30)` or `while
  timer() < 30:`. Reset it once at green flag, in the script that owns the
  round.
- **Clone targets score themselves** (`@on_click` runs only in the clicked
  clone); only the original spawns.
- **Show results in a bubble or a monitor**: `say("Best: " + best + " ms")`
  or `show_variable("best")`.

## Checklist

- [ ] Every round has a random delay, one stimulus and one captured response.
- [ ] Scores and times reset at green flag; `timer()` is reset by the round
      owner.
- [ ] Held keys are released before the next round.
- [ ] Typed input goes through `ask`/`answer()`.
- [ ] `notes` say how to play ("press space when the button lights up").
