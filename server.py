import streamlit as st
import subprocess
import os
import json

import src.generate

def list_song_files(song_dir):
    files = [
        f for f in os.listdir(song_dir)
        if os.path.isfile(os.path.join(song_dir, f)) and f.endswith(".ls")
    ]
    return sorted(files)


def read_song_file(song_dir, filename):
    path = os.path.join(song_dir, filename)
    with open(path, "r") as f:
        return f.read()


def generate_pdf(
    crafting_dir,
    song_text,
    chord_db,
    config,
    key=None
):
    # Convert song_text to LaTeX source
    src.generate.write_tex_from_text(
         song_text.split("\n"),
         chord_db,
         config,
         key
    )

    # Run pdflatex and suppress output
    res = subprocess.run(
        ["pdflatex", "-interaction=batchmode", "out.tex"],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    if res.returncode != 0:
        print("[ERROR] Something went wrong while creating the pdf:")
        return

    filebase = os.path.join(crafting_dir, song_text.split('\n')[0])
    os.rename("out.pdf", f"{filebase}.pdf")

    for file in os.listdir():
        if file.startswith("out"):
            os.remove(file)

    #print(f"[INFO] Generated pdf at {filebase}.pdf")

    with open(f"{filebase}.pdf", "rb") as f:
        pdf_data = f.read()

    return pdf_data, song_text.split('\n')[0]


def main():
    # Load the chord Database
    with open("src/keys.json", "r") as f:
        chord_db = json.loads(f.read())

    # Load the chord Database
    with open("config.json", "r") as f:
        config = json.loads(f.read())

    # Streamlit stuff
    st.title("Lead Sheet Creator")
    option = st.radio("Choose input method:", ("Select saved song", "Paste text"))

    key = st.selectbox("Key", [None] + list(chord_db["keys"].keys()), index=0)
    no_time = st.checkbox("Show times in PDF", value=True)
    text_size = st.selectbox(
        "Text size",
        [
            "default",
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
        index=0
    )

    # Option to add custom Text
    if option == "Paste text":
        song_text = st.text_area("Paste your song format here:")
    # Option to load from saved songs custom Text
    elif option == "Select saved song":
        songs_dir = os.path.join(config["base_path"], "songs")
        files = list_song_files(songs_dir)
        if files:
            selected_file = st.selectbox("Choose a song file:", files)
            song_text = read_song_file(songs_dir, selected_file)
            #st.code(song_text, language="text")
        else:
            st.warning("No song files found in the 'songs/' folder.")

    # Generation and Download of the PDF
    if song_text and st.button("Generate PDF"):
        try:
            config["no_time"] = not no_time
            if text_size != "default":
                config["default_textsize"] = text_size

            crafting_dir = os.path.join(config["base_path"], "crafting")
            pdf_bytes, filename = generate_pdf(
                crafting_path,
                song_text,
                chord_db,
                config,
                key
            )

            st.download_button(
                "Download PDF",
                pdf_bytes,
                file_name=f"{filename}.pdf",
                mime="application/pdf"
            )

        except subprocess.CalledProcessError as e:
            st.error("PDF generation failed. Is LaTeX installed?")
        except Exception as e:
            st.error(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()
