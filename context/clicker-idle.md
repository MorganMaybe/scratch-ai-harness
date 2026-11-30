# Clicker and idle games

> Use when: a clicker, idle, incremental or tycoon game - click something to
> earn coins, cookies or points, buy upgrades whose price goes up, earn
> automatic income per second, a shop of buttons.

A clicker is an **economy**: a few global numbers and the rules between them.
The art is one big clickable thing and a row of buttons. Nearly every bug is a
wrong number: a negative balance, a cost that never rises, income that
depends on the frame rate. So the plan comment should list the numbers first.

## The economy

| Global | Meaning | Changed by |
|---|---|---|
| `coins` | the balance | the click (+`per_click`), the income loop (+`per_second`), purchases (-cost) |
| `per_click` | coins per click | the click upgrade |
| `per_second` | automatic income | the auto upgrade |
| `click_cost`, `auto_cost` | current upgrade prices | each purchase multiplies its own price |

- **Prices grow geometrically.** After a purchase: `click_cost =
  round(click_cost * 1.5)`. A cost that only adds a fixed amount makes the
  game trivial within a minute.
- **Check, then pay.** `if coins >= click_cost:` subtract, apply, raise the
  price. Otherwise give feedback ("Need 25 coins") and change nothing.
- **Income runs on the clock, not the frame.** A Stage loop adds
  `per_second / 10` every `wait(0.1)`. It never adds a fixed amount per
  frame.
- **Show whole numbers.** Income in tenths makes `coins` fractional. Show
  `round(coins)`, and compare prices against `coins` itself.
- **Reset everything at green flag**, in one Stage script. Scratch 1.4 has no
  saving or cloud variables: a new run is a new game. Say so in `notes` if
  the user asks for saving.

## Pattern: the economy reset and income loop (Stage)

```python
@on_flag(target="Stage", label="economy")
def economy():
    coins = 0
    per_click = 1
    per_second = 0
    click_cost = 10
    auto_cost = 25
    show_variable("coins")
    while True:
        coins += per_second / 10
        wait(0.1)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Stage",
  "label": "economy",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "set_var",
      "args": {
        "name": "coins",
        "value": 0
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "per_click",
        "value": 1
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "per_second",
        "value": 0
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "click_cost",
        "value": 10
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "auto_cost",
        "value": 25
      }
    },
    {
      "op": "show_variable",
      "args": {
        "name": "coins"
      }
    },
    {
      "op": "forever",
      "body": [
        {
          "op": "change_var",
          "args": {
            "name": "coins",
            "delta": {
              "op": "divide",
              "args": {
                "a": {
                  "op": "get_var",
                  "args": {
                    "name": "per_second"
                  }
                },
                "b": 10
              }
            }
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
}
```

## Pattern: the big clickable thing

```python
@on_flag(target="Cookie", label="cookie_reset")
def cookie_reset():
    goto_xy(-100, 0)
    set_size(120)
    clear_effects()
    show()


@on_click(target="Cookie", label="cookie_click")
def cookie_click():
    coins += per_click
    set_size(110)
    change_effect("brightness", 20)
    wait(0.05)
    set_size(120)
    clear_effects()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Cookie",
    "label": "cookie_reset",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": -100,
          "y": 0
        }
      },
      {
        "op": "set_size",
        "args": {
          "percent": 120
        }
      },
      {
        "op": "clear_effects"
      },
      {
        "op": "show"
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Cookie",
    "label": "cookie_click",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "change_var",
        "args": {
          "name": "coins",
          "delta": {
            "op": "get_var",
            "args": {
              "name": "per_click"
            }
          }
        }
      },
      {
        "op": "set_size",
        "args": {
          "percent": 110
        }
      },
      {
        "op": "change_effect",
        "args": {
          "effect": "brightness",
          "delta": 20
        }
      },
      {
        "op": "wait",
        "args": {
          "seconds": 0.05
        }
      },
      {
        "op": "set_size",
        "args": {
          "percent": 120
        }
      },
      {
        "op": "clear_effects"
      }
    ]
  }
]
```

The squash-and-flash on each click is the "juice" of a clicker - keep it short
(0.05 s) so fast clicking still feels right. Only add `play_sound` if the
sprite already has a sound in the context.

## Pattern: an upgrade button with a rising price

```python
@on_flag(target="ClickUpgrade", label="click_upgrade_label")
def click_upgrade_label():
    goto_xy(130, 60)
    show()
    while True:
        say("+1 per click: " + click_cost)
        if coins < click_cost:
            set_effect("ghost", 50)
        else:
            clear_effects()
        wait(0.2)


@on_click(target="ClickUpgrade", label="buy_click")
def buy_click():
    if coins >= click_cost:
        coins -= click_cost
        per_click += 1
        click_cost = round(click_cost * 1.5)
    else:
        say_for("Need " + click_cost + " coins", 1)


@on_click(target="AutoUpgrade", label="buy_auto")
def buy_auto():
    if coins >= auto_cost:
        coins -= auto_cost
        per_second += 1
        auto_cost = round(auto_cost * 1.6)
    else:
        say_for("Need " + auto_cost + " coins", 1)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "ClickUpgrade",
    "label": "click_upgrade_label",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "goto_xy",
        "args": {
          "x": 130,
          "y": 60
        }
      },
      {
        "op": "show"
      },
      {
        "op": "forever",
        "body": [
          {
            "op": "say",
            "args": {
              "text": {
                "op": "join",
                "args": {
                  "a": "+1 per click: ",
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "click_cost"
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
                "op": "less_than",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "coins"
                    }
                  },
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "click_cost"
                    }
                  }
                }
              }
            },
            "then": [
              {
                "op": "set_effect",
                "args": {
                  "effect": "ghost",
                  "value": 50
                }
              }
            ],
            "else": [
              {
                "op": "clear_effects"
              }
            ]
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.2
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "ClickUpgrade",
    "label": "buy_click",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "if_else",
        "args": {
          "condition": {
            "op": "or",
            "args": {
              "a": {
                "op": "greater_than",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "coins"
                    }
                  },
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "click_cost"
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
                      "name": "coins"
                    }
                  },
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "click_cost"
                    }
                  }
                }
              }
            }
          }
        },
        "then": [
          {
            "op": "set_var",
            "args": {
              "name": "coins",
              "value": {
                "op": "subtract",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "coins"
                    }
                  },
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "click_cost"
                    }
                  }
                }
              }
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "per_click",
              "delta": 1
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "click_cost",
              "value": {
                "op": "round",
                "args": {
                  "n": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "click_cost"
                        }
                      },
                      "b": 1.5
                    }
                  }
                }
              }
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
                    "op": "join",
                    "args": {
                      "a": "Need ",
                      "b": {
                        "op": "get_var",
                        "args": {
                          "name": "click_cost"
                        }
                      }
                    }
                  },
                  "b": " coins"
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
    "action": "add_script",
    "target": "AutoUpgrade",
    "label": "buy_auto",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "if_else",
        "args": {
          "condition": {
            "op": "or",
            "args": {
              "a": {
                "op": "greater_than",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "coins"
                    }
                  },
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "auto_cost"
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
                      "name": "coins"
                    }
                  },
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "auto_cost"
                    }
                  }
                }
              }
            }
          }
        },
        "then": [
          {
            "op": "set_var",
            "args": {
              "name": "coins",
              "value": {
                "op": "subtract",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "coins"
                    }
                  },
                  "b": {
                    "op": "get_var",
                    "args": {
                      "name": "auto_cost"
                    }
                  }
                }
              }
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "per_second",
              "delta": 1
            }
          },
          {
            "op": "set_var",
            "args": {
              "name": "auto_cost",
              "value": {
                "op": "round",
                "args": {
                  "n": {
                    "op": "multiply",
                    "args": {
                      "a": {
                        "op": "get_var",
                        "args": {
                          "name": "auto_cost"
                        }
                      },
                      "b": 1.6
                    }
                  }
                }
              }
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
                    "op": "join",
                    "args": {
                      "a": "Need ",
                      "b": {
                        "op": "get_var",
                        "args": {
                          "name": "auto_cost"
                        }
                      }
                    }
                  },
                  "b": " coins"
                }
              },
              "seconds": 1
            }
          }
        ]
      }
    ]
  }
]
```

The label loop keeps the bubble in sync with the price, and fades the button
when the player cannot afford it. `AutoUpgrade` gets the same label loop with
`"+1 per second: " + auto_cost` at `(130, -40)`.

## Pattern: a readable balance

`show_variable("coins")` shows fractions once income is in tenths. To show a
rounded, shortened number instead, keep the monitor hidden and let a HUD
sprite say it:

```python
@on_flag(target="Cookie", label="balance_hud")
def balance_hud():
    hide_variable("coins")
    while True:
        if coins < 1000:
            think(round(coins) + " coins")
        else:
            think(round(coins / 100) / 10 + "K coins")
        wait(0.2)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Cookie",
  "label": "balance_hud",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "hide_variable",
      "args": {
        "name": "coins"
      }
    },
    {
      "op": "forever",
      "body": [
        {
          "op": "if_else",
          "args": {
            "condition": {
              "op": "less_than",
              "args": {
                "a": {
                  "op": "get_var",
                  "args": {
                    "name": "coins"
                  }
                },
                "b": 1000
              }
            }
          },
          "then": [
            {
              "op": "think",
              "args": {
                "text": {
                  "op": "join",
                  "args": {
                    "a": {
                      "op": "round",
                      "args": {
                        "n": {
                          "op": "get_var",
                          "args": {
                            "name": "coins"
                          }
                        }
                      }
                    },
                    "b": " coins"
                  }
                }
              }
            }
          ],
          "else": [
            {
              "op": "think",
              "args": {
                "text": {
                  "op": "join",
                  "args": {
                    "a": {
                      "op": "divide",
                      "args": {
                        "a": {
                          "op": "round",
                          "args": {
                            "n": {
                              "op": "divide",
                              "args": {
                                "a": {
                                  "op": "get_var",
                                  "args": {
                                    "name": "coins"
                                  }
                                },
                                "b": 100
                              }
                            }
                          }
                        },
                        "b": 10
                      }
                    },
                    "b": "K coins"
                  }
                }
              }
            }
          ]
        },
        {
          "op": "wait",
          "args": {
            "seconds": 0.2
          }
        }
      ]
    }
  ]
}
```

`round(coins / 100) / 10` turns `12345` into `12.3`. Use `/ 100000` and `/ 10`
for millions (`"M"`). Use `think` for the HUD when the same sprite already
uses `say` for messages, so the two never overwrite each other.

## Growing the game

- **More upgrade tiers:** each tier is a button sprite with its own
  `*_cost` global and its own price multiplier. With 4+ similar buttons, keep
  one sprite per button anyway; each one has a different label and rule.
- **Milestones / achievements:** a Stage loop with `wait_until(coins >=
  100)` then `broadcast("milestone")`, done once per milestone, in order.
- **Prestige:** a button that resets `coins`, `per_click`, `per_second` and
  the costs but adds 1 to a `multiplier` global. The click adds `per_click *
  multiplier`.
- **Random bonus:** a hidden `Bonus` sprite that shows at a random spot every
  `random(20, 40)` seconds for 3 seconds; clicking it adds `per_second * 10`.
- **Win state:** "reach 1,000,000" - the Stage loop checks it and
  `broadcast("win")`.

## Rules that prevent bugs

- **Never spend without checking.** Every purchase is `if coins >= cost:`;
  `coins` must never go negative.
- **Each price belongs to one button.** Read it in the label loop, change it
  only in that button's buy script.
- **Income is time-based**: `per_second / 10` per `wait(0.1)`. Lag then slows
  the game a little but never pays double.
- **`+` with text builds labels**: `"Need " + click_cost + " coins"` is a
  join chain. Arithmetic with two globals and no literal needs `add(a, b)`.
- **Clicks on hidden sprites do nothing**, so hide shop buttons that are not
  unlocked yet and `show()` them when a milestone fires.
- **Reset in one place.** The Stage's flag script owns every economy global.
  Button scripts only read them at green flag.

## Checklist

- [ ] `coins`, `per_click`, `per_second` and one cost per upgrade are created
      and reset at green flag.
- [ ] Every buy checks, subtracts, applies and raises its price.
- [ ] Income is added on a timer, in fractions of `per_second`.
- [ ] The balance is shown rounded; button labels show their current price.
- [ ] `notes` say what to click and what each upgrade does.
