# Timelapse Maker — convenience commands.
#
# Override any variable on the command line, e.g.:
#   make capture-image HOURS=12 INTERVAL=30
#   make capture-image RESUME=1
#   make video LENGTH=25
#   make video FPS=60
#   make run WIDTH=1920 HEIGHT=1080 NO_TIMESTAMP=1
#
# Run `make help` to list targets.

.PHONY: help setup test capture-image video run clean

# --- Defaults (override on the command line) ---
HOURS        ?= 20
INTERVAL     ?= 15
OUTPUT_DIR   ?= timelapse_imgs
VIDEO        ?= videos/output.mp4
FPS          ?= 30
LENGTH       ?=
WIDTH        ?=
HEIGHT       ?=
RESUME       ?=
NO_TIMESTAMP ?=

# Optional flag passthrough
RES         := $(if $(WIDTH),--width $(WIDTH),) $(if $(HEIGHT),--height $(HEIGHT),)
RESUME_FLAG := $(if $(RESUME),--resume,)
TS_FLAG     := $(if $(NO_TIMESTAMP),--no-timestamp,)
# Prefer --target-length when LENGTH is set, otherwise use --fps
LEN_FLAG    := $(if $(LENGTH),--target-length $(LENGTH),--fps $(FPS))

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup: ## Install dependencies with uv
	uv sync

test: ## Quick ~1-minute smoke test (12 frames @ 5s) -> videos/test.mp4
	uv run capture_timelapse.py --hours 0.0167 --interval 5 --output-dir test_imgs
	uv run create_timelapse.py test_imgs videos/test.mp4
	@echo "Done -> videos/test.mp4"

capture-image: ## Capture frames (vars: HOURS, INTERVAL, OUTPUT_DIR, WIDTH, HEIGHT, RESUME)
	uv run capture_timelapse.py --hours $(HOURS) --interval $(INTERVAL) --output-dir $(OUTPUT_DIR) $(RES) $(RESUME_FLAG)

video: ## Build video from frames (vars: OUTPUT_DIR, VIDEO, FPS or LENGTH)
	uv run create_timelapse.py $(OUTPUT_DIR) $(VIDEO) $(LEN_FLAG)

run: ## Full pipeline via run_timelapse.sh (vars: HOURS, INTERVAL, OUTPUT_DIR, WIDTH, HEIGHT, NO_TIMESTAMP)
	./run_timelapse.sh --hours $(HOURS) --interval $(INTERVAL) --output-dir $(OUTPUT_DIR) $(RES) $(TS_FLAG)

clean: ## Remove smoke-test artifacts (leaves real captures and videos intact)
	rm -rf test_imgs frames.txt videos/test.mp4
	@echo "Removed test_imgs/, frames.txt and videos/test.mp4"
