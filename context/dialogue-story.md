# Dialogue and interactive stories

> Use when: characters talking to each other, a conversation or skit, an
> interactive story, choose-your-own-adventure, a story that asks the
> player's name or choices, a chatbot or talking character that answers
> typed questions, jokes, knock-knock jokes.

Stories are **talk plus choices**. Talk is timing: one character speaks while
the others wait. Choices are `ask`/`answer()` plus a story-state variable
that decides what happens next. Keep the words in **lists** wherever you can,
so editing the story means editing data, not scripts.

## The model

- **Data-driven dialogue.** Two parallel global lists, `who` and `said`, hold
  the script: line 3 is spoken by `list_item(3, "who")` and says
  `list_item(3, "said")`. A director loop broadcasts `speak` once per line
  with `broadcast_and_wait`. Each character's `@on_receive("speak")` script
  checks whether the line is theirs, and if so says it with `say_for`.
  Characters whose line it is not finish at once, so the director waits only
  for the speaker.
- **`ask` takes a literal question** in this harness; a computed question is
  rejected. A speaking sprite can `ask("What's your name?")` directly (the
  question appears in its bubble). To ask about something computed, `say` it
  first and then ask a fixed prompt.
- **`answer()` holds the last reply** until the next `ask`. Copy it into a
  variable (`player_name = answer()`) if you need it later.
- **Story state is a global `chapter`.** A choice sets `chapter` and
  broadcasts `chapter_changed`; the Stage switches the backdrop and each
  character plays its part for that chapter. This is the `scenes` pattern in
  small - load `scenes` for a story with many screens and casts.
- **Validate choices.** Ask again until the reply is one you handle; never let
  an unexpected answer fall through to nothing.
- **`==` ignores case** ("Left" equals "left"), but extra spaces or words
  do not match. Tell the player the exact options: "(left/right)".

## Pattern: director and data-driven dialogue

```python
@on_flag(target="Stage", label="story_start")
def story_start():
    chapter = 1
    switch_backdrop("school1")
    broadcast_and_wait("reset")
    broadcast_and_wait("meet")
    line = 1
    for _ in range(list_length("who")):
        broadcast_and_wait("speak")
        line += 1
    broadcast("choice1")


@on_receive("speak", target="Mia", label="mia_speak")
def mia_speak():
    if list_item(line, "who") == "Mia":
        say_for(list_item(line, "said"), 2.5)


@on_receive("speak", target="Leo", label="leo_speak")
def leo_speak():
    if list_item(line, "who") == "Leo":
        say_for(list_item(line, "said"), 2.5)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Stage",
    "label": "story_start",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "set_var",
        "args": {
          "name": "chapter",
          "value": 1
        }
      },
      {
        "op": "switch_backdrop",
        "args": {
          "backdrop": "school1"
        }
      },
      {
        "op": "broadcast_and_wait",
        "args": {
          "message": "reset"
        }
      },
      {
        "op": "broadcast_and_wait",
        "args": {
          "message": "meet"
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "line",
          "value": 1
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": {
            "op": "list_length",
            "args": {
              "list": "who"
            }
          }
        },
        "body": [
          {
            "op": "broadcast_and_wait",
            "args": {
              "message": "speak"
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "line",
              "delta": 1
            }
          }
        ]
      },
      {
        "op": "broadcast",
        "args": {
          "message": "choice1"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Mia",
    "label": "mia_speak",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "speak"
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
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "line"
                    }
                  },
                  "list": "who"
                }
              },
              "b": "Mia"
            }
          }
        },
        "body": [
          {
            "op": "say_for",
            "args": {
              "text": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "line"
                    }
                  },
                  "list": "said"
                }
              },
              "seconds": 2.5
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Leo",
    "label": "leo_speak",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "speak"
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
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "line"
                    }
                  },
                  "list": "who"
                }
              },
              "b": "Leo"
            }
          }
        },
        "body": [
          {
            "op": "say_for",
            "args": {
              "text": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "line"
                    }
                  },
                  "list": "said"
                }
              },
              "seconds": 2.5
            }
          }
        ]
      }
    ]
  }
]
```

Create the script at module level, one item per line, in order:
`create_list("who", items=["Mia", "Leo", "Mia"])` and
`create_list("said", items=["Did you hear about the old path?", "The one past the school?", "Let's find out where it goes!"])`.
A third character is one more `@on_receive("speak")` script with its own
name. For longer lines, store the seconds in a third list and use
`say_for(list_item(line, "said"), list_item(line, "secs"))`.

## Pattern: the reset and asking the player's name

```python
@on_receive("reset", target="Mia", label="mia_reset")
def mia_reset():
    goto_xy(-120, -60)
    point_in_direction(90)
    say("")
    show()


@on_receive("reset", target="Leo", label="leo_reset")
def leo_reset():
    goto_xy(120, -60)
    point_in_direction(-90)
    say("")
    show()


@on_receive("meet", target="Mia", label="ask_name")
def ask_name():
    ask("Hi! What's your name?")
    player_name = answer()
    say_for("Nice to meet you, " + player_name + "!", 2)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Mia",
    "label": "mia_reset",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "reset"
      }
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": -120,
          "y": -60
        }
      },
      {
        "op": "point_in_direction",
        "args": {
          "degrees": 90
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
    "target": "Leo",
    "label": "leo_reset",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "reset"
      }
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 120,
          "y": -60
        }
      },
      {
        "op": "point_in_direction",
        "args": {
          "degrees": -90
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
    "target": "Mia",
    "label": "ask_name",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "meet"
      }
    },
    "body": [
      {
        "op": "ask",
        "args": {
          "question": "Hi! What's your name?"
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "player_name",
          "value": {
            "op": "answer"
          }
        }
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
                  "a": "Nice to meet you, ",
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "player_name"
                    }
                  }
                }
              },
              "b": "!"
            }
          },
          "seconds": 2
        }
      }
    ]
  }
]
```

`player_name` is a global, so any character can use it later
(`say_for("Come on, " + player_name + "!", 2)`).

## Pattern: a branching choice with validation

```python
@on_receive("choice1", target="Mia", label="fork_in_path")
def fork_in_path():
    ok = 0
    while ok == 0:
        ask("Forest or school hall? (forest/hall)")
        if answer() == "forest" or answer() == "hall":
            ok = 1
        else:
            say_for("Please type forest or hall.", 1.5)
    if answer() == "forest":
        chapter = 2
    else:
        chapter = 3
    broadcast("chapter_changed")


@on_receive("chapter_changed", target="Stage", label="chapter_router")
def chapter_router():
    if chapter == 2:
        switch_backdrop("forest")
    elif chapter == 3:
        switch_backdrop("hall")


@on_receive("chapter_changed", target="Mia", label="mia_chapter")
def mia_chapter():
    if chapter == 2:
        say_for("It's so quiet in the woods...", 2)
        say_for("Wait - did you hear that?", 2)
    elif chapter == 3:
        say_for("The hall is empty. Where is everyone?", 2.5)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Mia",
    "label": "fork_in_path",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "choice1"
      }
    },
    "body": [
      {
        "op": "set_var",
        "args": {
          "name": "ok",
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
                      "name": "ok"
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
            "op": "ask",
            "args": {
              "question": "Forest or school hall? (forest/hall)"
            }
          },
          {
            "op": "if_else",
            "args": {
              "condition": {
                "op": "or",
                "args": {
                  "a": {
                    "op": "equals",
                    "args": {
                      "a": {
                        "op": "answer"
                      },
                      "b": "forest"
                    }
                  },
                  "b": {
                    "op": "equals",
                    "args": {
                      "a": {
                        "op": "answer"
                      },
                      "b": "hall"
                    }
                  }
                }
              }
            },
            "then": [
              {
                "op": "set_var",
                "args": {
                  "name": "ok",
                  "value": 1
                }
              }
            ],
            "else": [
              {
                "op": "say_for",
                "args": {
                  "text": "Please type forest or hall.",
                  "seconds": 1.5
                }
              }
            ]
          }
        ]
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
              "b": "forest"
            }
          }
        },
        "then": [
          {
            "op": "set_var",
            "args": {
              "name": "chapter",
              "value": 2
            }
          }
        ],
        "else": [
          {
            "op": "set_var",
            "args": {
              "name": "chapter",
              "value": 3
            }
          }
        ]
      },
      {
        "op": "broadcast",
        "args": {
          "message": "chapter_changed"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Stage",
    "label": "chapter_router",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "chapter_changed"
      }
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
                  "name": "chapter"
                }
              },
              "b": 2
            }
          }
        },
        "then": [
          {
            "op": "switch_backdrop",
            "args": {
              "backdrop": "forest"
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
                      "name": "chapter"
                    }
                  },
                  "b": 3
                }
              }
            },
            "body": [
              {
                "op": "switch_backdrop",
                "args": {
                  "backdrop": "hall"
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
    "target": "Mia",
    "label": "mia_chapter",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "chapter_changed"
      }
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
                  "name": "chapter"
                }
              },
              "b": 2
            }
          }
        },
        "then": [
          {
            "op": "say_for",
            "args": {
              "text": "It's so quiet in the woods...",
              "seconds": 2
            }
          },
          {
            "op": "say_for",
            "args": {
              "text": "Wait - did you hear that?",
              "seconds": 2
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
                      "name": "chapter"
                    }
                  },
                  "b": 3
                }
              }
            },
            "body": [
              {
                "op": "say_for",
                "args": {
                  "text": "The hall is empty. Where is everyone?",
                  "seconds": 2.5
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

Each new choice is another `choiceN` script and more chapters. Draw the
story as a tree in the plan comment
(`# 1 school -> forest (2) | hall (3); 2 -> cave (4) | home (5)`) and give
every leaf an ending line, so no path just stops.

## Chatbots and talking characters

- Scratch 1.4 has **no "contains" for text**, so match whole answers against
  lists: `if list_contains("greetings", answer()):` with
  `create_list("greetings", items=["hi", "hello", "hey"])`. Keep a fallback
  reply ("I don't understand - try hi or bye").
- A chat loop is `while not (answer() == "bye"):` around ask + replies, with
  the first `ask` before the loop.
- Finding one word inside a sentence needs a letter-by-letter scan with
  `letter_of` and `string_length` into a word buffer, comparing each word
  against a list. That costs about 20 blocks; build it only when asked.
- **Knock-knock / jokes:** two characters, data-driven lines, and one `ask`
  for the player's "Who's there?" part.

## Rules that prevent bugs

- **One speaker at a time.** `broadcast_and_wait` per line, or exact matching
  waits. Never start two `say_for` lines on the same frame from different
  sprites unless they are meant to overlap.
- **Clear the bubbles** in every character's `reset` with `say("")`. A
  bubble from the last run stays until something replaces it.
- **Every choice is validated** and every branch ends somewhere (an ending
  line, `stop_all()`, or a "play again" choice).
- **`ask` questions are literal strings.** Put the player's name or any
  computed text in the `say` before it.
- **Backdrops change only on the Stage** (`switch_backdrop` in the chapter
  router). Characters cannot switch backdrops; they set `chapter` and
  broadcast.
- **Do not name a variable `answer`**; `answer()` is the reporter. Use
  `choice` or `player_name`.
- **Facing each other:** `point_in_direction(90)` on the left character and
  `-90` on the right, with `rotation_style` `left-right`.

## Checklist

- [ ] The dialogue is in `who`/`said` lists (or exact matching waits) and
      only one character speaks at a time.
- [ ] Every character resets position, facing, bubble and visibility.
- [ ] Every `ask` question is a literal; computed text is said first.
- [ ] Every choice loops until valid and every branch has an ending.
- [ ] `notes` explain how to answer ("type forest or hall and press Enter").
