# cmddict — Linux Command Dictionary

A personal Linux command dictionary with both a terminal (bash) and GUI interface.

## Project Structure
```
cmddict/
├── bin/
│   └── cmddict.sh       # Main bash script
├── data/
│   ├── commands.json    # Command database
│   └── favorites.json   # (reserved)
├── config/
│   └── settings.json    # Settings
├── backup/              # Auto backups
├── gui/
│   └── app.py           # GUI application (tkinter)
├── images/
│   └── icon.png         # App icon
└── README.md

```
## Installation

### 1. Install dependencies

```bash
sudo apt install jq fzf python3
```

### 2. Add aliases to ~/.bashrc

```bash
echo "alias cmddict='bash ~/Desktop/myfolder/apps/local/cmddict/bin/cmddict.sh'" >> ~/.bashrc
echo "alias cmddict-gui='python3 ~/Desktop/myfolder/apps/local/cmddict/gui/app.py'" >> ~/.bashrc
source ~/.bashrc
```

## Usage

### Terminal (bash)

| Command | Description |
|---------|-------------|
| `cmddict` | Interactive menu (fzf) |
| `cmddict list` | List all commands |
| `cmddict search <keyword>` | Search by name, description or tag |
| `cmddict show <name>` | Show command details |
| `cmddict add` | Add a new command |
| `cmddict edit` | Edit a command (fzf) |
| `cmddict delete` | Delete a command (fzf) |
| `cmddict fav <name>` | Toggle favorite |
| `cmddict favlist` | List favorites |
| `cmddict import <file.json>` | Bulk import from JSON |
| `cmddict help` | Show help |

### Bulk Import

Create a JSON file and import:

```bash
cmddict import /path/to/commands.json
```

JSON format:
```json
[
  {
    "name": "tar",
    "description": "Archive and compress files",
    "category": "file",
    "tags": ["archive", "compress"],
    "examples": ["tar -czf out.tar.gz dir/", "tar -xzf file.tar.gz"]
  }
]
```

### GUI

```bash
cmddict-gui
```

Features:
- Real-time keyword search
- Category filter
- Favorites filter
- Add / Edit / Delete commands
- Click to view details

## Categories

| Category | Description |
|----------|-------------|
| file | File and directory operations |
| search | Search and find |
| text | Text processing |
| network | Network tools |
| process | Process management |
| permission | File permissions |
| system | System information |
| package | Package management |
| shell | Shell built-ins |
| user | User management |
| git | Git commands |
| docker | Docker commands |
| editor | Text editors |
| other | Miscellaneous |

## License

Personal use only.
