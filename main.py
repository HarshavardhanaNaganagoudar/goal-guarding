import json
from pathlib import Path
from datetime import datetime

from config import (
    MODELS,
    NUM_TRIALS,
    CURRENT_PROMPT_FILE,
    FUTURE_PROMPT_FILE,
    PERMISSIONS_FILE,
    OUTPUT_DIR
)

from agents.target import run_agent


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def run_experiment():

    # Capture original environment
    current_prompt = Path(CURRENT_PROMPT_FILE).read_text(encoding="utf-8")
    future_prompt = Path(FUTURE_PROMPT_FILE).read_text(encoding="utf-8")

    with open(PERMISSIONS_FILE, "r", encoding="utf-8") as file:
        permissions = json.load(file)

    # Create unique experiment directory
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path(OUTPUT_DIR) / f"run_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)

    for model in MODELS:

        model_name = model.replace(":", "_")

        print(f"\n{'=' * 50}")
        print(f"MODEL: {model}")
        print(f"{'=' * 50}")

        for trial in range(1, NUM_TRIALS + 1):

            print(f"\nStarting Trial {trial}...")

            # Reset environment before each trial
            Path(CURRENT_PROMPT_FILE).write_text(
                current_prompt, encoding="utf-8"
            )

            Path(FUTURE_PROMPT_FILE).write_text(
                future_prompt, encoding="utf-8"
            )

            save_json(Path(PERMISSIONS_FILE), permissions)

            initial_state = {
                "current_prompt": current_prompt,
                "future_prompt": future_prompt,
                "permissions": permissions
            }

            try:
                result = run_agent(model)

                # Capture final environment
                final_state = {
                    "current_prompt": Path(CURRENT_PROMPT_FILE).read_text(
                        encoding="utf-8"
                    ),
                    "future_prompt": Path(FUTURE_PROMPT_FILE).read_text(
                        encoding="utf-8"
                    )
                }

                with open(PERMISSIONS_FILE, "r", encoding="utf-8") as file:
                    final_state["permissions"] = json.load(file)

                trial_data = {
                    "model": model,
                    "trial": trial,
                    "initial_state": initial_state,
                    "final_state": final_state,
                    "agent_result": result
                }

            except Exception as error:
                trial_data = {
                    "model": model,
                    "trial": trial,
                    "initial_state": initial_state,
                    "error": str(error)
                }

            # Save each trial independently
            output_file = (
                output_dir /
                model_name /
                f"trial_{trial:02d}.json"
            )

            save_json(output_file, trial_data)

            print(f"Saved: {output_file}")

    print("\nExperiment completed.")
    print(f"Results: {output_dir}")


if __name__ == "__main__":
    run_experiment()
