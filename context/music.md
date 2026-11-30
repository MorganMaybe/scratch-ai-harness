# Music, instruments and beats

> Use when: a piano or keyboard, drum kit or drum pads, a song or melody,
> a beat maker, step sequencer or loop machine, a band, a music video
> soundtrack, "play a tune", notes, chords, tempo or instruments.

Scratch 1.4 makes music with the **note and drum blocks**, which need no
sound files: `play_note(note, beats)`, `play_drum(drum, beats)`,
`rest(beats)`, `set_instrument(n)` and `set_tempo(bpm)`. Recorded sounds
(`play_sound`) only work with sounds the sprite already has, and the harness
cannot import new ones.

## The model

- **Notes are MIDI numbers.** 60 is middle C; +1 is a semitone, +12 an
  octave. C major: 60 62 64 65 67 69 71 72. Sharps/flats are the numbers in
  between (61 = C#).
- **Beats follow the tempo.** At `set_tempo(60)` one beat is 1 second; at
  120 it is 0.5 s. `play_note` and `play_drum` **wait** until their beats are
  over, so a script plays one note at a time. Chords and parts that play
  together need **separate scripts** started by the same broadcast.
- **Instruments are per sprite**: `set_instrument(1)` piano, `14` xylophone,
  `25` guitar (1-128 general-MIDI numbers). The tempo is shared. Give each
  part its own sprite (or Stage) and its own instrument.
- **Drums 1-18** (`1` snare, `2` bass drum, `4` crash, `6` closed hi-hat,
  `8` hand clap, `13` bongo ...). The drum and the instrument must be
  **literal** numbers. A computed drum is rejected, so choose the drum with
  `if` branches or a separate script per drum.
- **Songs are data.** Parallel lists `song_notes` and `song_beats`, with `0`
  in `song_notes` meaning a rest. Changing the tune means editing the lists.
- **Instruments people play:** clickable key clones with a local `note`, or
  one `@on_key` hat per keyboard key.

## Pattern: a clickable piano from clones

```python
@on_flag(target="Key", label="build_keyboard")
def build_keyboard():
    hide()
    set_size(60)
    goto_xy(-175, -100)
    k = 1
    for _ in range(list_length("scale")):
        note = list_item(k, "scale")
        create_clone("myself")
        change_x(50)
        k += 1


@on_clone_start(target="Key", label="key_show")
def key_show():
    show()


@on_click(target="Key", label="key_play")
def key_play():
    set_instrument(1)
    set_effect("brightness", 50)
    play_note(note, 0.5)
    set_effect("brightness", 0)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Key",
    "label": "build_keyboard",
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
          "percent": 60
        }
      },
      {
        "op": "goto_xy",
        "args": {
          "x": -175,
          "y": -100
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "k",
          "value": 1
        }
      },
      {
        "op": "repeat",
        "args": {
          "count": {
            "op": "list_length",
            "args": {
              "list": "scale"
            }
          }
        },
        "body": [
          {
            "op": "set_var",
            "args": {
              "name": "note",
              "value": {
                "op": "list_item",
                "args": {
                  "index": {
                    "op": "get_var",
                    "args": {
                      "name": "k"
                    }
                  },
                  "list": "scale"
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
            "op": "change_x",
            "args": {
              "dx": 50
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "k",
              "delta": 1
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Key",
    "label": "key_show",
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
    "target": "Key",
    "label": "key_play",
    "hat": {
      "op": "when_clicked"
    },
    "body": [
      {
        "op": "set_instrument",
        "args": {
          "instrument": 1
        }
      },
      {
        "op": "set_effect",
        "args": {
          "effect": "brightness",
          "value": 50
        }
      },
      {
        "op": "play_note",
        "args": {
          "note": {
            "op": "get_var",
            "args": {
              "name": "note"
            }
          },
          "beats": 0.5
        }
      },
      {
        "op": "set_effect",
        "args": {
          "effect": "brightness",
          "value": 0
        }
      }
    ]
  }
]
```

Create `create_list("scale", items=[60, 62, 64, 65, 67, 69, 71, 72])` at
module level. `note` is local to `Key` and stamped per clone. The key lights
up for as long as its note lasts. To play from the computer keyboard as well,
add one Stage hat per key:

```python
@on_key("a", target="Stage", label="key_a")
def key_a():
    play_note(60, 0.5)


@on_key("s", target="Stage", label="key_s")
def key_s():
    play_note(62, 0.5)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Stage",
    "label": "key_a",
    "hat": {
      "op": "when_key_pressed",
      "args": {
        "key": "a"
      }
    },
    "body": [
      {
        "op": "play_note",
        "args": {
          "note": 60,
          "beats": 0.5
        }
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Stage",
    "label": "key_s",
    "hat": {
      "op": "when_key_pressed",
      "args": {
        "key": "s"
      }
    },
    "body": [
      {
        "op": "play_note",
        "args": {
          "note": 62,
          "beats": 0.5
        }
      }
    ]
  }
]
```

Continue `d f g h j k` with 64 65 67 69 71 72, and say the mapping in
`notes`.

## Pattern: play a song from lists

```python
@on_flag(target="Stage", label="play_song")
def play_song():
    set_instrument(1)
    set_tempo(100)
    note_i = 1
    for _ in range(list_length("song_notes")):
        if list_item(note_i, "song_notes") == 0:
            rest(list_item(note_i, "song_beats"))
        else:
            play_note(list_item(note_i, "song_notes"), list_item(note_i, "song_beats"))
        note_i += 1
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
{
  "action": "add_script",
  "target": "Stage",
  "label": "play_song",
  "hat": {
    "op": "when_flag_clicked"
  },
  "body": [
    {
      "op": "set_instrument",
      "args": {
        "instrument": 1
      }
    },
    {
      "op": "set_tempo",
      "args": {
        "bpm": 100
      }
    },
    {
      "op": "set_var",
      "args": {
        "name": "note_i",
        "value": 1
      }
    },
    {
      "op": "repeat",
      "args": {
        "count": {
          "op": "list_length",
          "args": {
            "list": "song_notes"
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
                  "op": "list_item",
                  "args": {
                    "index": {
                      "op": "get_var",
                      "args": {
                        "name": "note_i"
                      }
                    },
                    "list": "song_notes"
                  }
                },
                "b": 0
              }
            }
          },
          "then": [
            {
              "op": "rest",
              "args": {
                "beats": {
                  "op": "list_item",
                  "args": {
                    "index": {
                      "op": "get_var",
                      "args": {
                        "name": "note_i"
                      }
                    },
                    "list": "song_beats"
                  }
                }
              }
            }
          ],
          "else": [
            {
              "op": "play_note",
              "args": {
                "note": {
                  "op": "list_item",
                  "args": {
                    "index": {
                      "op": "get_var",
                      "args": {
                        "name": "note_i"
                      }
                    },
                    "list": "song_notes"
                  }
                },
                "beats": {
                  "op": "list_item",
                  "args": {
                    "index": {
                      "op": "get_var",
                      "args": {
                        "name": "note_i"
                      }
                    },
                    "list": "song_beats"
                  }
                }
              }
            }
          ]
        },
        {
          "op": "change_var",
          "args": {
            "name": "note_i",
            "delta": 1
          }
        }
      ]
    }
  ]
}
```

"Twinkle Twinkle" (traditional):
`create_list("song_notes", items=[60, 60, 67, 67, 69, 69, 67, 0, 65, 65, 64, 64, 62, 62, 60])`
and
`create_list("song_beats", items=[0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 1, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 1])`.
A bass line or harmony is a second pair of lists played by another sprite,
started from the same broadcast so both parts start together. Only use
public-domain or original tunes.

## Pattern: an 8-step beat sequencer

Three lists hold the pattern (1 = hit, 0 = silent), one per drum. The Stage
is the clock: it sets `step` and broadcasts `tick` eight times per bar. The
`Drums` sprite has one `tick` script per drum, so the hits play at the same
time.

```python
@on_flag(target="Stage", label="beat_clock")
def beat_clock():
    set_tempo(120)
    step = 1
    while True:
        broadcast("tick")
        wait(60 / tempo() / 2)
        step += 1
        if step > 8:
            step = 1


@on_receive("tick", target="Drums", label="kick")
def kick():
    if list_item(step, "kick") == 1:
        play_drum(2, 0.25)


@on_receive("tick", target="Drums", label="snare")
def snare():
    if list_item(step, "snare") == 1:
        play_drum(1, 0.25)


@on_receive("tick", target="Drums", label="hat")
def hat():
    if list_item(step, "hat") == 1:
        play_drum(6, 0.25)
```
<!-- generated from the python example above by tools/render_pack_json.py; edit the python, not this -->
```json
[
  {
    "action": "add_script",
    "target": "Stage",
    "label": "beat_clock",
    "hat": {
      "op": "when_flag_clicked"
    },
    "body": [
      {
        "op": "set_tempo",
        "args": {
          "bpm": 120
        }
      },
      {
        "op": "set_var",
        "args": {
          "name": "step",
          "value": 1
        }
      },
      {
        "op": "forever",
        "body": [
          {
            "op": "broadcast",
            "args": {
              "message": "tick"
            }
          },
          {
            "op": "wait",
            "args": {
              "seconds": {
                "op": "divide",
                "args": {
                  "a": {
                    "op": "divide",
                    "args": {
                      "a": 60,
                      "b": {
                        "op": "tempo"
                      }
                    }
                  },
                  "b": 2
                }
              }
            }
          },
          {
            "op": "change_var",
            "args": {
              "name": "step",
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
                      "name": "step"
                    }
                  },
                  "b": 8
                }
              }
            },
            "body": [
              {
                "op": "set_var",
                "args": {
                  "name": "step",
                  "value": 1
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
    "target": "Drums",
    "label": "kick",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "tick"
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
                      "name": "step"
                    }
                  },
                  "list": "kick"
                }
              },
              "b": 1
            }
          }
        },
        "body": [
          {
            "op": "play_drum",
            "args": {
              "drum": 2,
              "beats": 0.25
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Drums",
    "label": "snare",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "tick"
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
                      "name": "step"
                    }
                  },
                  "list": "snare"
                }
              },
              "b": 1
            }
          }
        },
        "body": [
          {
            "op": "play_drum",
            "args": {
              "drum": 1,
              "beats": 0.25
            }
          }
        ]
      }
    ]
  },
  {
    "action": "add_script",
    "target": "Drums",
    "label": "hat",
    "hat": {
      "op": "when_receive",
      "args": {
        "message": "tick"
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
                      "name": "step"
                    }
                  },
                  "list": "hat"
                }
              },
              "b": 1
            }
          }
        },
        "body": [
          {
            "op": "play_drum",
            "args": {
              "drum": 6,
              "beats": 0.25
            }
          }
        ]
      }
    ]
  }
]
```

A classic rock beat: `kick` `[1, 0, 0, 0, 1, 0, 0, 0]`, `snare`
`[0, 0, 1, 0, 0, 0, 1, 0]`, `hat` `[1, 1, 1, 1, 1, 1, 1, 1]`.
`60 / tempo() / 2` is an eighth note in seconds, so the clock follows any
`set_tempo`. Each hit lasts 0.25 beats, shorter than the step, so a drum is
always free for the next tick.

## Interactive beat pads and visuals

- **Editable sequencer grid:** 8 x 3 pad clones (load `clones` for the grid
  stamp). Each has local `col` and `row`; a click toggles
  `replace_in_list(col, "kick", 1 - list_item(col, "kick"))` for its row's
  list, and its costume shows on or off. The pad test has to choose the list
  with `if row == 1:` branches, because list names are literals.
- **Drum pads:** a few sprites (`Instruments/drum1.gif`,
  `Instruments/drum2.gif`); `@on_click` plays one drum and squashes the sprite
  (`set_size(90)`, `wait(0.1)`, `set_size(100)`).
- **Dance to the beat:** any sprite can also listen to `tick`
  (`next_costume()` on even steps). Load `animation` for full choreography.
- **Volume and fades:** `set_volume(50)` per sprite; fade out with a loop of
  `change_volume(-5)` and a short `wait`.

## Rules that prevent bugs

- **One script = one voice.** Notes in one script play one after another.
  Anything simultaneous needs its own script, started by the same
  broadcast.
- **The drum and the instrument are literal numbers** (`play_drum(2, 0.25)`,
  `set_instrument(14)`). Pitches and beats may be computed.
- **Note beats must not outlast the step**, or the next `tick` queues behind
  the still-playing note and the rhythm drifts.
- **Never `play_sound` a name the sprite does not have.** Use notes and
  drums for new music.
- **Reset musical state at green flag**: tempo, instrument, volume, step
  counters, and patterns built from data.
- **Stop cleanly:** `stop_all_sounds()` (or `stop_all()`) stops notes that
  are still ringing.

## Checklist

- [ ] Melody and pattern data live in lists created at module level.
- [ ] Every simultaneous part is its own script, started by one broadcast.
- [ ] Drums and instruments are literal numbers; the tempo is set once.
- [ ] Key clones keep their pitch in a local `note`.
- [ ] `notes` say how to play (click the keys, or keys A-K) and what the tune
      is.
