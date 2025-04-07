import json
import sys

with open("keys.json", "r") as f:
    CHORD_DB = json.loads(f.read())

def read_file(filename):
    with open(filename, "r") as f:
        data = f.readlines()

    return data


def get_chord(chord, key):
    if "/" in chord:
        chord, bass = chord.split("/")
        if bass[-1] == "#" or bass[-1] == "b":
            if bass[-1] == "#":
                sup = "#"
            else:
                sup = "b"
            bass = bass[:-1]
        else:
            sup = ""
        bass = CHORD_DB["keys"][key][int(bass) - 1]
        bass += sup
    else:
        bass = None

    strip = False
    if chord.startswith("s"):
        strip = True
        chord = chord[1:]
    
    sign = False
    if chord.startswith("b") or chord.startswith("#"):
        sign = {"b": "b", "#": "#"}[chord[0]]
        chord = chord[1:]

    i, suffix = CHORD_DB["chords"][chord]
    base = CHORD_DB["keys"][key][i - 1]

    if strip:
        base = base[0]

    if sign: 
        base += sign

    if bass is not None:
        return base + suffix + "/" + bass

    return base + suffix


def generate_tex(data, key=None):
    meta = dict()
    meta["title"] = data[0].strip()
    meta["key"], meta["tempo"], meta["meter"] = data[1].strip().split(";")

    if key is not None:
        meta["key"] = key

    main_text = f"""
{{title {meta['title']}}}
{{key {meta['key']}}}
{{tempo {meta['tempo']}}}
{{time {meta['meter']}}}
    """

    i = 2
    last = ""
    while i <= len(data[2:]):
        l = data[i].strip()
        i += 1

        if l == "" or l[0] == "%":
            continue

        elif l == "#sect":
            if last != "":
                main_text += f"\n{{end_of_{section}}}\n"

            section = data[i].strip().lower()
            if section.startswith("chorus"):
                section = "chorus"
            elif section.startswith("verse"):
                section = "verse"
            elif section.startswith("bridge"):
                section = "bridge"
            else:
                i += 1
                continue

            main_text += f"\n{{start_of_{section}}}\n"
            last = section
            i += 1
            continue

        elif l == "#endl":
            main_text += "\n" 
            continue

        elif l in ["#vfill", "#columnbreak", "#newpage", "#ghost"]:
            continue

        elif l.startswith("#") and l.endswith("chord"):
            time, chord = data[i].strip().split(";")
            if chord != "N.C.":
                chord = get_chord(chord, meta["key"])
                main_text += f"[{chord}]"

            i += 1
            continue

        else:
            main_text += l.strip()

    if last != "":
        main_text += f"\n{{end_of_{section}}}\n"

    return main_text


def write_chordpro(filename, key=None):
    data = read_file(filename)
    text = generate_tex(data, key=key)

    write_name = filename.split(".")[0] + ".cho"

    with open(write_name, "w") as f:
        f.write(text)



if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 2:
        write_chordpro(args[0], key=args[1])
    elif len(args) == 1:
        write_chordpro(args[0])
    else:
        write_chordpro("songs/text", "C")

    print(f"[INFO] Converter {args[0]} to ChordPro")



