# Simulated therapy dialogue generation

This prototype uses Llama 3.1 8B Instruct to continue a scripted conversation between a patient and a therapist. A local Flask app sends a PDF guide and a CSV of opening turns to a model running in Google Colab. The browser downloads the continuation as a CSV.

[Open the Colab notebook](https://colab.research.google.com/github/jadenmoon27/full-dialogue-generation/blob/main/llama3_server.ipynb) · [Example guide](examples/Section_5_Enhancing_Motivation.pdf) · [Starter dialogue](examples/Formatted_Dialogue_CSV.csv) · [Example output screenshot](screenshots/resultDialogue.png)

**Scope.** This is a demonstration of prompt construction and file handling. It has no clinical validation. Use only synthetic conversations and public materials. Both files leave your computer, and the notebook exposes an unauthenticated endpoint through ngrok.

## How it works

1. [`run.py`](run.py) serves the [upload form](templates/index.html). The `/generate` route in [`generate.py`](generate.py) forwards both files to Colab.
2. [`llama3_server.ipynb`](llama3_server.ipynb) extracts the PDF text and reads the `Patient` and `Therapist` columns in row order. It includes the guide and starter turns in a single prompt.
3. The model generates up to 512 new tokens. The notebook pairs each therapist turn with the next patient reply and returns `generated_dialogue.csv` with columns `Patient,Therapist`.

**Check speaker labels before interpreting the output.** The parser assumes the therapist speaks first and each nonempty line is one turn. It leaves the patient cell blank for a final unpaired therapist turn. If the model changes order or uses multiple lines per turn, the columns may be misaligned.

## Run the demo

### 1. Start the model in Colab

Use a private copy of the notebook with a CUDA GPU and enough memory for the model and prompt. You need access to [the model on Hugging Face](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct), a [Hugging Face read token](https://huggingface.co/settings/tokens) and an [ngrok authtoken](https://dashboard.ngrok.com/).

Run the cells in order. Enter each token at its hidden prompt. Keep the server cell running and copy the complete HTTPS URL printed after `COLAB_BACKEND_URL`, including the final `/generate`.

### 2. Connect the local app

From the repository root, create a virtual environment. The local app only needs the packages imported by `run.py` and `generate.py`. The original demo used Python 3.10.

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install Flask requests pandas PyPDF2
```

In the same terminal, substitute the URL printed by your current notebook session. The app requires an HTTPS endpoint ending in `/generate`.

```bash
export COLAB_BACKEND_URL="https://YOUR-TUNNEL.ngrok-free.app/generate"
python run.py
```

### 3. Generate and inspect a continuation

Open [the local app](http://127.0.0.1:5000/), select the [PDF](examples/Section_5_Enhancing_Motivation.pdf) and [CSV](examples/Formatted_Dialogue_CSV.csv), and submit the form. The local server overwrites `generated_dialogue.csv` in the repository root on each successful request. The browser also downloads a copy.

[View the empty form](screenshots/startpage.png) · [View the form with files selected](screenshots/startpage2.png)

Stop the local server and disconnect the Colab runtime when you finish. For each new tunnel, update `COLAB_BACKEND_URL` and restart the local app.

## License

MIT License · © 2025 [Jaden Moon](https://github.com/jadenmoon27)
