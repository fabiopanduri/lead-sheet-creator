# Lead Sheet Creator

The Lead Sheet Creator program is used to
generate chord lead sheets for bands using
python and latex. 
It uses `.ls` files, which is a specific 
format created explicitly for this program.

The project consists of a python scirpt which
converts a ls file to a tex file which can 
then be generated using pdflatex or any other
tex program.

## Installation (for now linux only)
Install latex and python
```
sudo apt install texlive-full python3
```
Clone the repository
```
git clone https://github.com/fabiopanduri/lead-sheet-creator.git
```

## Usage
Create a song file using the ls format described below.
Put the .ls files into the `songs` folder.
To generate a pdf lead sheet for a song type
```
python3 main.py songs/<SONG_NAME>
```
replacing `<SONG_NAME>` with the filename of the ls file.
The pdf is then stored in the songs folder.

There are also options to change details at runtime, for instance
the text size or the key of the song. For a list of all the options 
type 
```
python3 main.py -h
```

### config file
There is a configuration file at `config.json`.
It contains different options like the default textsize or the 
possibility to turn of the printing of the times.


## The .ls format

Although the format is not only useable by the 
tex format used in this project, it was designed
assuming the tex format and may thus contain 
features that may be useless if another "interpreter"
is ever used to generate a lead sheet. 

The first to lines of a ls file are used for meta
data. 
The entire first line is the title of the song.
Following the title, the second line consists of
the default key, the tempo and the meter of the song.
These three parameters are separated by a semicolon
(e.g. "Bb;86;5/4").
Starting from the third line the actual song text
can be defined.

Each empty line is completely ignored by the conversion
script. Thus, it is recommended to use empty lines to 
separate sections.

The format uses the `#` symbol as an indicator for
commands.
Each command may or may not be followed by any
number of lines used as arguments for the command
(see the Commands section for more information).
lines that do not start with `#` are treated as 
text if they do not follow a command whith parameters.

The `%` symbol is used to mark comments.
Each line beginning with an ampersand 
will be ignored.


### Commands

The following list includes all commands currently
available in the ls format.

#### endl
If not specified otherwise, each line of the 
ls file is concatenated to the last one and
line breaks are generated autonomously by latex.
To add a line break use the `#endl` command.
It adds a `\\` to the tex file which then creates
a linebreak.

Example:
```
This is a rather long line for half the page,
#endl
but endl adds a linebreak.
```

#### sect
The `#sect` command marks a new section.
It renders the line following it as a title. 
There is no requirement to the text of a 
section. 

Example: 
```
#sect
Chorus
```

#### chord
The `#chord` command is the core of the program.
It is the primary way to add chords.

The line following `#chord` is a parameter for 
the chord.
It consits of two separate parts.

The first one is the number of beats the chord
should be played for. 

The second one is the chord itself. 
However, all chords must be given as the 
degree of the scale. So a F chord would be 
denoted as IV if the song is played in C-major.
Major chords are typed using uppercase letters
and minor chords use lower case letters.
There are also suffixes that can be 
added to the chord (e.g. "sus2" or "maj7").

Instead of a degree "N.C." is also allowed to 
indicate that the band should pause playing.
Make sure to still include the number of beats.

This command will then render a chord on top
of the first character of the first word of
the line following it. 
There will be a space between the last word
of the line befor the command and the 
following one.

Example:
```
Now i've
#chord
6;I
heard there was a 
#chord
6;vi
secret chord.
```

#### wchord
The `#chord` command is useful for when 
chords are played on the start of a word.
Nonetheless, it is sometimes necessary to
have a chord in the middle of a word.
As the simple chord command adds a space 
before the next valid line, a new command 
has been defined: `#wchord` (word chord).

The command functions in exactly the same
manner as the normal chord command, but it
does not add the space. This ensures that
chords can be placed in the middle of a word

Example:
```
Halle
#wchord
12;I
lujah
```

#### schord
For Intros or Interludes it is also helpful
to have chords that do not need a word 
following it.
To do so, the `#schord` (standalone chord)
has been defined.

It too functions exactly as the normal chord 
command but does not need any word following 
it. In addition, it is treaded like a text 
character.

#### ghost
The latex code always needs a word below a chord 
to render it (except for schords). Therefore, if
a chords must be rendered without a word below it,
the `#ghost` command can be used to insert 
"ghost" words.
Latex will interpret the ghost characters as words
and will thus be able to render the chord normally.

This command is followed by one line with the number
of characters the ghost word should be long.
So "llll" would create a ghost word that spans the
width of thouse four "l" characters.

Example:
```
#ghost
llll
```

#### columnbreak
The lead sheet is always formatted using two 
columns. 
The `#columnbreak` command makes sure the 
text is printed to the next column.

Note that this only makes sense once per page.

Example:
```
This is still on the left column
#endl
#columnbreak
This is on the right column
```

#### vfill
If the text of the left column is not enough 
to cover the entire page. Latex will most 
likely center it, which might look weird in 
some scenarios.
The `#vfill` command ensures that the text is
top aligned on the column.

Example:
```
This is short text that will look bad 
#endl
#vfill
#columnbreak
```

#### newpage
To forcefully insert a pagebreak, use
the `#newpage` command.

Example:
```
Text on a page 
#newpage
Text on new page 
```

#### textsize
Changes the text size using the latex command. 
Possible options are:
tiny, scriptsize, footnotesize, small, normalsize, large, Large, LARGE, huge, Huge

Example:
```
Text on a page 
#newpage
Text on new page 
```
