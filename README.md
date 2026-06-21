# timelapse-maker

Python scripts to create camera timelapses on desktop PCs, raspberry pis, and macbooks.

# Requirements
- Python >= 3.11
- Git
- uv (Python package manager)
- macOS or Linux (not tested on Windows)
- OpenCV for Python (`opencv-python`)
- ffmpeg

## Setup

### Install uv
```bash
# macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or using Homebrew (macOS)
brew install uv

# Or using pip
pip install uv
```

### Cloning the Project
```bash
git clone https://github.com/Infatoshi/timelapse-maker
cd timelapse-maker
uv sync
```

### Linux
```bash
sudo apt install ffmpeg
# Dependencies are installed via uv sync (no need to install opencv-python separately)
```

### MacOS
```bash 
brew install ffmpeg
# Dependencies are installed via uv sync (no need to install opencv-python separately)
```

### Windows
- Open the command prompt with -> Windows key then "cmd"
- `cd` into your project folder. Ex: `cd C:\User\Desktop\python-projs\timelapse-maker`
- Install uv and run `uv sync`

## Usage

### Make commands (easiest)
If you have `make` (preinstalled on macOS and Linux), these wrap the commands below:

```bash
make setup                                # install dependencies (uv sync)
make run HOURS=12 INTERVAL=30             # full capture + video pipeline
make capture-image HOURS=12 INTERVAL=30   # capture frames only
make video LENGTH=25                      # build a 25-second video from captured frames
make test                                 # ~1-minute smoke test (12 frames)
make help                                 # list every target and variable
```

Override any variable on the command line, e.g. `make video FPS=60` or
`make capture-image WIDTH=1920 HEIGHT=1080 RESUME=1`. (On Windows, run the
underlying `uv run ...` commands directly, or use WSL.)

### Option 1: Complete Workflow (Recommended)
Use the shell script for automated capture and video creation:
```bash
./run_timelapse.sh [--hours <hours>] [--interval <seconds>] [--output-dir <dir>] [--width <w>] [--height <h>] [--no-timestamp]
```

Examples:
```bash
# 20-hour timelapse with 15-second intervals (defaults)
./run_timelapse.sh

# 12-hour timelapse with 30-second intervals
./run_timelapse.sh --hours 12 --interval 30

# Custom resolution without timestamp
./run_timelapse.sh --hours 8 --interval 10 --width 1920 --height 1080 --no-timestamp
```

**Note**: If the output directory contains existing frames, the script will prompt you to either:
- Start fresh (removes existing images)
- Resume from the last captured frame (continues numbering sequentially)

### Option 2: Manual Steps
Run the Python scripts individually using `uv run`:

#### Capture Images
```bash
uv run capture_timelapse.py --hours 12 --interval 15 --output-dir timelapse_imgs [--width <w>] [--height <h>] [--add-timestamp | --no-add-timestamp] [--resume]
```

#### Create Video
```bash
uv run create_timelapse.py <image_folder> <output_video.mp4> [--fps <n> | --speed <x> | --target-length <seconds>]
```

#### Controlling video length and speed
The video plays at a fixed frame rate, so its length depends on how many frames you
captured and the output fps:

```
video_length (seconds) = frames_captured / fps
frames_captured        = (hours * 3600) / interval
```

By default the video renders at **30 fps**. Change the result with one of these
(mutually exclusive) flags:

| Flag | Meaning | Example |
| --- | --- | --- |
| `--fps <n>` | Output frames per second (each frame shown once) | `--fps 60` |
| `--speed <x>` | Multiplier relative to 30 fps (`4` = 4× faster = 120 fps) | `--speed 4` |
| `--target-length <seconds>` | Auto-pick fps so the clip is exactly this long | `--target-length 25` |

```bash
# Turn captured frames into a 25-second clip ready for social media
uv run create_timelapse.py timelapse_imgs videos/out.mp4 --target-length 25
# equivalently: make video LENGTH=25
```

Tip: to get a ~25-second video straight out of capture, pick the interval so you grab
~750 frames (25 × 30) — e.g. a 13-hour capture at a 60-second interval.

Example:
```bash
uv run capture_timelapse.py --hours 12 --interval 15 --output-dir timelapse_imgs --add-timestamp
uv run create_timelapse.py timelapse_imgs videos/my_timelapse.mp4

# Resume from last frame if capture was interrupted
uv run capture_timelapse.py --hours 12 --interval 15 --output-dir timelapse_imgs --resume
```

## Features
- **Camera handling**: opens the default camera and waits out the macOS permission prompt on first run
- **Built-in timestamps**: add or disable a readable HH:MM overlay — white text with a black outline so it shows on both light and dark backgrounds (`--add-timestamp` / `--no-add-timestamp`)
- **Configurable output**: set the video frame rate, speed, or target length (`--fps` / `--speed` / `--target-length`)
- **Custom resolution**: set specific width and height for capture
- **Flexible intervals**: configure time between captures (seconds)
- **Resume capability**: continue capturing from the last frame if interrupted
- **Make commands**: convenient `make` targets for setup, capture, video, and a quick test
- **Organized output**: automatic directory structure for images and videos
- **Error handling**: graceful handling of camera issues and interruptions

## License

MIT

