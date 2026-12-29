# Trelby
## Screenplay writing software
Trelby is a screenplay writing program. See https://www.trelby.org/ for
more details.

### About this project
This project has recently been updated by merging the fork: https://github.com/limburgher/trelby.

Updates include:
- a conversion to Python 3
- enhancements
- updating the Windows packaging to provide a Windows build (still in progress)

### Installation

#### Fedora

sudo dnf install trelby

#### Windows (Chocolatey)

Once chocolatey is set up (https://chocolatey.org/install):

`choco install trelby`

#### Flatpak

`flatpak install trelby`

#### From PyPi

`pip (or pip3) install trelby`

#### From source

You need Python 3.9 or later.

1. Install the system packages.

   Debian and Ubuntu:

   ```bash
   sudo apt install git make python3-venv xsltproc docbook-xsl docbook-xml libgtk-3-0 libsdl2-2.0-0 libsm6 libxtst6 libnotify4 libcurl4
   ```

   Fedora:

   ```bash
   sudo dnf install git make python3 libxslt docbook-style-xsl gtk3 SDL2 libSM libXtst libnotify libcurl
   ```

   Arch Linux:

   ```bash
   sudo pacman -S --needed git make python libxslt docbook-xsl docbook-xml gtk3 sdl2-compat libsm libxtst libnotify curl
   ```

   openSUSE Tumbleweed:

   ```bash
   sudo zypper install git make python3 libxslt-tools docbook-xsl-stylesheets libgtk-3-0 libSDL2-2_0-0 libSM6 libXtst6 libnotify4 libcurl4
   ```

2. Clone the repository.

   ```bash
   git clone https://github.com/trelby/trelby.git
   cd trelby
   ```

3. Build and start Trelby.

   ```bash
   make run
   ```

`make run` builds the manual and data files, installs the Python dependencies into a virtual environment in `.venv` and starts Trelby. Use the same command to start Trelby again later.

To run each step yourself instead:

```bash
make
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python trelby.py
```

##### Troubleshooting

- **`docbook.xsl` could not be loaded**: the DocBook XSL stylesheets are missing. Install the packages from step 1, then run `make run` again.
- **`externally-managed-environment`**: `pip3` was run outside the virtual environment. Use `make run` or `.venv/bin/python -m pip`.
- **`pip` compiles wxPython or fails to build it**: PyPI has no prebuilt wxPython for your system. The Linux builds of wxPython 4.4.0 need x86_64, Python 3.11 to 3.15 and glibc 2.39 or later.

  On Debian 12, use the wxPython package from the distribution:

  ```bash
  sudo apt install python3-wxgtk4.0
  make run VENV_FLAGS=--system-site-packages
  ```

  On Ubuntu 22.04, use the prebuilt package from the wxPython project:

  ```bash
  sudo apt install libsecret-1-0 libpcre2-32-0
  PIP_FIND_LINKS=https://extras.wxpython.org/wxPython4/extras/linux/gtk3/ubuntu-22.04 make run
  ```
