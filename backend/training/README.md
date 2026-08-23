# Acadly AI Model Training Guide

## Prerequisites
1. Kaggle Account (for free GPU access)
2. Local Ollama Installation (http://localhost:11434)
3. Python 3.9+ locally

## Step 1: Prepare Training Data
First, run the data preparation script to chunk the CLRS PDF and generate Alpaca-formatted JSONL data.
```bash
python ../scripts/prepare_training_data.py
```
This outputs `backend/data/training_data.jsonl`.

## Step 2: Kaggle Fine-Tuning
1. Create a new Kaggle Notebook (with GPU P100 or T4x2 enabled).
2. Upload `training_data.jsonl` to your Kaggle workspace.
3. Copy the contents of `finetune_kaggle.py` into the notebook cells.
4. Run all cells. This uses Unsloth to efficiently fine-tune Llama 3.1 8B on your DAA examples.
5. The final cell will output a GGUF file (`daa-llm-q4_k_m.gguf`). Download this file to your local `backend/training` directory.

## Step 3: Register Model in Ollama
Once you have `daa-llm-q4_k_m.gguf` in the `backend/training` folder, use the `Modelfile` to create the Ollama model.
```bash
cd backend/training
ollama create daa-llm -f Modelfile
```

## Step 4: Test the Model Locally
Verify that the model is running and responding correctly:
```bash
ollama run daa-llm "Explain the time complexity of Merge Sort."
```

## Troubleshooting
- **Ollama Client Timeout:** If generating questions/evaluations takes too long, increase the timeout in `backend/ai/llm/ollama_client.py`.
- **Poor JSON Formatting:** The prompt templates explicitly enforce JSON. If parsing fails, try lowering the temperature in the Modelfile or `ollama_client.py`.
