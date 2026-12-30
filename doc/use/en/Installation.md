<p align="center">
  <img src="../../pic/5.png"
       width="150"
       height="150"
       alt="logo">
</p>

# Install Eng-Track on a new computer

You’ll need Git to download and update Eng-Track, and Python to run it.

## 1. Open a terminal and check for Git and Python

Follow the instructions for your operating system. Eng-Track has been tested with Python 3.11 in the Linux environment on a Chromebook.

### Windows

Open **PowerShell** and check which tools are installed:

```powershell
git --version
py -3 --version
```

If both commands show a version number and you have Python 3.11 or later, continue to step 2. Otherwise, run the command for the tool you need.

Install Git:

```powershell
winget install --id Git.Git --exact
```

Install Python 3.11:

```powershell
winget install --id Python.Python.3.11 --exact
```

After installation, close and reopen PowerShell. Run the version checks again.

### macOS

Open **Terminal** and check your versions:

```bash
git --version
python3 --version
```

If you have Git and Python 3.11 or later, continue to step 2.

If you need Git, install Apple’s Command Line Tools and follow the prompt:

```bash
xcode-select --install
```

If you need to install or update Python, you can use Homebrew. First, check whether Homebrew is installed:

```bash
brew --version
```

If the command is missing, run the official Homebrew installer. When it finishes, follow the instructions under `Next steps` in the terminal.

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Then install Python and check its version:

```bash
brew install python
python3 --version
```

### Chromebook, Debian, or Ubuntu

On a Chromebook, enable the **Linux development environment** in Settings, then open the Linux **Terminal**. On Debian or Ubuntu, open your terminal.

Check for Git and Python:

```bash
git --version
python3 --version
```

If either tool is missing, install it using your system’s package manager:

```bash
sudo apt update
sudo apt install git python3
```

## 2. Download Eng-Track

These commands work on all the systems listed above. They download Eng-Track into your home folder and open the project directory.

```bash
cd ~
git clone https://github.com/noa-jou/Eng-Track.git
cd Eng-Track
```

You only need to run `git clone` once.

## 3. Start Eng-Track

**Windows**

```powershell
py -3 eng-start.py
```

**macOS, Chromebook, Debian, or Ubuntu**

```bash
python3 eng-start.py
```

When the Eng-Track home menu appears, you’re ready to create flashcards and take spelling quizzes. Both work offline with manually created cards. If you want to create cards with Google Translate, you can add your API key in Settings later.

## Open Eng-Track again

Each time you open a new terminal, return to the project folder:

```bash
cd ~/Eng-Track
```

Then run the start command for your operating system from step 3.

## Updating Eng-Track

Close Eng-Track and [back up your database](UserGuide.md#preserving-your-learning-history)
before updating. The first time Eng-Track opens a v3 database, it upgrades
it to v4 and removes quiz items for deleted cards.

Run the following command in the project folder.

```bash
git pull --ff-only
```


---

[Return to the Eng-Track User Guide](UserGuide.md)