# Animations, cartoons and music videos

> Use when: an animation, cartoon, short film, skit, music video, dance
> routine, animated greeting card or any "make the characters act out ..."
> request - timed sequences, characters walking in, talking, dancing,
> fading, zooming - rather than a game the player controls.

An animation is a **timeline**. The hard part is not motion but **timing
between sprites**: who moves when, and who waits for whom. Scratch 1.4 has no
timeline editor, so build one from broadcasts.

## The model

- **One director, numbered beats.** A Stage green-flag script runs the show:
  `broadcast_and_wait("reset")`, `broadcast_and_wait("act1")`,
  `broadcast_and_wait("act2")`, ... Every actor has an `@on_receive` script
  per beat it takes part in. `broadcast_and_wait` resumes only when **every**
  script for that beat has finished, so the next act never starts early.
- **Within a beat, sync with matching waits.** If A talks for 2 seconds,
  B does `wait(2)` before answering. For tighter sync, split the beat in two.
- **Motion is `glide`, not loops.** `glide(2, x, y)` is smooth and takes
  exactly 2 seconds - perfect for timing. Use `move`/`change_x` loops only for
  continuous motion while something else happens.
- **Walk cycles run in parallel with the glide.** Set a `walking` flag, start
  a costume-cycling script with a broadcast, glide, then clear the flag. The
  cycle loop ends on the flag and returns to the standing costume.
- **`reset` puts everything on its mark**: position, direction, size,
  costume, effects, speech, visibility. Actors that enter later start
  hidden or off-stage at the edge (x around +/-280).
- **No player input** unless asked. The green flag is "play"; a
  `stop_all()` at the end or a `while True:` director makes it loop.

## Pattern: the director and the reset beat

```python
@on_flag(target="Stage", label="director")
def director():
    switch_backdrop("spotlight-stage")
    broadcast_and_wait("reset")
    broadcast_and_wait("act1")
    broadcast_and_wait("act2")
    broadcast_and_wait("finale")


@on_receive("reset", target="Boy", label="boy_reset")
def boy_reset():
    goto_xy(-280, -60)
    point_in_direction(90)
    switch_costume("boy4-walking-a")
    set_size(100)
    clear_effects()
    say("")
    show()


@on_receive("reset", target="Cassy", label="cassy_reset")
def cassy_reset():
    goto_xy(100, -50)
    point_in_direction(90)
    switch_costume("cassy-dancing-1")
    set_size(100)
    set_effect("ghost", 100)
    say("")
    show()
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Stage",
    "label": "director",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "switch_backdrop",
        "args": {
          "backdrop": "spotlight-stage"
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
          "message": "act1"
        }
      },
      {
        "op": "broadcast_and_wait",
        "args": {
          "message": "act2"
        }
      },
      {
        "op": "broadcast_and_wait",
        "args": {
          "message": "finale"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Boy",
    "label": "boy_reset",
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
          "x": -280,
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
        "op": "switch_costume",
        "args": {
          "costume": "boy4-walking-a"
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
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Cassy",
    "label": "cassy_reset",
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
          "x": 100,
          "y": -50
        }
      },
      {
        "op": "point_in_direction",
        "args": {
          "degrees": 90
        }
      },
      {
        "op": "switch_costume",
        "args": {
          "costume": "cassy-dancing-1"
        }
      },
      {
        "op": "set_size",
        "args": {
          "percent": 100
        }
      },
      {
        "op": "set_effect",
        "args": {
          "effect": "ghost",
          "value": 100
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
  }
]
```

Cassy starts fully ghosted so she can fade in. A ghosted sprite is still
"shown", so later `change_effect("ghost", ...)` steps are all it takes.

## Pattern: walk in with a walk cycle, then talk

```python
@on_receive("act1", target="Boy", label="boy_walk_in")
def boy_walk_in():
    walking = 1
    broadcast("boy_walk_cycle")
    glide(2, -80, -60)
    walking = 0
    say_for("Hi Cassy! Are you ready?", 2)


@on_receive("boy_walk_cycle", target="Boy", label="walk_cycle")
def walk_cycle():
    while walking == 1:
        next_costume()
        wait(0.15)
    switch_costume("boy4-walking-a")


@on_receive("act1", target="Cassy", label="cassy_fade_in")
def cassy_fade_in():
    for _ in range(20):
        change_effect("ghost", -5)
        wait(0.05)
    wait(3)
    say_for("Ready! Watch this!", 2)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Boy",
    "label": "boy_walk_in",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "act1"
      }
    },
    "body": [
      {
        "op": "set_var",
        "args": {
          "name": "walking",
          "value": 1
        }
      },
      {
        "op": "broadcast",
        "args": {
          "message": "boy_walk_cycle"
        }
      },
      {
        "op": "glide",
        "args": {
          "seconds": 2,
          "x": -80,
          "y": -60
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "walking",
          "value": 0
        }
      },
      {
        "op": "say_for",
        "args": {
          "text": "Hi Cassy! Are you ready?",
          "seconds": 2
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Boy",
    "label": "walk_cycle",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "boy_walk_cycle"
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
                "op": "equals",
                "args": {
                  "a": {
                    "op": "get_var",
                    "args": {
                      "name": "walking"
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
            "op": "next_costume"
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.15
            }
          }
        ]
      },
      {
        "op": "switch_costume",
        "args": {
          "costume": "boy4-walking-a"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Cassy",
    "label": "cassy_fade_in",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "act1"
      }
    },
    "body": [
      {
        "op": "repeat",
        "args": {
          "count": 20
        },
        "body": [
          {
            "op": "change_effect",
            "args": {
              "effect": "ghost",
              "delta": -5
            }
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.05
            }
          }
        ]
      },
      {
        "op": "wait",
        "args": {
          "seconds": 3
        }
      },
      {
        "op": "say_for",
        "args": {
          "text": "Ready! Watch this!",
          "seconds": 2
        }
      }
    ]
  }
]
```

Both `act1` scripts start together, so add up each actor's time. The boy
walks from 0 to 2 s and talks from 2 to 4 s. Cassy fades in from 0 to 1 s,
waits 3 s, and answers from 4 to 6 s, right after him. With `wait(1)` her
line would have overlapped his. Write the times in the plan comment:
`# act1: boy walks 0-2, talks 2-4; cassy fades 0-1, talks 4-6`.

## Pattern: a dance loop and a finale

```python
@on_receive("act2", target="Cassy", label="cassy_dance")
def cassy_dance():
    for _ in range(12):
        next_costume()
        wait(0.25)
    switch_costume("cassy-dancing-1")


@on_receive("act2", target="Boy", label="boy_cheer")
def boy_cheer():
    wait(1)
    think_for("Wow...", 2)


@on_receive("finale", target="Cassy", label="cassy_spin")
def cassy_spin():
    for _ in range(36):
        turn_right(10)
        wait(0.02)
    say_for("Ta-da!", 1.5)
    for _ in range(20):
        change_effect("ghost", 5)
        wait(0.05)
    hide()


@on_receive("finale", target="Boy", label="boy_jump")
def boy_jump():
    for _ in range(3):
        for _ in range(5):
            change_y(8)
            wait(0.03)
        for _ in range(5):
            change_y(-8)
            wait(0.03)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Cassy",
    "label": "cassy_dance",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "act2"
      }
    },
    "body": [
      {
        "op": "repeat",
        "args": {
          "count": 12
        },
        "body": [
          {
            "op": "next_costume"
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.25
            }
          }
        ]
      },
      {
        "op": "switch_costume",
        "args": {
          "costume": "cassy-dancing-1"
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Boy",
    "label": "boy_cheer",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "act2"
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
        "op": "think_for",
        "args": {
          "text": "Wow...",
          "seconds": 2
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Cassy",
    "label": "cassy_spin",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "finale"
      }
    },
    "body": [
      {
        "op": "repeat",
        "args": {
          "count": 36
        },
        "body": [
          {
            "op": "turn_right",
            "args": {
              "degrees": 10
            }
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.02
            }
          }
        ]
      },
      {
        "op": "say_for",
        "args": {
          "text": "Ta-da!",
          "seconds": 1.5
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": 20
        },
        "body": [
          {
            "op": "change_effect",
            "args": {
              "effect": "ghost",
              "delta": 5
            }
          },
          {
            "op": "wait",
            "args": {
              "seconds": 0.05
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
    "target": "Boy",
    "label": "boy_jump",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "finale"
      }
    },
    "body": [
      {
        "op": "repeat",
        "args": {
          "count": 3
        },
        "body": [
          {
            "op": "repeat",
            "args": {
              "count": 5
            },
            "body": [
              {
                "op": "change_y",
                "args": {
                  "dy": 8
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
              "count": 5
            },
            "body": [
              {
                "op": "change_y",
                "args": {
                  "dy": -8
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
  }
]
```

Four dance costumes and 12 steps at 0.25 s make a 3-second dance. Match the
step wait to a beat: at 120 BPM a beat is 0.5 s, so step every 0.5 or 0.25.

## Techniques

- **Lip-sync talking:** alternate a mouth-closed and a mouth-open costume
  (`Players/gobo1.gif` / `Players/gobo2.gif`) while the bubble shows:
  `say("Hello there!")`, then 6 x (`switch_costume("gobo2")`, `wait(0.1)`,
  `switch_costume("gobo1")`, `wait(0.1)`), then `say("")`.
- **Camera zoom:** Scratch has no camera, and backdrops cannot scale.
  "Zoom in on" one actor by gliding it toward the centre while
  `change_size` grows it in small steps, and hide or move other actors out.
- **Scene changes:** `switch_backdrop` in the director between acts. For many
  scenes with different casts, load the `scenes` pack.
- **Fades between acts:** every visible actor ghosts out on an `act_end` beat
  (`change_effect("ghost", 10)` x 10).
- **Music video:** `play_sound` only uses sounds the sprite already has, so
  the music is usually notes (load the `music` pack for melodies). Start
  the song in its own `@on_receive("act1")` script on the Stage, so the
  actors and the song run at the same time.
- **Cue sheet timing:** for long pieces against music, `reset_timer()` at the
  start and gate each cue with `wait_until(timer() > 4.5)` instead of adding
  up waits.
- **Looping cartoon:** wrap the director's beats in `while True:`; every
  loop starts with `broadcast_and_wait("reset")`.

## Rules that prevent bugs

- **`broadcast_and_wait` between acts, `broadcast` inside them.** A plain
  `broadcast` from the director starts the next act while the last one is
  still playing.
- **A beat ends when its slowest script ends.** Never put a `while True:`
  loop in an act script; it would freeze the director forever. Endless
  background motion (clouds, blinking) belongs in green-flag scripts.
- **Speech is part of the reset.** `say("")` in every actor's `reset`, or
  bubbles from the last run reappear.
- **Effects stack.** Reset with `clear_effects()` (or set the exact value) in
  `reset`; `change_effect` adds to whatever is left.
- **Costume names are file stems** (`boy4-walking-a`). A walk cycle uses
  `next_costume()`, which wraps around through every costume - give a walker
  only walking costumes.
- **Stage cannot say or move.** Narration goes on a narrator sprite (or a
  `think` bubble on a character).
- **Name the cast and the beats** in the plan comment and in `notes`.

## Checklist

- [ ] One director script; every act uses `broadcast_and_wait`.
- [ ] Every actor has a `reset` script that sets everything it later
      changes, including speech and effects.
- [ ] Overlapping lines checked by adding up each actor's time in a beat.
- [ ] Walk cycles stop on a flag and return to the standing costume.
- [ ] No endless loops inside act scripts.
