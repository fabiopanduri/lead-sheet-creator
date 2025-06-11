import json
import argparse
import subprocess
import os

import src.generate

def args(keys: list[str]) -> dict:
    """
    Parses arguments from the command line

    :return: dictionary containing all the relevant information
    """

    parser = argparse.ArgumentParser(
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    parser.add_argument("file", help="File to compile")
    parser.add_argument(
        "-t",
        dest="transpose",
        choices=keys,
        default=None,
        help="Key to transpose the song to",
    )
    parser.add_argument(
        "--no-time",
        action="store_true",
        default=None,
        help="Turns off the printing of the time",
    )
    parser.add_argument(
        "-s",
        dest="text_size",
        type=str,
        default=None,
        choices=
        [
            "tiny",
            "scriptsize",
            "footnotesize",
            "small",
            "normalsize",
            "large",
            "Large",
            "LARGE",
            "huge",
            "Huge"
        ],
        help="Overwrites the text size",
    )

    return vars(parser.parse_args())



def main():
    with open("src/keys.json", "r") as f:
        chord_db = json.loads(f.read())

    arguments = args(chord_db["keys"])

    filebase = arguments["file"]
    if filebase.endswith(".ls"):
        filebase = filebase[:-3]

    with open("config.json", "r") as f:
        config = json.loads(f.read())

    if arguments["no_time"] is not None:
        config["no_time"] = arguments["no_time"]
    if arguments["text_size"] is not None:
        config["default_textsize"] = arguments["text_size"]

    src.generate.write_tex(
        filebase + ".ls",
        chord_db,
        config,
        key=arguments["transpose"]
    )

    res = subprocess.run(["pdflatex", "-interaction=batchmode", "out.tex"])

    if res.returncode != 0:
        print("[ERROR] Something went wrong while creating the pdf:")
        return

    os.rename("out.pdf", f"{filebase}.pdf")

    for file in os.listdir():
        if file.startswith("out"):
            os.remove(file)

    print(f"[INFO] Generated pdf at {filebase}.pdf")

if __name__ == "__main__":
    main()
