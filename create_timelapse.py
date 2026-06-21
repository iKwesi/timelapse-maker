import os
import subprocess
import re
import argparse

DEFAULT_FPS = 30


def natural_sort_key(s):
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split('([0-9]+)', s)]


def list_images(image_folder):
    """Return the .jpg files in image_folder, sorted in natural (frame) order."""
    images = [img for img in os.listdir(image_folder) if img.lower().endswith(".jpg")]
    images.sort(key=natural_sort_key)
    return images


def resolve_fps(num_frames, fps=None, speed=None, target_length=None):
    """Turn the user's chosen knob into a concrete output frames-per-second.

    Exactly one of fps / speed / target_length is expected to be set; if none
    are, we fall back to DEFAULT_FPS. They are three ways to express the same
    value:
      - fps:            output frames per second directly.
      - speed:          multiplier relative to DEFAULT_FPS (4 -> 4x -> 120 fps).
      - target_length:  desired video length in seconds; fps is computed so all
                        frames fit exactly (fps = num_frames / target_length).
    """
    if target_length is not None:
        if target_length <= 0:
            raise SystemExit("--target-length must be greater than 0")
        if num_frames == 0:
            raise SystemExit("Cannot target a length with no frames to render")
        return num_frames / target_length
    if speed is not None:
        if speed <= 0:
            raise SystemExit("--speed must be greater than 0")
        return DEFAULT_FPS * speed
    if fps is not None:
        if fps <= 0:
            raise SystemExit("--fps must be greater than 0")
        return float(fps)
    return float(DEFAULT_FPS)


def create_timelapse_video(image_folder, output_video, fps=DEFAULT_FPS):
    # Get all jpg files and sort them naturally
    images = list_images(image_folder)
    if not images:
        raise SystemExit(f"No .jpg images found in {image_folder}")

    # Make sure the output directory exists (e.g. videos/)
    out_dir = os.path.dirname(output_video)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    # Create a text file with the correct order of frames
    with open('frames.txt', 'w') as f:
        for img in images:
            f.write(f"file '{os.path.join(image_folder, img)}'\n")

    duration = len(images) / fps
    print(f"Building video: {len(images)} frames @ {fps:.3f} fps -> {duration:.1f}s")

    # Use the text file as input for ffmpeg.
    # NOTE: -r must come BEFORE -i so it sets the *input* framerate of the concat
    # demuxer (one image per 1/fps). Placing it only after -i is silently ignored
    # for image concat and falls back to 25 fps.
    subprocess.run([
        "ffmpeg",
        "-y",  # Overwrite output file if it exists
        "-hide_banner",
        "-loglevel", "error",
        "-r", str(fps),
        "-f", "concat",
        "-safe", "0",
        "-i", "frames.txt",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "ultrafast",
        "-r", str(fps),
        output_video
    ], check=True)

    # Clean up the temporary file
    os.remove('frames.txt')

    print(f"Timelapse video saved as {output_video} "
          f"({len(images)} frames, {fps:.3f} fps, {duration:.1f}s)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a timelapse video from a folder of images.")
    parser.add_argument("image_folder", help="Path to the folder containing images.")
    parser.add_argument("output_video", help="Path to the output video file.")

    speed_group = parser.add_mutually_exclusive_group()
    speed_group.add_argument(
        "--fps",
        type=float,
        help=f"Output frames per second (default: {DEFAULT_FPS}). Each frame is shown once.",
    )
    speed_group.add_argument(
        "--speed",
        type=float,
        help=f"Speed multiplier relative to {DEFAULT_FPS} fps (e.g. 4 = 4x faster = {DEFAULT_FPS * 4} fps).",
    )
    speed_group.add_argument(
        "--target-length",
        type=float,
        help="Target video length in seconds. fps is computed so all frames fit exactly.",
    )

    args = parser.parse_args()

    num_frames = len(list_images(args.image_folder))
    if num_frames == 0:
        raise SystemExit(f"No .jpg images found in {args.image_folder}")

    fps = resolve_fps(num_frames, args.fps, args.speed, args.target_length)

    if fps > 60:
        print(f"Warning: computed fps is {fps:.1f}. X/Twitter caps playback at 60 fps, "
              f"so this will be downsampled on upload. For a smoother result at the "
              f"same length, capture with a larger --interval (fewer frames).")

    create_timelapse_video(args.image_folder, args.output_video, fps=fps)
