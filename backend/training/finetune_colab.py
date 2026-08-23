# =============================================================
# ACADLY - DAA Model Fine-Tuning Script for Google Colab
# =============================================================
# HOW TO USE:
# 1. Go to https://colab.research.google.com
# 2. Click "New Notebook"
# 3. Go to Runtime -> Change runtime type -> Select "T4 GPU"
# 4. Upload your training_data.jsonl file (use the folder icon on left)
# 5. Copy each cell below into a separate Colab cell and run in order
# =============================================================


# ==========================================
# Cell 1: Install Unsloth
# ==========================================
# IMPORTANT: After running this cell, Colab will ask you to "Restart Runtime".
# Click "Restart Runtime", then SKIP this cell and start from Cell 2.

%%capture
!pip install "unsloth[colab-new] @ git+https://github.com/unslothai/unsloth.git"
!pip install --no-deps "xformers<0.0.27" "trl<0.9.0" peft accelerate bitsandbytes


# ==========================================
# Cell 2: Check GPU and Memory
# ==========================================
# This cell confirms your GPU is working before we load anything heavy.

import torch
print("=" * 50)
print("SYSTEM CHECK")
print("=" * 50)

if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    gpu_mem = torch.cuda.get_device_properties(0).total_memory / 1024**3
    print(f"✅ GPU Found: {gpu_name}")
    print(f"✅ GPU Memory: {gpu_mem:.1f} GB")
else:
    print("❌ NO GPU FOUND!")
    print("Go to Runtime -> Change runtime type -> Select 'T4 GPU'")
    raise RuntimeError("GPU not available. Please enable GPU in Runtime settings.")

import psutil
cpu_ram = psutil.virtual_memory().total / 1024**3
print(f"✅ CPU RAM: {cpu_ram:.1f} GB")
print("=" * 50)
print("All checks passed! Proceed to Cell 3.")


# ==========================================
# Cell 3: Load Model (Llama 3.2 3B - 4bit)
# ==========================================
from unsloth import FastLanguageModel
import torch

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name = "unsloth/Llama-3.2-3B",
    max_seq_length = 1024,
    dtype = None,
    load_in_4bit = True,
)

print(f"✅ Model loaded!")
print(f"   GPU memory used: {torch.cuda.memory_allocated()/1024**3:.2f} GB")
print(f"   GPU memory free: {(torch.cuda.get_device_properties(0).total_memory - torch.cuda.memory_allocated())/1024**3:.2f} GB")


# ==========================================
# Cell 4: Configure LoRA Adapters
# ==========================================
model = FastLanguageModel.get_peft_model(
    model,
    r = 32,
    target_modules = [
        "q_proj", "k_proj", "v_proj", "o_proj",
        "gate_proj", "up_proj", "down_proj",
    ],
    lora_alpha = 32,
    lora_dropout = 0,
    bias = "none",
    use_gradient_checkpointing = "unsloth",
    random_state = 3407,
)

model.print_trainable_parameters()
print("✅ LoRA adapters configured!")


# ==========================================
# Cell 5: Upload and Load Training Data
# ==========================================
import os

# Method 1: Check if file was uploaded via sidebar
data_path = None
search_locations = [
    "/content/training_data.jsonl",
    "/content/drive/MyDrive/training_data.jsonl",
]

for p in search_locations:
    if os.path.exists(p):
        data_path = p
        break

# Method 2: If not found, upload manually
if data_path is None:
    print("📁 training_data.jsonl not found. Please upload it now...")
    from google.colab import files
    uploaded = files.upload()  # This will show an upload button
    data_path = "/content/" + list(uploaded.keys())[0]

print(f"✅ Using training data: {data_path}")

# Format the data
alpaca_prompt = """Below is an instruction that describes a task, paired with an input that provides further context. Write a response that appropriately completes the request.

### Instruction:
{}

### Input:
{}

### Response:
{}"""

EOS_TOKEN = tokenizer.eos_token

def formatting_prompts_func(examples):
    texts = []
    for instruction, inp, output in zip(
        examples["instruction"], examples["input"], examples["output"]
    ):
        text = alpaca_prompt.format(instruction, inp, output) + EOS_TOKEN
        texts.append(text)
    return {"text": texts}

from datasets import load_dataset
dataset = load_dataset("json", data_files={"train": data_path}, split="train")
dataset = dataset.map(formatting_prompts_func, batched=True, num_proc=1)

print(f"✅ Dataset ready: {len(dataset)} training examples loaded")


# ==========================================
# Cell 6: Train the Model (15-25 minutes)
# ==========================================
from trl import SFTTrainer
from transformers import TrainingArguments

trainer = SFTTrainer(
    model = model,
    tokenizer = tokenizer,
    train_dataset = dataset,
    dataset_text_field = "text",
    max_seq_length = 1024,
    packing = False,
    args = TrainingArguments(
        per_device_train_batch_size = 1,
        gradient_accumulation_steps = 8,
        warmup_steps = 10,
        num_train_epochs = 3,
        learning_rate = 2e-4,
        fp16 = not torch.cuda.is_bf16_supported(),
        bf16 = torch.cuda.is_bf16_supported(),
        logging_steps = 10,
        optim = "adamw_8bit",
        weight_decay = 0.01,
        lr_scheduler_type = "linear",
        seed = 3407,
        output_dir = "outputs",
        report_to = "none",
    ),
)

print("🚀 Training started! This will take ~15-25 minutes...")
print(f"   GPU memory: {torch.cuda.memory_allocated()/1024**3:.2f} GB used")

trainer_stats = trainer.train()

print("\n" + "=" * 50)
print(f"✅ TRAINING COMPLETE!")
print(f"   Final loss: {trainer_stats.training_loss:.4f}")
print(f"   Time taken: {trainer_stats.metrics['train_runtime']:.0f} seconds")
print("=" * 50)


# ==========================================
# Cell 7: Export and Download LoRA Adapter
# ==========================================
import gc

del trainer
gc.collect()
torch.cuda.empty_cache()

# Save LoRA adapter only (small file ~100-200MB, NOT the full 3GB model)
model.save_pretrained_gguf("daa-llm-lora", tokenizer, save_method="lora")

# Find the exported file
import glob
gguf_files = glob.glob("daa-llm-lora/*.gguf")
print("\n" + "=" * 60)
print("🎉 SUCCESS! Model adapter exported!")
print("=" * 60)

if gguf_files:
    gguf_file = gguf_files[0]
    file_size = os.path.getsize(gguf_file) / 1024**2
    print(f"   File: {gguf_file}")
    print(f"   Size: {file_size:.1f} MB")

    # Auto-download to your PC
    print("\n📥 Downloading to your computer...")
    from google.colab import files
    files.download(gguf_file)
else:
    print("Files in daa-llm-lora/:")
    for f in os.listdir("daa-llm-lora"):
        print(f"  - {f}")
    print("\nManually download the .gguf file from the left sidebar.")

print("\n" + "=" * 60)
print("NEXT STEPS (on your local PC):")
print("=" * 60)
print("1. Put the downloaded .gguf file in backend/training/ folder")
print("2. Run: ollama pull llama3.2:3b")
print("3. Run: ollama create daa-llm -f Modelfile")
print("4. Test: ollama run daa-llm 'Explain Dijkstra algorithm'")
