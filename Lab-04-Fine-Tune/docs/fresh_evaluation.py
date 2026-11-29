import argparse
import time
import hashlib
from pathlib import Path

import pandas as pd
import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig
)
from peft import PeftModel

parser = argparse.ArgumentParser()

parser.add_argument(
    "--model",
    required=True,
    choices=["original", "experiment_01", "experiment_02"]
)

args = parser.parse_args()

lab_dir = Path(__file__).resolve().parents[1]

model_id = "Qwen/Qwen2.5-0.5B-Instruct"

adapter_paths = {
    "original": None,
    "experiment_01": lab_dir / "models/bytenova_qlora_adapter",
    "experiment_02": lab_dir / "models/experiment_02/bytenova_qlora_adapter"
}

adapter_path = adapter_paths[args.model]

dataset_path = (
    lab_dir / "data/processed/bytenova_fresh_evaluation.csv"
)

expected_hash = (
    "cda3b09137cc65ae1d3902ab04f71442b6fd1e918f37dfd85a28bf7d0b82b020"
)

assert hashlib.sha256(
    dataset_path.read_bytes()
).hexdigest() == expected_hash

questions = pd.read_csv(
    dataset_path,
    encoding="utf-8-sig"
)

assert len(questions) == 12

output_dir = lab_dir / "results/fresh_evaluation"
output_dir.mkdir(parents=True, exist_ok=True)

output_path = output_dir / f"{args.model}_responses.csv"

if output_path.exists():
    raise FileExistsError(output_path)

assert torch.cuda.is_available()

compute_dtype = (
    torch.bfloat16
    if torch.cuda.is_bf16_supported()
    else torch.float16
)

quant_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
    bnb_4bit_compute_dtype=compute_dtype
)

print(f"\nLoading model: {args.model}", flush=True)

tokenizer = AutoTokenizer.from_pretrained(
    adapter_path if adapter_path else model_id,
    local_files_only=True
)

model = AutoModelForCausalLM.from_pretrained(
    model_id,
    quantization_config=quant_config,
    device_map={"": 0},
    torch_dtype=compute_dtype,
    local_files_only=True,
    attn_implementation="eager"
)

if adapter_path is not None:
    model = PeftModel.from_pretrained(
        model,
        adapter_path,
        is_trainable=False
    )

model.eval()
model.config.use_cache = True

system_prompt = (
    "You are ByteNova, a computer shop customer "
    "support assistant. Answer clearly, politely "
    "and concisely. If information is unavailable, "
    "acknowledge uncertainty and do not invent details."
)

def generate_response(question):

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question}
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        add_special_tokens=False
    ).to("cuda:0")

    torch.cuda.synchronize()
    start = time.perf_counter()

    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=128,
            do_sample=False,
            temperature=None,
            top_p=None,
            top_k=None,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id
        )

    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start

    generated = outputs[0][inputs["input_ids"].shape[1]:]

    response = tokenizer.decode(
        generated,
        skip_special_tokens=True
    ).strip()

    return response, elapsed, len(generated)

records = []

for _, row in questions.iterrows():

    response, elapsed, tokens = generate_response(
        row["question"]
    )

    records.append({
        **row.to_dict(),
        "model": args.model,
        "generated_answer": response,
        "inference_time_seconds": round(elapsed, 4),
        "generated_tokens": tokens
    })

    print(
        f"{row['sample_id']}: {response}",
        flush=True
    )

results = pd.DataFrame(records)

assert len(results) == 12
assert not results["sample_id"].duplicated().any()

results.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("\n=== FRESH EVALUATION SUMMARY ===")
print("Model:", args.model)
print("Generated responses:", len(results))
print("Mean inference time:", round(
    results["inference_time_seconds"].mean(), 4
))
print("Saved:", output_path)
print("FRESH INFERENCE EXECUTION: PASS")
