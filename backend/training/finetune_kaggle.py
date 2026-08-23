# ==========================================
# Cell 1: Install Unsloth (Run this FIRST)
# ==========================================
# Paste this in the first Kaggle cell and run it.
# After it finishes, click "Restart Session" if Kaggle asks.

!pip install "unsloth[kaggle-new] @ git+https://github.com/unslothai/unsloth.git"
!pip install --no-deps "xformers<0.0.27" "trl<0.9.0" peft accelerate bitsandbytes

# ==========================================
# Cell 2: Load Llama 3.2 3B (4-bit quantized)
# ==========================================
# This model is 3x smaller than 8B and fits perfectly on Kaggle T4 GPU.
# With fine-tuning + RAG, accuracy is nearly identical to 8B.

import torch
from unsloth import FastLanguageModel

max_seq_length = 512   # Keeps memory low, our training chunks are ~400 tokens anyway
dtype = None           # Auto-detect: Float16 for T4, BFloat16 for Ampere+
load_in_4bit = True    # 4-bit quantization: 3B model uses only ~2GB VRAM

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "unsloth/Llama-3.2-3B",
    max_seq_length = max_seq_length,
    dtype = dtype,
    load_in_4bit = load_in_4bit,
)

print(f"Model loaded! GPU memory used: {torch.cuda.memory_allocated()/1024**3:.2f} GB")

# ==========================================
# Cell 3: Configure LoRA Adapters
# ==========================================
# LoRA only trains ~1-2% of the model's parameters.
# This is why fine-tuning works on free GPUs!

model = FastLanguageModel.get_peft_model(
    model,
    r = 32,             # Higher rank = better accuracy (safe on 3B model)
    target_modules = [
        "q_proj", "k_proj", "v_proj", "o_proj",
        "gate_proj", "up_proj", "down_proj",
    ],
    lora_alpha = 32,
    lora_dropout = 0,
    bias = "none",
    use_gradient_checkpointing = "unsloth",  # Saves 60% memory
    random_state = 3407,
    use_rslora = False,
    loftq_config = None,
)

print("LoRA adapters configured!")
print(f"Trainable parameters: {model.print_trainable_parameters()}")

# ==========================================
# Cell 4: Load and Format Training Data
# ==========================================
# Make sure you uploaded training_data.jsonl via "Add Data" on the right panel.
# Check the exact path - Kaggle puts uploaded files in /kaggle/input/

import os

# Auto-detect the uploaded file path
possible_paths = [
    "training_data.jsonl",
    "/kaggle/input/training_data.jsonl",
    "/kaggle/input/training-data/training_data.jsonl",
    "/kaggle/input/acadly-training-data/training_data.jsonl",
]

data_path = None
for p in possible_paths:
    if os.path.exists(p):
        data_path = p
        break

# If none found, search for it
if data_path is None:
    for root, dirs, files in os.walk("/kaggle/input"):
        for f in files:
            if f.endswith(".jsonl"):
                data_path = os.path.join(root, f)
                break

if data_path is None:
    raise FileNotFoundError(
        "training_data.jsonl not found! "
        "Please upload it via 'Add Data' button on the right panel."
    )

print(f"Found training data at: {data_path}")

alpaca_prompt = """Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.

### Instruction:
{}

### Input:
{}

### Response:
{}"""

EOS_TOKEN = tokenizer.eos_token

def formatting_prompts_func(examples):
    instructions = examples["instruction"]
    inputs       = examples["input"]
    outputs      = examples["output"]
    texts = []
    for instruction, inp, output in zip(instructions, inputs, outputs):
        text = alpaca_prompt.format(instruction, inp, output) + EOS_TOKEN
        texts.append(text)
    return {"text": texts}

from datasets import load_dataset
dataset = load_dataset("json", data_files={"train": data_path}, split="train")
dataset = dataset.map(formatting_prompts_func, batched=True, num_proc=1)

print(f"Dataset loaded: {len(dataset)} training examples")

# ==========================================
# Cell 5: Train the Model
# ==========================================
# Training config optimized for Kaggle T4 GPU (15GB VRAM).
# Expected time: ~15-25 minutes for 3 epochs on 1588 examples.

from trl import SFTTrainer
from transformers import TrainingArguments

trainer = SFTTrainer(
    model = model,
    tokenizer = tokenizer,
    train_dataset = dataset,
    dataset_text_field = "text",
    max_seq_length = max_seq_length,
    packing = False,
    args = TrainingArguments(
        per_device_train_batch_size = 2,   # 3B model can handle batch=2 easily
        gradient_accumulation_steps = 4,   # Effective batch size = 2*4 = 8
        warmup_steps = 10,
        num_train_epochs = 3,              # 3 epochs for best accuracy
        learning_rate = 2e-4,
        fp16 = not torch.cuda.is_bf16_supported(),
        bf16 = torch.cuda.is_bf16_supported(),
        logging_steps = 10,
        optim = "adamw_8bit",
        weight_decay = 0.01,
        lr_scheduler_type = "linear",
        seed = 3407,
        output_dir = "outputs",
        report_to = "none",               # Don't try to log to wandb
    ),
)

print("Starting training...")
print(f"GPU memory before training: {torch.cuda.memory_allocated()/1024**3:.2f} GB")

trainer_stats = trainer.train()

print(f"\nTraining complete!")
print(f"Training loss: {trainer_stats.training_loss:.4f}")
print(f"Total training time: {trainer_stats.metrics['train_runtime']:.0f} seconds")

# ==========================================
# Cell 6: Export LoRA Adapter
# ==========================================
# We ONLY save the small LoRA adapter (~100-200MB), NOT the full model (5GB+).
# This avoids the disk space crash on Kaggle!
# You'll combine this with the base model locally using Ollama.

import gc

# Free training memory first
del trainer
gc.collect()
torch.cuda.empty_cache()

print(f"GPU memory after cleanup: {torch.cuda.memory_allocated()/1024**3:.2f} GB")

# Save as LoRA adapter in GGUF format (very small file!)
model.save_pretrained_gguf("daa-llm-lora", tokenizer, save_method="lora")

print("\n" + "="*60)
print("SUCCESS! LoRA adapter exported!")
print("="*60)
print("\nNext steps:")
print("1. Download 'daa-llm-lora-unsloth.Q8_0.gguf' from the Output folder (right panel)")
print("2. Place it in your local backend/training/ folder")
print("3. Run: ollama pull llama3.2:3b")
print("4. Run: ollama create daa-llm -f Modelfile")
print("5. Test: ollama run daa-llm 'Explain Dijkstra algorithm'")
