# Board, card and puzzle games

> Use when: tic-tac-toe / noughts and crosses, connect four, memory or
> matching-pairs cards, sliding puzzles, checkers, minesweeper-style grids,
> or any turn-based board or card game where the state is a grid of cells.

Board games are **state machines over a list**. The board lives in a list,
one item per cell, and the sprites only draw it. A move means checking the
list, writing the list, redrawing, then checking for a win. Never keep the
game state in costumes or positions - you cannot read it back reliably.

## The model

- **One list is the board.** A 3x3 board is 9 items, row by row: cell =
  `(row - 1) * 3 + col`, with rows and columns starting at 1. Use `"-"` for
  empty and short values (`"X"`, `"O"`, `1`, `2`) for pieces. Lists are
  1-based.
- **Turns are a global.** `turn` holds whose move it is (`"X"`/`"O"` or
  `1`/`2`). It flips after a valid move only, and only if nobody has won.
- **A click becomes a cell.** Either click the Stage and work out the cell
  from `mouse_x()`/`mouse_y()` (this needs no sprite per cell), or click one
  clone per cell, where each clone keeps its `cell` number as a local.
- **Draw with pen and stamp.** Draw the grid lines with the pen once. Show a
  placed piece by `stamp()`ing a costume at the cell centre. Stamps are not
  sprites, so the Stage still receives clicks under them.
- **Check the win from data.** The 8 tic-tac-toe lines are stored as strings
  in a `lines` list (`"123"`, `"456"`, ... `"357"`); `letter_of` pulls out the
  three cell numbers. No 8-way `if` chain.
- **`winner` stops the game.** `""` while playing, then `"X"`, `"O"` or
  `"draw"`. Every move handler first checks `winner == ""`.

## Pattern: tic-tac-toe board and reset

Cells are 100 pixels with the centre cell at (0, 0), so the board spans
-150..150 and its lines sit at -50 and 50.

```python
@on_flag(target="Mark", label="new_game")
def new_game():
    pen_clear()
    say("")
    hide()
    delete_from_list("all", "board")
    for _ in range(9):
        add_to_list("-", "board")
    turn = "X"
    winner = ""
    moves = 0
    set_pen_color("#333333")
    set_pen_size(6)
    pen_up()
    goto_xy(-50, 150)
    pen_down()
    goto_xy(-50, -150)
    pen_up()
    goto_xy(50, 150)
    pen_down()
    goto_xy(50, -150)
    pen_up()
    goto_xy(-150, 50)
    pen_down()
    goto_xy(150, 50)
    pen_up()
    goto_xy(-150, -50)
    pen_down()
    goto_xy(150, -50)
    pen_up()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Mark",
  "label": "new_game",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "pen_clear"
    },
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
      "op": "delete_from_list",
      "args": {
        "index": "all",
        "list": "board"
      }
    },
    {
      "op": "repeat",
      "args": {
        "count": 9
      },
      "body": [
        {
          "op": "add_to_list",
          "args": {
            "item": "-",
            "list": "board"
          }
        }
      ]
    },
    {
      "op": "set_var",
      "args": {
        "name": "turn",
        "value": "X"
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "winner",
        "value": ""
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "moves",
        "value": 0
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
      "op": "pen_up"
    },
    {
      "op": "goto_xy",
      "args": {
        "x": -50,
        "y": 150
      }
    },
    {
      "op": "pen_down"
    },
    {
      "op": "goto_xy",
      "args": {
        "x": -50,
        "y": -150
      }
    },
    {
      "op": "pen_up"
    },
    {
      "op": "goto_xy",
      "args": {
        "x": 50,
        "y": 150
      }
    },
    {
      "op": "pen_down"
    },
    {
      "op": "goto_xy",
      "args": {
        "x": 50,
        "y": -150
      }
    },
    {
      "op": "pen_up"
    },
    {
      "op": "goto_xy",
      "args": {
        "x": -150,
        "y": 50
      }
    },
    {
      "op": "pen_down"
    },
    {
      "op": "goto_xy",
      "args": {
        "x": 150,
        "y": 50
      }
    },
    {
      "op": "pen_up"
    },
    {
      "op": "goto_xy",
      "args": {
        "x": -150,
        "y": -50
      }
    },
    {
      "op": "pen_down"
    },
    {
      "op": "goto_xy",
      "args": {
        "x": 150,
        "y": -50
      }
    },
    {
      "op": "pen_up"
    }
  ]
}
```

## Pattern: click a cell, place a mark

```python
@on_stage_click(target="Stage", label="board_click")
def board_click():
    broadcast("place")


@on_receive("place", target="Mark", label="place_mark")
def place_mark():
    if winner == "" and abs(mouse_x()) < 150 and abs(mouse_y()) < 150:
        col = 1
        if mouse_x() > -50:
            col = 2
        if mouse_x() > 50:
            col = 3
        row = 1
        if mouse_y() < 50:
            row = 2
        if mouse_y() < -50:
            row = 3
        cell = (row - 1) * 3 + col
        if list_item(cell, "board") == "-":
            replace_in_list(cell, "board", turn)
            goto_xy(col * 100 - 200, 200 - row * 100)
            if turn == "X":
                switch_costume("x")
            else:
                switch_costume("o")
            show()
            stamp()
            hide()
            moves += 1
            broadcast_and_wait("check_win")
            if winner == "":
                if turn == "X":
                    turn = "O"
                else:
                    turn = "X"
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Stage",
    "label": "board_click",
    "hat": {
      "op": "when_stage_clicked"
    },
    "body": [
      {
        "op": "broadcast",
        "args": {
          "message": "place"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Mark",
    "label": "place_mark",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "place"
      }
    },
    "body": [
      {
        "op": "if",
        "args": {
          "condition": {
            "op": "and",
            "args": {
              "a": {
                "op": "and",
                "args": {
                  "a": {
                    "op": "equals",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "winner"
                        }
                      },
                      "b": ""
                    }
                  },
                  "b": {
                    "op": "less_than",
                    "args": {
                      "a": {
                        "op": "abs",
                        "args": {
                          "n": {
                            "op": "mouse_x"
                          }
                        }
                      },
                      "b": 150
                    }
                  }
                }
              },
              "b": {
                "op": "less_than",
                "args": {
                  "a": {
                    "op": "abs",
                    "args": {
                      "n": {
                        "op": "mouse_y"
                      }
                    }
                  },
                  "b": 150
                }
              }
            }
          }
        },
        "body": [
          {
            "op": "set_var",
            "args": {
              "name": "col",
              "value": 1
            }
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "greater_than",
                "args": {
                  "a": {
                    "op": "mouse_x"
                  },
                  "b": -50
                }
              }
            },
            "body": [
              {
                "op": "set_var",
                "args": {
                  "name": "col",
                  "value": 2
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
                    "op": "mouse_x"
                  },
                  "b": 50
                }
              }
            },
            "body": [
              {
                "op": "set_var",
                "args": {
                  "name": "col",
                  "value": 3
                }
              }
            ]
          },
          {
            "op": "set_var",
            "args": {
              "name": "row",
              "value": 1
            }
          },
          {
            "op": "if",
            "args": {
              "condition": {
                "op": "less_than",
                "args": {
                  "a": {
                    "op": "mouse_y"
                  },
                  "b": 50
                }
              }
            },
            "body": [
              {
                "op": "set_var",
                "args": {
                  "name": "row",
                  "value": 2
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
                    "op": "mouse_y"
                  },
                  "b": -50
                }
              }
            },
            "body": [
              {
                "op": "set_var",
                "args": {
                  "name": "row",
                  "value": 3
                }
              }
            ]
          },
          {
            "op": "set_var",
            "args": {
              "name": "cell",
              "value": {
                "op": "add",
                "args": {
                  "a": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "subtract",
                        "args": {
                          "a": {
                            "op": "get_var",
                            "args": {
                              "name": "row"
                            }
                          },
                          "b": 1
                        }
                      },
                      "b": 3
                    }
                  },
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "col"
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
                "op": "equals",
                "args": {
                  "a": {
                    "op": "list_item",
                    "args": {
                      "index": {
                        "op": "get_var",
                        "args": {
                          "name": "cell"
                        }
                      },
                      "list": "board"
                    }
                  },
                  "b": "-"
                }
              }
            },
            "body": [
              {
                "op": "replace_in_list",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "cell"
                    }
                  },
                  "list": "board",
                  "item": {
                    "op": "get_var",
                    "args": {
                      "name": "turn"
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
                      "a": {
                        "op": "multiply",
                        "args": {
                          "a": {
                            "op": "get_var",
                            "args": {
                              "name": "col"
                            }
                          },
                          "b": 100
                        }
                      },
                      "b": 200
                    }
                  },
                  "y": {
                    "op": "subtract",
                    "args": {
                      "a": 200,
                      "b": {
                        "op": "multiply",
                        "args": {
                          "a": {
                            "op": "get_var",
                            "args": {
                              "name": "row"
                            }
                          },
                          "b": 100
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
                          "name": "turn"
                        }
                      },
                      "b": "X"
                    }
                  }
                },
                "then": [
                  {
                    "op": "switch_costume",
                    "args": {
                      "costume": "x"
                    }
                  }
                ],
                "else": [
                  {
                    "op": "switch_costume",
                    "args": {
                      "costume": "o"
                    }
                  }
                ]
              },
              {
                "op": "show"
              },
              {
                "op": "stamp"
              },
              {
                "op": "hide"
              },
              {
                "op": "change_var",
                "args": {
                  "name": "moves",
                  "delta": 1
                }
              },
              {
                "op": "broadcast_and_wait",
                "args": {
                  "message": "check_win"
                }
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
                          "name": "winner"
                        }
                      },
                      "b": ""
                    }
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
                              "name": "turn"
                            }
                          },
                          "b": "X"
                        }
                      }
                    },
                    "then": [
                      {
                        "op": "set_var",
                        "args": {
                          "name": "turn",
                          "value": "O"
                        }
                      }
                    ],
                    "else": [
                      {
                        "op": "set_var",
                        "args": {
                          "name": "turn",
                          "value": "X"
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
  }
]
```

`broadcast_and_wait` makes the win check finish before the turn flips. A
taken cell does nothing: no turn change, no stamp. For a computer opponent,
add an `@on_receive("cpu_move")` script on `Mark` that picks a random cell
with `"-"` in it, places `"O"` the same way, and is broadcast right after the
player's move when `winner == ""`.

## Pattern: win and draw check from a lines list

```python
@on_receive("check_win", target="Mark", label="check_win")
def check_win():
    k = 1
    while k <= list_length("lines") and winner == "":
        trio = list_item(k, "lines")
        a = list_item(letter_of(1, trio), "board")
        b = list_item(letter_of(2, trio), "board")
        c = list_item(letter_of(3, trio), "board")
        if a != "-" and a == b and b == c:
            winner = a
        k += 1
    if winner != "":
        goto_xy(0, 165)
        show()
        say(winner + " wins!")
    elif moves == 9:
        winner = "draw"
        goto_xy(0, 165)
        show()
        say("It's a draw!")
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Mark",
  "label": "check_win",
  "hat": {
    "op": "when_receive",
    "args": {
      "message": "check_win"
    }
  },
  "body": [
    {
      "op": "set_var",
      "args": {
        "name": "k",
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
              "op": "and",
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
                            "name": "k"
                          }
                        },
                        "b": {
                          "op": "list_length",
                          "args": {
                            "list": "lines"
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
                        "b": {
                          "op": "list_length",
                          "args": {
                            "list": "lines"
                          }
                        }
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
                        "name": "winner"
                      }
                    },
                    "b": ""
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
            "name": "trio",
            "value": {
              "op": "list_item",
              "args": {
                "index": {
                  "op": "get_var",
                  "args": {
                    "name": "k"
                  }
                },
                "list": "lines"
              }
            }
          }
        },
        {
          "op": "set_var",
          "args": {
            "name": "a",
            "value": {
              "op": "list_item",
              "args": {
                "index": {
                  "op": "letter_of",
                  "args": {
                    "index": 1,
                    "string": {
                      "op": "get_var",
                      "args": {
                        "name": "trio"
                      }
                    }
                  }
                },
                "list": "board"
              }
            }
          }
        },
        {
          "op": "set_var",
          "args": {
            "name": "b",
            "value": {
              "op": "list_item",
              "args": {
                "index": {
                  "op": "letter_of",
                  "args": {
                    "index": 2,
                    "string": {
                      "op": "get_var",
                      "args": {
                        "name": "trio"
                      }
                    }
                  }
                },
                "list": "board"
              }
            }
          }
        },
        {
          "op": "set_var",
          "args": {
            "name": "c",
            "value": {
              "op": "list_item",
              "args": {
                "index": {
                  "op": "letter_of",
                  "args": {
                    "index": 3,
                    "string": {
                      "op": "get_var",
                      "args": {
                        "name": "trio"
                      }
                    }
                  }
                },
                "list": "board"
              }
            }
          }
        },
        {
          "op": "if",
          "args": {
            "condition": {
              "op": "and",
              "args": {
                "a": {
                  "op": "and",
                  "args": {
                    "a": {
                      "op": "not",
                      "args": {
                        "a": {
                          "op": "equals",
                          "args": {
                            "a": {
                              "op": "get_var",
                              "args": {
                                "name": "a"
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
                            "name": "a"
                          }
                        },
                        "b": {
                          "op": "get_var",
                          "args": {
                            "name": "b"
                          }
                        }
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
                        "name": "b"
                      }
                    },
                    "b": {
                      "op": "get_var",
                      "args": {
                        "name": "c"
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
                "name": "winner",
                "value": {
                  "op": "get_var",
                  "args": {
                    "name": "a"
                  }
                }
              }
            }
          ]
        },
        {
          "op": "change_var",
          "args": {
            "name": "k",
            "delta": 1
          }
        }
      ]
    },
    {
      "op": "if_else",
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
                    "name": "winner"
                  }
                },
                "b": ""
              }
            }
          }
        }
      },
      "then": [
        {
          "op": "goto_xy",
          "args": {
            "x": 0,
            "y": 165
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
                "a": {
                  "op": "get_var",
                  "args": {
                    "name": "winner"
                  }
                },
                "b": " wins!"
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
                    "name": "moves"
                  }
                },
                "b": 9
              }
            }
          },
          "body": [
            {
              "op": "set_var",
              "args": {
                "name": "winner",
                "value": "draw"
              }
            },
            {
              "op": "goto_xy",
              "args": {
                "x": 0,
                "y": 165
              }
            },
            {
              "op": "show"
            },
            {
              "op": "say",
              "args": {
                "text": "It's a draw!"
              }
            }
          ]
        }
      ]
    }
  ]
}
```

Create `lines` at module level:
`create_list("lines", items=["123", "456", "789", "147", "258", "369", "159", "357"])`.
Scratch `==` ignores letter case, which is fine for `"X"`/`"O"`.

## Pattern: memory / matching pairs with clones

One `Card` template: costume 1 is the card back, costumes 2+ are the faces.
The deal fills `deck` with pairs, shuffles it with random swaps, then stamps
one clone per slot. Each clone keeps its own `face` (a local) and a `done`
flag.

```python
@on_flag(target="Card", label="deal")
def deal():
    hide()
    switch_costume("button")
    first_face = 0
    busy = 0
    pairs = 0
    delete_from_list("all", "deck")
    i = 1
    for _ in range(4):
        add_to_list(i, "deck")
        add_to_list(i, "deck")
        i += 1
    for _ in range(20):
        i = random(1, 8)
        j = random(1, 8)
        tmp = list_item(i, "deck")
        replace_in_list(i, "deck", list_item(j, "deck"))
        replace_in_list(j, "deck", tmp)
    slot = 0
    for _ in range(8):
        face = list_item(slot + 1, "deck")
        done = 0
        goto_xy(-150 + (slot % 4) * 100, 60 - round((slot - slot % 4) / 4) * 120)
        create_clone("myself")
        slot += 1


@on_clone_start(target="Card", label="card_show")
def card_show():
    show()


@on_click(target="Card", label="flip")
def flip():
    if costume_number() == 1 and busy == 0 and done == 0:
        for _ in range(face):
            next_costume()
        if first_face == 0:
            first_face = face
        else:
            busy = 1
            wait(0.8)
            if first_face == face:
                pairs += 1
                broadcast_and_wait("matched")
            else:
                broadcast_and_wait("unflip")
            first_face = 0
            busy = 0
            if pairs == 4:
                say("All pairs found!")


@on_receive("matched", target="Card", label="mark_done")
def mark_done():
    if costume_number() > 1:
        done = 1


@on_receive("unflip", target="Card", label="unflip")
def unflip():
    if done == 0:
        switch_costume("button")
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Card",
    "label": "deal",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "hide"
      },
      {
        "op": "switch_costume",
        "args": {
          "costume": "button"
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "first_face",
          "value": 0
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "busy",
          "value": 0
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "pairs",
          "value": 0
        }
      },
      {
        "op": "delete_from_list",
        "args": {
          "index": "all",
          "list": "deck"
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "i",
          "value": 1
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": 4
        },
        "body": [
          {
            "op": "add_to_list",
            "args": {
              "item": {
                "op": "get_var",
                "args": {
                  "name": "i"
                }
              },
              "list": "deck"
            }
          },
          {
            "op": "add_to_list",
            "args": {
              "item": {
                "op": "get_var",
                "args": {
                  "name": "i"
                }
              },
              "list": "deck"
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
      },
      {
        "op": "repeat",
        "args": {
          "count": 20
        },
        "body": [
          {
            "op": "set_var",
            "args": {
              "name": "i",
              "value": {
                "op": "random",
                "args": {
                  "from": 1,
                  "to": 8
                }
              }
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "j",
              "value": {
                "op": "random",
                "args": {
                  "from": 1,
                  "to": 8
                }
              }
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "tmp",
              "value": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "i"
                    }
                  },
                  "list": "deck"
                }
              }
            }
          },
          {
            "op": "replace_in_list",
            "args": {
              "index": {
                "op": "get_var",
                "args": {
                  "name": "i"
                }
              },
              "list": "deck",
              "item": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "j"
                    }
                  },
                  "list": "deck"
                }
              }
            }
          },
          {
            "op": "replace_in_list",
            "args": {
              "index": {
                "op": "get_var",
                "args": {
                  "name": "j"
                }
              },
              "list": "deck",
              "item": {
                "op": "get_var",
                "args": {
                  "name": "tmp"
                }
              }
            }
          }
        ]
      },
      {
        "op": "set_var",
        "args": {
          "name": "slot",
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
            "op": "set_var",
            "args": {
              "name": "face",
              "value": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "add",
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
                  "list": "deck"
                }
              }
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "done",
              "value": 0
            }
          },
          {
            "op": "goto_xy",
            "args": {
              "x": {
                "op": "add",
                "args": {
                  "a": -150,
                  "b": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "mod",
                        "args": {
                          "a": {
                            "op": "get_var",
                            "args": {
                              "name": "slot"
                            }
                          },
                          "b": 4
                        }
                      },
                      "b": 100
                    }
                  }
                }
              },
              "y": {
                "op": "subtract",
                "args": {
                  "a": 60,
                  "b": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "round",
                        "args": {
                          "n": {
                            "op": "divide",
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
                                  "b": {
                                    "op": "mod",
                                    "args": {
                                      "a": {
                                        "op": "get_var",
                                        "args": {
                                          "name": "slot"
                                        }
                                      },
                                      "b": 4
                                    }
                                  }
                                }
                              },
                              "b": 4
                            }
                          }
                        }
                      },
                      "b": 120
                    }
                  }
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
              "name": "slot",
              "delta": 1
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Card",
    "label": "card_show",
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
    "target": "Card",
    "label": "flip",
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
                "op": "and",
                "args": {
                  "a": {
                    "op": "equals",
                    "args": {
                      "a": {
                        "op": "costume_number"
                      },
                      "b": 1
                    }
                  },
                  "b": {
                    "op": "equals",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "busy"
                        }
                      },
                      "b": 0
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
                      "name": "done"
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
            "op": "repeat",
            "args": {
              "count": {
                "op": "get_var",
                "args": {
                  "name": "face"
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
            "op": "if_else",
            "args": {
              "condition": {
                "op": "equals",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "first_face"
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
                  "name": "first_face",
                  "value": {
                    "op": "get_var",
                    "args": {
                      "name": "face"
                    }
                  }
                }
              }
            ],
            "else": [
              {
                "op": "set_var",
                "args": {
                  "name": "busy",
                  "value": 1
                }
              },
              {
                "op": "wait",
                "args": {
                  "seconds": 0.8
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
                          "name": "first_face"
                        }
                      },
                      "b": {
                        "op": "get_var",
                        "args": {
                          "name": "face"
                        }
                      }
                    }
                  }
                },
                "then": [
                  {
                    "op": "change_var",
                    "args": {
                      "name": "pairs",
                      "delta": 1
                    }
                  },
                  {
                    "op": "broadcast_and_wait",
                    "args": {
                      "message": "matched"
                    }
                  }
                ],
                "else": [
                  {
                    "op": "broadcast_and_wait",
                    "args": {
                      "message": "unflip"
                    }
                  }
                ]
              },
              {
                "op": "set_var",
                "args": {
                  "name": "first_face",
                  "value": 0
                }
              },
              {
                "op": "set_var",
                "args": {
                  "name": "busy",
                  "value": 0
                }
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
                          "name": "pairs"
                        }
                      },
                      "b": 4
                    }
                  }
                },
                "body": [
                  {
                    "op": "say",
                    "args": {
                      "text": "All pairs found!"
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
    "action": "add_script",
    "target": "Card",
    "label": "mark_done",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "matched"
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
                "op": "costume_number"
              },
              "b": 1
            }
          }
        },
        "body": [
          {
            "op": "set_var",
            "args": {
              "name": "done",
              "value": 1
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Card",
    "label": "unflip",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "unflip"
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
                  "name": "done"
                }
              },
              "b": 0
            }
          }
        },
        "body": [
          {
            "op": "switch_costume",
            "args": {
              "costume": "button"
            }
          }
        ]
      }
    ]
  }
]
```

- `switch_costume` only takes a literal costume name, so a computed face is
  shown by stepping: from the back (costume 1), `next_costume()` `face`
  times lands on costume `face + 1`. `create_sprite` gives the back and up to
  two faces; add the rest with module-level
  `add_costume("Card", "Letters/Block/c.png")` lines, in face order.
- `busy` stops a third card flipping during the 0.8 second look.
- Only the clicked clone runs `flip`; `matched`/`unflip` run in every clone,
  so each one decides for itself from its own `done` and costume.

## Other boards in the same shape

- **Connect four:** a 42-item list (7 columns x 6 rows). A click picks only
  the column (from `mouse_x`); drop the piece into the lowest `"-"` cell of
  that column with a `while` loop going down the rows. The win check walks
  four directions from the last piece, or uses a `lines`-style list.
- **Sliding 15-puzzle:** a 16-item list where `0` is the gap. A click on a
  tile clone swaps it with the gap only if their cells are neighbours (same
  row and columns 1 apart, or same column and rows 1 apart). Shuffle by doing
  random **legal** moves, or the puzzle may be unsolvable.
- **Minesweeper-style:** a hidden `mines` list and a `shown` list; each clone
  counts the mines in its 8 neighbours using `cell` arithmetic, and has to
  check it is not on the left or right edge before using `cell - 1` /
  `cell + 1`.
- **Two humans on one screen** is the default. Say whose turn it is with a
  `say` on a turn-indicator sprite or `show_variable("turn")`.

## Rules that prevent bugs

- **Validate before writing.** Check that the cell is empty and that
  `winner == ""` before changing anything; an invalid click must change
  nothing.
- **Rebuild the board list at green flag** with `delete_from_list("all",
  ...)` and a refill loop. A list keeps its contents between runs, and so
  does the pen: start with `pen_clear()`.
- **Flip the turn after the win check**, and only when nobody won.
- **Edge cells.** On a grid stored row by row, `cell + 1` from the last
  column wraps to the next row. Test the column (`col < 3`) before stepping
  sideways.
- **Use stamps and pen for many pieces.** Nine stamped marks cost nothing;
  nine sprites cost nine sets of scripts. Use clones only when each piece has
  to react to clicks by itself (cards, tiles).
- **A hidden sprite cannot be clicked and is never `touching`.** Stage clicks
  are the safe input when the board is drawn with the pen.
- **Turn-based means no `while True:` game loop.** Everything happens in
  click and broadcast handlers. Use a loop only for animations.

## Checklist

- [ ] The board is a list, refilled at green flag; the pen is cleared and the
      grid redrawn.
- [ ] A click maps to exactly one cell and is ignored when invalid.
- [ ] The win/draw check runs (`broadcast_and_wait`) before the turn flips.
- [ ] `winner` (or a `game_over` flag) blocks further moves.
- [ ] `notes` say how to play: "click a square; X goes first".
