import json
import sys

def read_file(filename):
    with open(filename, "r") as f:
        data = f.readlines()

    return data


def get_chord(chord, key, chord_db):
    if "/" in chord:
        chord, bass = chord.split("/")
        if bass[-1] == "#" or bass[-1] == "b":
            if bass[-1] == "#":
                sup = "\\texttt{\\#}"
            else:
                sup = "b"
            bass = bass[:-1]
        else:
            sup = ""
        bass = chord_db["keys"][key][int(bass) - 1]
        bass += sup
    else:
        bass = None

    strip = False
    if chord.startswith("s"):
        strip = True
        chord = chord[1:]

    sign = False
    if chord.startswith("b") or chord.startswith("#"):
        sign = {"b": "b", "#": "\\texttt{\\#}"}[chord[0]]
        chord = chord[1:]

    i, suffix = chord_db["chords"][chord]
    base = chord_db["keys"][key][i - 1]

    if strip:
        base = base[0]

    if sign:
        base += sign

    if bass is not None:
        return base + suffix + "/" + bass

    return base + suffix


def generate_tex(data, chord_db, config, key=None):
    meta = dict()
    meta["title"] = data[0].strip()
    meta["key"], meta["tempo"], meta["meter"] = data[1].strip().split(";")

    if key is not None:
        meta["key"] = key

    meta_text = f"""
\\newcommand{{\songTitle}}{{{meta["title"]}}}
\\newcommand{{\songKey}}{{{meta["key"]}}}
\\newcommand{{\songTempo}}{{{meta["tempo"]}}}
\\newcommand{{\songMeter}}{{{meta["meter"]}}}
    """
    footer = ""

    main_text = f"\{config['default_textsize']}\n"
    i = 2
    while i <= len(data[2:]):
        l = data[i].strip()
        i += 1

        if l == "" or l[0] == "%":
            continue

        elif l == "#sect":
            main_text += f"\n\sect{{{data[i].strip()}}}\n"
            i += 1
            continue

        elif l == "#endl":
            main_text += " \\\\ \n" 
            continue

        elif l == "#vfill":
            main_text += "\n\\vfill\\null\n"
            continue

        elif l == "#columnbreak":
            main_text += "\n\columnbreak\n"
            continue

        elif l == "#newpage":
            main_text += "\n\\newpage\n"
            continue

        elif l == "#textsize":
            textsize = data[i].strip()
            i += 1
            if textsize not in config["textsizes"]:
                print(f"Text size {textsize} not valid")
                continue
            main_text += f"\n\\{textsize}\n"
            continue

        elif l == "#footer":
            footer = data[i].strip()
            i += 1
            continue

        elif l == "#ghost":
            chars = data[i].strip()
            main_text += f" \hphantom{{{chars}}} "
            i += 1
            continue

        elif l.startswith("#") and l.endswith("chord"):
            time, chord = data[i].strip().split(";")
            if chord != "N.C.":
                chord = get_chord(chord, meta["key"], chord_db)

            if config["no_time"]:
                time = ""

            if l == "#chord":
                main_text += f" \chord{{{time}}}{{{chord}}}"
            elif l == "#wchord":
                main_text += f"\chord{{{time}}}{{{chord}}}"
            elif l == "#schord":
                main_text += f" \schord{{{time}}}{{{chord}}}"
            elif l == "#bchord":
                main_text += f" \\bchord{{{time}}}{{{chord}}}"
            i += 1
            continue

        else:
            main_text += l

    meta_text += f"\n\\newcommand{{\\footer}}{{{footer}}}"

    return meta_text, main_text


def write_tex_from_text(data, chord_db, config, key=None):
    meta, main = generate_tex(data, chord_db, config, key=key)

    with open("src/base.tex", "r") as f:
        base = f.read()

    base_l = base.split("%SPLIT")
    tex = "\n".join([base_l[0], meta, base_l[1], main, base_l[2]])

    with open("out.tex", "w") as f:
        f.write(tex)

def write_tex(filename, chord_db, config, key=None):
    data = read_file(filename)
    write_tex_from_text(data, chord_db, config, key=key)


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 2:
        write_tex(args[0], key=args[1])
    elif len(args) == 1:
        write_tex(args[0])
    else:
        write_tex("songs/text", "C")

    print(f"[INFO] Compiled {args[0]}")



