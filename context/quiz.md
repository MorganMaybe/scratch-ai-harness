# Quizzes, trivia and practice games

> Use when: a quiz, trivia game, test, flash cards, multiple choice,
> times tables or math practice, spelling practice, "guess the word",
> hangman, or any project that asks questions and scores the answers.

A quiz is a loop over **data**: questions and answers in parallel lists, an
index `q`, a `score`. One host sprite asks; the Stage collects the typed
answer; buttons collect clicked answers. Adding questions should mean adding
list items, never new scripts.

## The model

- **Parallel lists.** `questions` item 3 goes with `answers` item 3. Create
  both at module level with literal `items`, the same length.
- **Ask with a literal prompt.** In this harness the `ask` question must be a
  literal string. The host `say(...)`s the current question, then the Stage
  asks a fixed prompt (`ask("Your answer?")`). When the Stage asks, the
  prompt sits in the answer box at the bottom and the host's bubble stays
  visible. `broadcast_and_wait("ask_answer")` returns once the player has
  pressed Enter.
- **Scratch `==` is forgiving:** it ignores letter case (`"Paris" ==
  "paris"`), and numbers compare as numbers (`"12" == 12`). It does not
  ignore extra words or spelling mistakes, so prefer one-word or number
  answers and say so ("one word").
- **Score once per question**, give feedback (correct / the right answer),
  and end with a summary (`"You got " + score + " out of " + list_length("questions")`).
- **Reset at green flag:** `score`, `q`, any `order` list, the bubble.

## Pattern: typed-answer quiz

```python
@on_flag(target="Host", label="run_quiz")
def run_quiz():
    goto_xy(-120, -40)
    say("")
    show()
    score = 0
    q = 1
    for _ in range(list_length("questions")):
        say("Q" + q + ": " + list_item(q, "questions"))
        broadcast_and_wait("ask_answer")
        if answer() == list_item(q, "answers"):
            score += 1
            say_for("Correct!", 1)
        else:
            say_for("Not quite - it was " + list_item(q, "answers"), 2)
        q += 1
    say("You got " + score + " out of " + list_length("questions") + "!")


@on_receive("ask_answer", target="Stage", label="ask_answer")
def ask_answer():
    ask("Your answer?")
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Host",
    "label": "run_quiz",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": -120,
          "y": -40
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
          "name": "q",
          "value": 1
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": {
            "op": "list_length",
            "args": {
              "list": "questions"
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
                  "a": {
                    "op": "join",
                    "args": {
                      "a": {
                        "op": "join",
                        "args": {
                          "a": "Q",
                          "b": {
                            "op": "get_var",
                            "args": {
                              "name": "q"
                            }
                          }
                        }
                      },
                      "b": ": "
                    }
                  },
                  "b": {
                    "op": "list_item",
                    "args": {
                      "index": {
                        "op": "get_var",
                        "args": {
                          "name": "q"
                        }
                      },
                      "list": "questions"
                    }
                  }
                }
              }
            }
          },
          {
            "op": "broadcast_and_wait",
            "args": {
              "message": "ask_answer"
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
                    "op": "list_item",
                    "args": {
                      "index": {
                        "op": "get_var",
                        "args": {
                          "name": "q"
                        }
                      },
                      "list": "answers"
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
              },
              {
                "op": "say_for",
                "args": {
                  "text": "Correct!",
                  "seconds": 1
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
                      "a": "Not quite - it was ",
                      "b": {
                        "op": "list_item",
                        "args": {
                          "index": {
                            "op": "get_var",
                            "args": {
                              "name": "q"
                            }
                          },
                          "list": "answers"
                        }
                      }
                    }
                  },
                  "seconds": 2
                }
              }
            ]
          },
          {
            "op": "change_var",
            "args": {
              "name": "q",
              "delta": 1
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
                  "a": {
                    "op": "join",
                    "args": {
                      "a": {
                        "op": "join",
                        "args": {
                          "a": "You got ",
                          "b": {
                            "op": "get_var",
                            "args": {
                              "name": "score"
                            }
                          }
                        }
                      },
                      "b": " out of "
                    }
                  },
                  "b": {
                    "op": "list_length",
                    "args": {
                      "list": "questions"
                    }
                  }
                }
              },
              "b": "!"
            }
          }
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Stage",
    "label": "ask_answer",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "ask_answer"
      }
    },
    "body": [
      {
        "op": "ask",
        "args": {
          "question": "Your answer?"
        }
      }
    ]
  }
]
```

Module-level data, for example:
`create_list("questions", items=["What is the capital of France?", "How many legs does a spider have?", "What planet do we live on?"])`
and `create_list("answers", items=["Paris", "8", "Earth"])`.

## Pattern: random-order questions

Shuffle an `order` list of question numbers at the start, then read
`list_item(list_item(i, "order"), "questions")`:

```python
@on_flag(target="Stage", label="shuffle_order")
def shuffle_order():
    delete_from_list("all", "order")
    n = 1
    for _ in range(list_length("questions")):
        insert_in_list(n, random(1, n), "order")
        n += 1
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Stage",
  "label": "shuffle_order",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "delete_from_list",
      "args": {
        "index": "all",
        "list": "order"
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "n",
        "value": 1
      }
    },
    {
      "op": "repeat",
      "args": {
        "count": {
          "op": "list_length",
          "args": {
            "list": "questions"
          }
        }
      },
      "body": [
        {
          "op": "insert_in_list",
          "args": {
            "item": {
              "op": "get_var",
              "args": {
                "name": "n"
              }
            },
            "index": {
              "op": "random",
              "args": {
                "from": 1,
                "to": {
                  "op": "get_var",
                  "args": {
                    "name": "n"
                  }
                }
              }
            },
            "list": "order"
          }
        },
        {
          "op": "change_var",
          "args": {
            "name": "n",
            "delta": 1
          }
        }
      ]
    }
  ]
}
```

Inserting each number at a random position from 1 to `n` gives a fair
shuffle in one pass. For "10 random questions from a bank of 50", loop 10
times over the shuffled `order`. When the host's loop uses `order`, run the
shuffle with `broadcast_and_wait("shuffle")` from the host's flag script
instead of a separate green-flag script, so the order exists before the first
question.

## Pattern: multiple choice with clickable buttons

Three `Choice` clones, each with a local `choice` (1, 2, 3), show the options
for question `q` in their bubbles. A click sets `picked`; the host waits for
it.

```python
@on_flag(target="Choice", label="make_buttons")
def make_buttons():
    say("")
    hide()
    choice = 1
    for _ in range(3):
        goto_xy(140, 120 - choice * 70)
        create_clone("myself")
        choice += 1
    choice = 0


@on_clone_start(target="Choice", label="choice_show")
def choice_show():
    show()


@on_receive("show_options", target="Choice", label="show_options")
def show_options():
    if choice == 1:
        say("A: " + list_item(q, "opt_a"))
    elif choice == 2:
        say("B: " + list_item(q, "opt_b"))
    elif choice == 3:
        say("C: " + list_item(q, "opt_c"))


@on_click(target="Choice", label="pick")
def pick():
    if picked == 0:
        picked = choice
        set_effect("brightness", 40)
        wait(0.3)
        clear_effects()


@on_flag(target="Host", label="run_choice_quiz")
def run_choice_quiz():
    score = 0
    q = 1
    wait(0.5)
    for _ in range(list_length("mc_questions")):
        say(list_item(q, "mc_questions"))
        picked = 0
        broadcast("show_options")
        wait_until(picked > 0)
        if picked == list_item(q, "right"):
            score += 1
            say_for("Correct!", 1)
        else:
            say_for("Sorry!", 1)
        q += 1
    say("Score: " + score)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Choice",
    "label": "make_buttons",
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
        "op": "set_var",
        "args": {
          "name": "choice",
          "value": 1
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
              "x": 140,
              "y": {
                "op": "subtract",
                "args": {
                  "a": 120,
                  "b": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "choice"
                        }
                      },
                      "b": 70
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
              "name": "choice",
              "delta": 1
            }
          }
        ]
      },
      {
        "op": "set_var",
        "args": {
          "name": "choice",
          "value": 0
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Choice",
    "label": "choice_show",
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
    "target": "Choice",
    "label": "show_options",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "show_options"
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
                  "name": "choice"
                }
              },
              "b": 1
            }
          }
        },
        "then": [
          {
            "op": "say",
            "args": {
              "text": {
                "op": "join",
                "args": {
                  "a": "A: ",
                  "b": {
                    "op": "list_item",
                    "args": {
                      "index": {
                        "op": "get_var",
                        "args": {
                          "name": "q"
                        }
                      },
                      "list": "opt_a"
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
                      "name": "choice"
                    }
                  },
                  "b": 2
                }
              }
            },
            "then": [
              {
                "op": "say",
                "args": {
                  "text": {
                    "op": "join",
                    "args": {
                      "a": "B: ",
                      "b": {
                        "op": "list_item",
                        "args": {
                          "index": {
                            "op": "get_var",
                            "args": {
                              "name": "q"
                            }
                          },
                          "list": "opt_b"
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
                          "name": "choice"
                        }
                      },
                      "b": 3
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
                          "a": "C: ",
                          "b": {
                            "op": "list_item",
                            "args": {
                              "index": {
                                "op": "get_var",
                                "args": {
                                  "name": "q"
                                }
                              },
                              "list": "opt_c"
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
    "action": "add_script",
    "target": "Choice",
    "label": "pick",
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
                  "name": "picked"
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
              "name": "picked",
              "value": {
                "op": "get_var",
                "args": {
                  "name": "choice"
                }
              }
            }
          },
          {
            "op": "set_effect",
            "args": {
              "effect": "brightness",
              "value": 40
            }
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.3
            }
          },
          {
            "op": "clear_effects"
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Host",
    "label": "run_choice_quiz",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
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
          "name": "q",
          "value": 1
        }
      },
      {
        "op": "wait",
        "args": {
          "seconds": 0.5
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": {
            "op": "list_length",
            "args": {
              "list": "mc_questions"
            }
          }
        },
        "body": [
          {
            "op": "say",
            "args": {
              "text": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "q"
                    }
                  },
                  "list": "mc_questions"
                }
              }
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "picked",
              "value": 0
            }
          },
          {
            "op": "broadcast",
            "args": {
              "message": "show_options"
            }
          },
          {
            "op": "wait_until",
            "args": {
              "condition": {
                "op": "greater_than",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "picked"
                    }
                  },
                  "b": 0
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
                      "name": "picked"
                    }
                  },
                  "b": {
                    "op": "list_item",
                    "args": {
                      "index": {
                        "op": "get_var",
                        "args": {
                          "name": "q"
                        }
                      },
                      "list": "right"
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
              },
              {
                "op": "say_for",
                "args": {
                  "text": "Correct!",
                  "seconds": 1
                }
              }
            ],
            "else": [
              {
                "op": "say_for",
                "args": {
                  "text": "Sorry!",
                  "seconds": 1
                }
              }
            ]
          },
          {
            "op": "change_var",
            "args": {
              "name": "q",
              "delta": 1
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
              "a": "Score: ",
              "b": {
                "op": "get_var",
                "args": {
                  "name": "score"
                }
              }
            }
          }
        }
      }
    ]
  }
]
```

`right` holds the number of the correct option per question (`[2, 1, 3]`).
The original `Choice` has `choice = 0`, so it never speaks or picks. The
host's `wait(0.5)` lets the buttons be cloned before the first question.

## Pattern: generated math practice

```python
@on_flag(target="Host", label="times_tables")
def times_tables():
    score = 0
    for _ in range(10):
        a = random(2, 12)
        b = random(2, 12)
        say(a + " x " + b + " = ?")
        broadcast_and_wait("ask_answer")
        if answer() == a * b:
            score += 1
            say_for("Yes!", 0.8)
        else:
            say_for("No, it's " + a * b, 1.5)
    say("Score: " + score + "/10")
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Host",
  "label": "times_tables",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "set_var",
      "args": {
        "name": "score",
        "value": 0
      }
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
            "name": "a",
            "value": {
              "op": "random",
              "args": {
                "from": 2,
                "to": 12
              }
            }
          }
        },
        {
          "op": "set_var",
          "args": {
            "name": "b",
            "value": {
              "op": "random",
              "args": {
                "from": 2,
                "to": 12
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
                "a": {
                  "op": "join",
                  "args": {
                    "a": {
                      "op": "join",
                      "args": {
                        "a": {
                          "op": "get_var",
                          "args": {
                            "name": "a"
                          }
                        },
                        "b": " x "
                      }
                    },
                    "b": {
                      "op": "get_var",
                      "args": {
                        "name": "b"
                      }
                    }
                  }
                },
                "b": " = ?"
              }
            }
          }
        },
        {
          "op": "broadcast_and_wait",
          "args": {
            "message": "ask_answer"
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
                  "op": "multiply",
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
            }
          },
          "then": [
            {
              "op": "change_var",
              "args": {
                "name": "score",
                "delta": 1
              }
            },
            {
              "op": "say_for",
              "args": {
                "text": "Yes!",
                "seconds": 0.8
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
                    "a": "No, it's ",
                    "b": {
                      "op": "multiply",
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
                "seconds": 1.5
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
                "a": "Score: ",
                "b": {
                  "op": "get_var",
                  "args": {
                    "name": "score"
                  }
                }
              }
            },
            "b": "/10"
          }
        }
      }
    }
  ]
}
```

`a` and `b` are host locals. The `" x "` literal makes the first `+` a join.
Add a timer for a speed round: `reset_timer()` before the loop, and
`round(timer())` in the summary.

## More quiz shapes

- **Flash cards:** the host says the front; a key or click reveals the back
  (`say(list_item(q, "backs"))`); no scoring, or "Did you know it? (y/n)".
- **Spelling:** the host says a hint or a jumbled word from one list; the
  answer list holds the spelling.
- **Hangman / guess the letters:** a `secret` word, a `shown` string
  rebuilt each guess by looping `letter_of` over the secret and joining either
  the letter (if it is in a `guessed` list) or `"_"`. Ask one letter per turn
  with a literal prompt, and count wrong guesses.
- **Lives instead of a score:** `lives = 3`; a wrong answer subtracts one,
  and the loop is `while q <= list_length("questions") and lives > 0:`.
- **Several accepted answers:** keep alternatives in their own list
  (`accept_3 = ["8", "eight"]`) and test `list_contains("accept_3", answer())`
  for that question.

## Rules that prevent bugs

- **Lists the same length.** Every question has an answer (and options, and a
  `right` number) at the same index.
- **Literal `ask` prompts only.** The question text comes from `say`; the
  Stage asks the fixed prompt.
- **Copy `answer()` if you need it after another `ask`.** It holds only the
  latest reply.
- **Clicks need a guard:** `picked == 0` before accepting, and the host
  resets `picked = 0` before each question.
- **Numbers vs text:** `answer() == a * b` compares numerically, so `"12"`
  matches `12`. Do not wrap numbers in quotes in the answer list unless they
  must match text.
- **Count from the list:** `for _ in range(list_length("questions")):`, so a
  longer quiz needs no script changes.
- **Do not name a variable `answer`** - it is a reporter.

## Checklist

- [ ] Questions and answers live in parallel lists created at module level.
- [ ] The host says the question; the `ask` prompt is a literal.
- [ ] Score, `q` and `picked` reset at green flag and per question.
- [ ] Every question gives feedback; the quiz ends with a summary.
- [ ] `notes` say how to answer (type and press Enter / click A, B or C).
